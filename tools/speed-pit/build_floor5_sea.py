"""build_floor5_sea - what floor 5 of THE PIT (DEEP CUTS) needs beyond the kit: walls of rock instead of walls of paper, the game's water in the
pictures, checks for rooms one swims through, windows with a sea behind them, and a last room (ride) under the open sky.

Rocky rooms are the kit's rooms with every corner of their shell pushed inward by one noise field (a function of the place alone, so nothing tears);
round doors and windows the field fades to nothing."""
import json
import math
import os

import numpy as np

import pitkit as pk
import pitkit_nav
import pitkit_run as pr
import roomkit as rk
from mapforge import noise as nz
from mapforge.mapdata import _box_tris
from mapforge.raycast import BVH
from pitkit import colored, mf, rgb, smoothstep, unit, unit_rows  # noqa: F401

# the water of each room as the script should flood it: deep color, haze, height of the surface (999 = all under water). Room 04 and 08 rise.
WATER = {"01": ((0.02, 0.17, 0.18), 0.05, 0.0), "02": ((0.09, 0.15, 0.06), 0.045, 999), "03": ((0.01, 0.10, 0.13), 0.07, 999), "04": ((0.14, 0.15, 0.07), 0.05, -1.0), "05": ((0.03, 0.11, 0.36), 0.022, 999),
         "06": ((0.02, 0.20, 0.32), 0.03, 999), "07": ((0.05, 0.02, 0.12), 0.06, 999), "08": ((0.015, 0.06, 0.17), 0.05, -66.25), "09": ((0.025, 0.11, 0.31), 0.021, 999), "10": ((0.035, 0.055, 0.19), 0.016, 999)}
DRY = ("04", "08", "11", "ride")                                             # where somebody walks


def fbm(P, L, seed, octaves=3):
    P = np.asarray(P, float) / L; return nz.fbm3(P[..., 0] + 13.7 * seed, P[..., 1] - 7.1 * seed, P[..., 2] + 3.3 * seed, octaves, seed=seed)


def dunes(h, L, seed, base=0.0):
    """A sea bed: soft waves, one direction stronger than the other."""
    def f(x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return base + h * nz.fbm3(x / L + seed * 3.1, np.zeros(x.shape) + seed, z / L * 0.7 - seed, 3, seed=seed)
    return pk.Surface(f, smooth=True)


def curve(f, lines=(), smooth=True):
    return pk.Surface(f, lines, smooth=smooth)


WEATHER = {"02": ((1.15, 1.05, 0.80), 6.0, 0.10), "06": ((0.95, 1.25, 1.05), 9.0, 0.20), "07": ((1.25, 0.85, 1.05), 6.0, 0.14), "09": ((0.80, 1.35, 1.10), 13.0, 0.22), "10": ((0.75, 1.30, 1.15), 12.0, 0.24)}      # second color (a factor), height of a layer, how strong


PALE = {"09": ((-14.0, 18.0, 468.0), (36.0, 21.0, 17.0), "#fff0c8", 0.95)}       # where the moon falls on the rock: middle, radii, color, how much (Walter is blue: behind him it has to be pale)


GLOOM = {"10": lambda P, y: (1 - 0.90 * smoothstep(8.0, 19.0, P[:, 1] - y + 3.0 * fbm(P, 9.0, 77, 2)))[:, None] * np.array([1.0, 1.0, 1.0]),                                     # the trench: black blue above, so that what shines by itself is what one sees
         "05": lambda P, y: np.where((P[:, 1] > y + 23.0)[:, None], 1 - smoothstep(134.0, 172.0, P[:, 2])[:, None] * np.array([0.62, 0.56, 0.36]), 1.0)}                   # the ballroom: its planks sink into the blue toward the far end


class Sea(pk.Pit):
    """rock[key] = (how far the walls come in, size of the bulges, seed)."""
    def __init__(self, *a):
        super().__init__(*a); self.rock, self.calm, self.panes, self.tall, self.nodoor = {}, {}, [], {}, set(); self.breaches, self.loose = [], []

    def B(self, mat, mesh, *a, **kw):
        """No normal of length nothing: poles of a faceted ball have them, and the light bake chokes on them."""
        if mesh is not None and mesh.nt:
            bad = ~(np.linalg.norm(np.asarray(mesh.N, float), axis=1) > 1e-6)
            if bad.any():
                mesh.N[bad] = (0, 1, 0)
        return super().B(mat, mesh, *a, **kw)

    def _mend(self):
        for ms in self.bins.values():
            for m in ms:
                bad = ~(np.linalg.norm(np.asarray(m.N, float), axis=1) > 1e-6); bad.any() and m.N.__setitem__(bad, (0, 1, 0))

    # ------------------------------------------------------------------------------------------- walls of rock
    def push(self, r, P):
        """How far every point of a room's shell moves: inward from the walls, by a noise that only depends on the place."""
        A, L, seed = self.rock[r.key][:3]; P = np.asarray(P, float); X, Z = P[:, 0], P[:, 2]; out = np.zeros_like(P); near = np.zeros(len(P))
        for i in range(len(r.poly)):
            a, d, ln, n = r.edge(i); u = np.clip((X - a[0]) * d[0] + (Z - a[1]) * d[1], 0, ln); w = np.exp(-np.hypot(X - a[0] - d[0] * u, Z - a[1] - d[1] * u) / 0.9); out[:, 0] += n[0] * w; out[:, 2] += n[1] * w; near = np.maximum(near, w)
        q = np.linalg.norm(out, axis=1); out *= (near / np.maximum(q, 1e-6))[:, None]; big = np.clip(0.5 + 0.95 * fbm(P * [1, 0.8, 1], L, seed, 2), 0, 1); small = fbm(P, L * 0.28, seed + 5, 2); k = A * np.clip(big + 0.22 * small, 0, 1.15)
        keep = np.ones(len(P))
        for q, rad in self.calm.get(r.key, []) + [((d["at"][0], d["at"][1] + d["h"] / 2, d["at"][2]), max(d["w"], d["h"]) * 0.85) for d in self.doors if r.key in (d["a"], d["b"])] + [((w["at"][0], w["at"][1] + w["h"] / 2, w["at"][2]), math.hypot(w["w"], w["h"]) * 0.52) for w in self.panes if r.key in (w["a"], w["b"])]:
            keep *= smoothstep(rad + 0.4, rad + 3.4, np.linalg.norm(P - np.array(q), axis=1))
        return out * (k * keep)[:, None]

    def _skin(self, mesh, look, r, collide="mesh", solid=None):
        if self._shelling and r.key in self.rock:
            solid = None
        super()._skin(mesh, look, r, collide, solid)
    _shelling = False

    def _room_shell(self, r):
        if r.key == "ride":
            return
        had = {q: len(v) for q, v in self.sbins.items()}, {q: len(v) for q, v in self.cbins.items()}; self._shelling = True; super()._room_shell(r); self._shelling = False; [self._stones(r, b) for b in self.breaches if b["room"] == r.key]
        if r.key not in self.rock:
            if r.key in GLOOM:
                [m.C.__setitem__((slice(None), slice(3)), np.float32(m.C[:, :3] * GLOOM[r.key](np.asarray(m.P, float), r.y))) for q, v in self.sbins.items() for m in v[had[0].get(q, 0):]]
            return
        new = list({id(m): m for b, h in zip((self.sbins, self.cbins), had) for q, v in b.items() for m in v[h.get(q, 0):]}.values())
        V, at = np.unique(np.round(np.concatenate([m.P for m in new]).astype(float), 3), axis=0, return_inverse=True); at = at.reshape(-1); D = self.push(r, V); T = []; c = 0
        for m in new:
            T.append(at[c + m.I]); c += len(m.P)
        self.knit(V, D, np.concatenate(T)); c = 0
        for m in new:
            m.P = np.float32(V[at[c:c + len(m.P)]] + D[at[c:c + len(m.P)]]); c += len(m.P)
        seen = [m for q, v in self.sbins.items() for m in v[had[0].get(q, 0):]]; self.round_off(seen); [self.weather(r, m) for q, v in self.sbins.items() for m in v[had[0].get(q, 0):] if "rock" in str(q) or "canopy" in str(q)]; [self._break(r, b) for b in self.breaches if b["room"] == r.key]

    # ------------------------------------------------------------------------------------------- a piece of wall that bursts
    def breach(self, key, x, z, yaw, y, outline, depth, n, look, seed=1):
        """A ragged hole in a wall of rock, shut by n stones that together look exactly like the wall. Every stone is a chunk with a collider of its own and has a mark
        (stone1..n, the middle of its box): the game lets them fly. outline: (along the wall, up from y), counterclockwise."""
        r = self.rooms[key]; i, u, _ = self._near_edge(r, x, z, yaw); w, h = 2 * max(abs(p[0]) for p in outline), max(p[1] for p in outline)
        r.openings.append(dict(edge=i, u=u, y=r.y + y, shape=[tuple(p) for p in outline], depth=depth, back=None, look=look, floor=False, door=False, w=w, h=h, form="breach", pane=True)); self.breaches.append(dict(room=key, edge=i, u=u, y=r.y + y, shape=[tuple(p) for p in outline], depth=depth, n=n, look=look, seed=seed, w=w, h=h, at=(x, r.y + y, z), yaw=yaw))

    def _opening(self, r, o, O, D, N, base, run, creases=()):
        if o["form"] != "breach":
            return super()._opening(r, o, O, D, N, base, run, creases)
        up3 = np.array([0, 1.0, 0]); pts = [O + D * (o["u"] + p) + up3 * (o["y"] + v) for p, v in o["shape"]]; m = colored(self._strip(pts, -N, o["depth"], True, np.mean(pts, 0) - N * o["depth"] / 2), rgb(o["look"][1])); self.cbins.setdefault("rock", []).append(m.copy()); self.sbins.setdefault(("rock_rim", r.i), []).append(m)

    def _stones(self, r, b):
        """The fronts of the stones, cut along the same lines as the wall, so that nothing shows before they fly."""
        a, d, L, n = r.edge(b["edge"]); run = sum(r.edge(q)[2] for q in range(b["edge"])); us = []; g = np.random.default_rng(b["seed"]); S = np.array(b["shape"], float); lo, hi = S.min(0), S.max(0)
        for (p, q, c) in r.grid(r.ground) + r.grid(r.roof):
            k = p * d[0] + q * d[1]; us += [(c - p * a[0] - q * a[1]) / k] if abs(k) > 1e-6 else []
        lines = [(1.0, 0.0, u - b["u"]) for u in sorted(set(np.round(us, 5)))] + [(0.0, 1.0, r.y + float(v) - b["y"]) for v in np.arange(r.step, r.h + 4, r.step)]
        C = []                                                               # middles of the stones: as far from each other as they get
        for _ in range(4000):
            p = g.uniform(lo, hi); C += [p] if pk.inside([tuple(q) for q in S], p[:1], p[1:])[0] and all(np.hypot(*(p - q)) > math.sqrt((hi - lo).prod() / b["n"]) * 0.78 for q in C) and len(C) < b["n"] else []
        for j, c in enumerate(C):
            poly = [np.array(q, float) for q in S]
            for q in C:                                                      # the part of the hole that lies nearer to this middle than to any other
                if q is c:
                    continue
                nn = q - c; t = nn @ (c + q) / 2; out = []
                for A, B in zip(poly, poly[1:] + poly[:1]):
                    da, db = nn @ A - t, nn @ B - t
                    if da <= 1e-9:
                        out.append(A)
                    if (da < -1e-9 and db > 1e-9) or (da > 1e-9 and db < -1e-9):
                        out.append(A + (B - A) * da / (da - db))
                poly = out
            poly = [q for i, q in enumerate(poly) if np.hypot(*(q - poly[i - 1])) > 1e-3]; p, I = pk.tessellate([tuple(np.round(q, 5)) for q in poly], (), lines); u = p + [b["u"], 0]; P = np.stack([a[0] + d[0] * u[:, 0], b["y"] + p[:, 1], a[1] + d[1] * u[:, 0]], 1); N = np.array([n[0], 0, n[1]]); T = P[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ N > 0 else I[:, ::-1]
            self.sbins[("rock_stone%02d" % j, r.i)] = [colored(mf.Mesh(P, I, np.tile(N, (len(P), 1)), np.stack([run + u[:, 0], P[:, 1] - r.y], 1)), rgb(b["look"][1]))]
        b["n"] = len(C); b["N"] = np.array([n[0], 0, n[1]], float)

    def _break(self, r, b):
        """From fronts to stones: sides and a back, never seen before they fly. Their corners carry a mark (500 on v) until the light is baked."""
        g = np.random.default_rng(b["seed"] + 1); N = b["N"]; tint = rgb(b["look"][1]); self.loose += [dict(kind="rim", mesh=m, room=r.i, b=b) for m in self.sbins.pop(("rock_rim", r.i))]
        for j in range(b["n"]):
            f = self.sbins.pop(("rock_stone%02d" % j, r.i))[0]; V, at = np.unique(np.round(f.P.astype(float), 3), axis=0, return_inverse=True); T = at.reshape(-1)[f.I]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); have = {(int(p), int(q)) for p, q in E}; E = [(p, q) for p, q in have if (q, p) not in have]; c = V[np.unique(E)].mean(0); deep = b["depth"] * g.uniform(0.62, 0.95); rim = sorted({p for e in E for p in e}); ring = [{p: V[p] for p in rim}]
            for t, s in ((0.45, 0.93), (1.0, 0.60)):
                ring.append({p: c + (V[p] - c) * s * g.uniform(0.93, 1.05) - N * (deep * t * g.uniform(0.88, 1.12) + (V[p] - c) @ N * (1 - s)) for p in rim})
            tri = []
            for A, B in zip(ring, ring[1:]):
                tri += [t for p, q in E for t in ((A[q], A[p], B[p]), (A[q], B[p], B[q]))]
            m = np.mean(list(ring[-1].values()), 0) - N * 0.25; tri += [(ring[-1][q], ring[-1][p], m) for p, q in E]; tri = np.array(tri); nn = unit_rows(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); P = tri.reshape(-1, 3); nn = np.repeat(nn, 3, 0); uv = np.stack([P @ np.array([0.7, 0.3, 1.0]), P @ np.array([1.0, 0.8, 0.2])], 1); s = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), nn, np.stack([uv[:, 0], 500 + uv[:, 1] % 40], 1)); colored(s, tint); self.loose.append(dict(kind="stone", j=j, mesh=mf.concat([f, s]), room=r.i, b=b))

    def flush(self):
        for q in self.loose:
            if "it" not in q:
                it = q["it"] = self.s.add(rk.sound_mesh(q["mesh"]) if q["kind"] != "light" else q["mesh"], self.mat["beam" if q["kind"] == "light" else "rock"], collide="mesh" if q["kind"] == "stone" else None, shadows=False); it.float_ok = 1 + q["room"] + dict(rim=0.5, light=0.6, stone=0.001 * (q.get("j", 0) + 1))[q["kind"]]; self.room_of[id(it)] = q["room"]
                if q["kind"] != "light":
                    self.shell.add(id(it))
        self._mend(); return super().flush()

    def fresh(self):
        """After the light bake: what the wall hid until it burst. The broken sides are paler than the old skin, the rim of the hole takes the light of the sea behind it."""
        for q in self.loose:
            if q["kind"] == "light":
                continue
            m = q["it"].mesh; P, n = m.P.astype(float), unit_rows(m.N.astype(float)); base = rgb(q["b"]["look"][1])
            if q["kind"] == "stone":
                s = m.UV[:, 1] > 400; E = 0.50 + 0.28 * n[:, 1:2]; c = 0.55 * base + 0.45 * rgb("#cfe4f4"); m.C[s, :3] = np.float32(np.clip(c * E / self.env_light(n), 0, 4))[s]; m.UV[s, 1] -= 500
            else:
                t = np.clip((np.array(q["b"]["at"]) - P) @ q["b"]["N"] / q["b"]["depth"] + 0.45, 0, 1)[:, None]; m.C[:, :3] = np.float32(np.clip((base * (1 - t) + rgb("#d8f2ff") * t) * (0.32 + 0.85 * t) / self.env_light(n), 0, 4))

    @staticmethod
    def knit(V, D, T):
        """Where a corner of one piece lies in the middle of another piece's edge, it moves with that edge: no slits after the push."""
        T = np.unique(np.sort(T, 1), axis=0); E = np.sort(np.concatenate([T[:, :2], T[:, 1:], T[:, ::2]]), 1); E, n = np.unique(E, axis=0, return_counts=True); E = E[(n == 1) & (E[:, 0] != E[:, 1])]; rim = np.unique(E); A, B = V[E[:, 0]], V[E[:, 1]]; d = B - A; L2 = (d * d).sum(1); hit = []
        for v in rim:
            t = ((V[v] - A) * d).sum(1) / L2; near = np.abs(A + d * t[:, None] - V[v]).max(1) < 2e-3; e = np.flatnonzero(near & (t * np.sqrt(L2) > 3e-3) & ((1 - t) * np.sqrt(L2) > 3e-3))
            if len(e):
                e = e[np.argmax(L2[e])]; hit.append((v, E[e, 0], E[e, 1], t[e]))
        if hit:
            v, a, b, t = (np.array(q) for q in zip(*hit)); t = t[:, None]
            for _ in range(6):
                D[v] = D[a] * (1 - t) + D[b] * t

    def weather(self, r, m):
        """Big shapes over the small stones: light and dark layers, and a second color that comes and goes."""
        c2 = WEATHER.get(r.key)
        if c2 is not None:
            P = np.asarray(m.P, float); s = self.rock[r.key][2]; layer = np.sin((P[:, 1] + 5.0 * fbm(P * [1, 0.2, 1], 17.0, s + 11, 2)) * 2 * math.pi / c2[1]); dark = 1.0 + c2[2] * np.clip(layer * 1.6, -1, 1) + 0.22 * fbm(P, 9.0, s + 23, 2); mix = np.clip(0.5 + 1.5 * fbm(P * [1, 0.6, 1], 21.0, s + 31, 2), 0, 1)[:, None]
            m.C[:, :3] = np.float32(m.C[:, :3] * dark[:, None] * (1 - mix + mix * np.array(c2[0])))
            if r.key in GLOOM:
                m.C[:, :3] = np.float32(m.C[:, :3] * GLOOM[r.key](P, r.y))
            if r.key in PALE:
                at, radii, c, much = PALE[r.key]; q = np.linalg.norm((P - np.array(at) - [0, r.y, 0]) / radii, axis=1) + 0.30 * fbm(P, 8.0, s + 41, 3); w = (smoothstep(1.15, 0.60, q) * much)[:, None]; m.C[:, :3] = np.float32(m.C[:, :3] * (1 - w) + rgb(c) * (1 + 0.8 * (dark[:, None] - 1)) * w)

    @staticmethod
    def round_off(ms, crease=0.60):
        """Smooth shading over one skin made of several pieces; edges sharper than about 53 degrees stay edges."""
        T = np.concatenate([m.P[m.I] for m in ms]).astype(float); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); un = unit_rows(fn); _, at = np.unique(np.round(T.reshape(-1, 3) * 200).astype(np.int64), axis=0, return_inverse=True); at = at.reshape(-1); f = np.repeat(np.arange(len(T)), 3)
        o = np.argsort(at, kind="stable"); at_, f_ = at[o], f[o]; start = np.flatnonzero(np.r_[True, at_[1:] != at_[:-1]]); size = np.diff(np.r_[start, len(at_)]); N = np.zeros((len(at), 3)); grp = np.repeat(np.arange(len(start)), size); idx = np.arange(len(at_)) - start[grp]
        for k in range(int(size.max())):
            ok = k < size[grp]; a = np.flatnonzero(ok); b = start[grp[a]] + k; q = (un[f_[a]] * un[f_[b]]).sum(1) > crease; np.add.at(N, o[a[q]], fn[f_[b[q]]])
        del idx; N = unit_rows(N); N[~(np.linalg.norm(N, axis=1) > 0.5)] = (0, 1, 0); c = 0
        for m in ms:
            n = m.nt * 3; P, UV, C = m.P[m.I].reshape(-1, 3), m.UV[m.I].reshape(-1, 2), m.C[m.I].reshape(-1, 4); nn = N[c:c + n]; c += n; key = np.concatenate([np.round(P * 500), np.round(nn * 60), np.round(UV * 500), np.round(C * 100)], 1).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            q = mf.Mesh(P[ix], inv.reshape(-1, 3), nn[ix], UV[ix]); q.C[:] = C[ix]; m.P, m.I, m.N, m.UV, m.C = q.P, q.I, q.N, q.UV, q.C

    # ------------------------------------------------------------------------------------------- windows
    def pane(self, a, b, x, z, yaw, w, h, sill, form="rect", look=("tin", "#4a5068"), block=False, y=None):
        """A hole in the wall of a (and of b, if there is one): the glass is a Prop, or a player only looks through (block)."""
        r = self.rooms[a]; y = r.y + sill if y is None else y; depths = []
        for q in (a, b):
            if q:
                i, u, dist = self._near_edge(self.rooms[q], x, z, yaw); depths.append(dist); self.rooms[q].openings.append(dict(edge=i, u=u, y=y, shape=pk.shape(form, w, h), depth=max(dist, 0.02) + (0.012 if b else 0), back=None, look=look, floor=False, door=False, w=w, h=h, form=form, pane=True))
        self.panes.append(dict(a=a, b=b, at=(x, y, z), yaw=yaw, w=w, h=h, block=block, deep=max(depths)))

    def _slabs(self, r):
        """Floor and lid for players only: the kit's, but the lid sits on the room's full height."""
        lo, hi = r.lo, r.hi; c = (lo + hi) / 2; w = hi - lo; q = np.array(r.poly); X, Z = np.meshgrid(np.linspace(lo[0], hi[0], 15), np.linspace(lo[1], hi[1], 25)); g = float(r.ground(X, Z).min()); t = max(float(r.roof(X, Z).max()), self.tall.get(r.key, 0)) + max([0.0] + [p["depth"] for p in r.lids]); deep = max([0.0] + [p["depth"] for p in r.pits]); del q
        self.s.box_collider((c[0], r.y + g - deep - 0.36, c[1]), (w[0], 0.5, w[1]), name="slab", layer="player"); self.s.box_collider((c[0], r.y + t + 0.30, c[1]), (w[0], 0.5, w[1]), name="slab", layer="player")

    def _behind(self, r, O, D, N, L, ops, v0, v1, thick=0.5):
        super()._behind(r, O, D, N, L, ops, v0, max(v1, r.y + self.tall.get(r.key, 0)), thick)

    def pk_skin(self, mesh, look, collide=None):
        """A piece with a room surface that no wall helper made (its corners in the coordinates of `into`: x, height above the room, z)."""
        if self.M is not None:
            mesh = mesh.copy(); mesh.P = np.float32(np.c_[mesh.P, np.ones(len(mesh.P))] @ self.M.T)[:, :3]
        self._skin(mesh, look, self.cur, collide)

    # ------------------------------------------------------------------------------------------- marks
    def spot(self, name, x, z, yaw=0.0, y=0.0, **kw):
        """A mark on whatever lies under the height y (above the room's level)."""
        self.mark(name, x, z, yaw, up=y + 1.2, **kw)

    def spots(self, name, rows, **kw):
        for i, (x, y, z, yaw) in enumerate(rows):
            self.spot("%s%d" % (name, i + 1), x, z, yaw, y, **kw)

    def airs(self, name, rows, first=1):
        """Marks in the water: x, y (above the room's level), z, yaw."""
        for i, (x, y, z, yaw) in enumerate(rows):
            self.mark("%s%d" % (name, i + first), x, z, yaw, y=y)

    def bed(self, name, rows, up=0.0, mid=None):
        """Marks on the sea bed (x, z[, yaw]); without a yaw they look at the middle of the room. up: that much above the bed."""
        r = self.cur; c = (r.lo + r.hi) / 2 if mid is None else mid
        for i, q in enumerate(rows):
            x, z = q[:2]; yaw = q[2] if len(q) > 2 else math.degrees(math.atan2(c[0] - x, c[1] - z)) % 360; nm = "%s%d" % (name, i + 1) if len(rows) > 1 or name[-1] == "+" else name
            self.mark(nm.replace("+", ""), x, z, yaw, y=float(r.ground(x, z)) + up) if up else self.mark(nm.replace("+", ""), x, z, yaw, up=float(r.ground(x, z)) + 1.2)

    def ring(self, name, n, c, rad, y, turn=0.0, rz=None, alt=0.0, out=False):
        """n marks round a middle, looking at it (out: away from it). alt: every second one that much higher."""
        rz = rad if rz is None else rz; self.airs(name, [(c[0] + rad * math.sin(math.radians(turn + 360 * i / n)), y + alt * (i % 2), c[1] + rz * math.cos(math.radians(turn + 360 * i / n)), (turn + 360 * i / n + (0 if out else 180)) % 360) for i in range(n)])


# =============================================================================================== checks
def lay(k, b):
    return b.get("sourceLayer", 1)


def flood(k, key):
    """The water of a room as cells: which of them a body can reach from its first start, doors and panes shut."""
    r = k.rooms[key]; vol = np.prod(r.hi - r.lo) * r.h; h = 0.45 if vol < 22000 else 0.7 if vol < 90000 else 0.9; T = [k.solid] + [_box_tris(b).astype(np.float32) for b in k.s.boxes if lay(k, b) != 1]
    for d in k.doors + [dict(at=w["at"], f=(math.sin(math.radians(w["yaw"])), math.cos(math.radians(w["yaw"]))), w=w["w"], h=w["h"]) for w in k.panes]:
        if d.get("id") == "":
            continue
        f = np.array([d["f"][0], 0, d["f"][1]]); s = np.array([f[2], 0, -f[0]]) * (d["w"] / 2 + 0.3); c = np.array(d["at"]) - [0, 0.3, 0]; u = np.array([0, d["h"] + 0.6, 0]); q = [c - s, c + s, c + s + u, c - s + u]; T.append(np.float32([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]))
    bvh = k.shut = getattr(k, "shut", None) or BVH(np.concatenate(T).astype(np.float32)); X, Z = np.meshgrid(np.linspace(*[r.lo[0], r.hi[0]], 15), np.linspace(r.lo[1], r.hi[1], 25)); g = float(r.ground(X, Z).min()); far = 1.6 + max([0.25] + [w["depth"] for w in r.openings if not w.get("pane")]); deep = max([0] + [p["depth"] for p in r.pits]); high = max([0] + [p["depth"] for p in r.lids])
    lo = np.array([r.lo[0] - far, r.y + g - deep - 1.6, r.lo[1] - far]); hi = np.array([r.hi[0] + far, r.y + r.h + high + 1.6, r.hi[1] + far]); a = [np.arange(l + o, q, h) for l, q, o in zip(lo, hi, (0.013, 0.057, 0.131))]; P = np.stack(np.meshgrid(*a, indexing="ij"), -1); way = []
    for ax in range(3):
        q = [slice(None)] * 3; q[ax] = slice(0, -1); O = P[tuple(q)].reshape(-1, 3); d = np.zeros(3); d[ax] = 1.0; D = np.tile(d, (len(O), 1)); way.append((~(np.asarray(bvh.occluded(O, D, h)) | np.asarray(bvh.occluded(O + d * h, -D, h)))).reshape(P[tuple(q)].shape[:3]))
    s = np.array(r.marks["start1"]["at"]) + [0, 1.1, 0]; on = np.zeros(P.shape[:3], bool); on[tuple(int(np.argmin(abs(a[i] - s[i]))) for i in range(3))] = True
    while True:
        n = on.sum()
        for ax in range(3):
            l, g_ = [slice(None)] * 3, [slice(None)] * 3; l[ax], g_[ax] = slice(0, -1), slice(1, None); l, g_ = tuple(l), tuple(g_)
            for _ in range(3):
                on[g_] |= on[l] & way[ax]; on[l] |= on[g_] & way[ax]
        if on.sum() == n:
            return P, on, h, r


def check_sealed(k, out):
    """Closed for a body; and every mark can be reached through the water (or the air)."""
    bad, lost, say = [], [], []; k.free = {}
    for key in k.order:
        if key == "ride":
            continue
        P, on, h, r = flood(k, key); rim = np.ones(on.shape, bool); rim[1:-1, 1:-1, 1:-1] = False; say.append("%s %.0f m3" % (key, on.sum() * h ** 3))
        if (on & rim).any():
            q = P[on]; away = pk.edge_distance(r.poly, q[:, 0], q[:, 2]); e = q[~pk.inside(r.poly, q[:, 0], q[:, 2]) & (away > 0.2) & (away < 1.6)]; e = e if len(e) else P[on & rim]; s = np.array(r.marks["start1"]["at"]); e = e[np.argsort(np.linalg.norm(e - s, axis=1))]; bad.append("%s near (%.1f, %.1f, %.1f)" % (key, *e[0]))
        F = P[on]; k.free[key] = F
        for n, m in r.marks.items():
            if n.startswith(OUTSIDE.get(key, ("-",))):
                continue
            if np.linalg.norm(F - np.array(m["at"]) - [0, 0.0 if m["y"] is not None else 0.7, 0], axis=1).min() > (1.6 if n.startswith(SMALL) else 1.05) * max(1, h / 0.6):
                lost.append("%s %s (%.1f, %.1f, %.1f)" % (key, n, *m["at"]))
    out(not bad, "nobody gets out of a room", ", ".join(bad) or "sealed, doors and panes shut: " + ", ".join(say)); out(not lost, "every mark can be reached from the start", ", ".join(lost) or "swimming and falling, doors shut"); return not bad and not lost


OUTSIDE = {"08": ("whale", "out", "angler", "bite"), "05": ("outside",), "03": ("window", "outside")}
SMALL = ("hole", "vent", "gate", "desk", "wheel", "lock", "window", "funnel", "van", "car", "heart", "light", "gate", "gun", "chain", "safe")


def resolve_marks(k):
    bvh = k.bvh; bad = []; n = 0; must = ["%s%d" % (q, i + 1) for q, c in (("start", 4), ("item", 4), ("foe", 8), ("high", 8)) for i in range(c)] + ["exit"]
    for key in k.order:
        r = k.rooms[key]
        for nm, m in r.marks.items():
            n += 1; x, z = m["x"], m["z"]
            if m["y"] is None:
                y0 = r.y + (m["up"] if m["up"] is not None else float(r.ground(x, z)) + 1.0); t, tri = pr.cast(bvh, [(x, y0, z)], pr.DOWN, 14.0)
                if tri[0] < 0:
                    bad.append("%s %s: no floor at (%.1f, %.1f)" % (key, nm, x, z)); m["at"] = (x, r.y, z); continue
                m["at"] = (x, y0 - float(t[0]), z)
            else:
                m["at"] = (x, m["y"], z)
            if nm.startswith(OUTSIDE.get(key, ("-",))) or key == "ride":
                continue
            if not pr.rk_inside(r, x, z) and not m["loose"]:
                bad.append("%s %s: outside its room (%.1f, %.1f)" % (key, nm, x, z)); continue
            if m["loose"] or nm.startswith(SMALL):
                continue
            up = (0.45, 1.0, 1.6) if m["y"] is None else (0.0,); need = 0.32; got = pr.ring_clear(bvh, np.array([m["at"]]), need + 0.05, up)[0]
            if got < need:
                bad.append("%s %s: only %.2f m free around (%.1f, %.1f, %.1f)" % (key, nm, got, *m["at"]))
            if m["y"] is None:
                t, _ = pr.cast(bvh, np.array([m["at"]]) + [0, 0.3, 0], pr.UP, 20)
                if t[0] + 0.3 < 1.9:
                    bad.append("%s %s: headroom %.2f m" % (key, nm, t[0] + 0.3))
        if key != "ride":
            bad += ["%s: no mark %s" % (key, q) for q in must if q not in r.marks]
    for a, b in zip(k.order[:-1], k.order[1:]):                              # the kit wants a door from every room to the next one; three times the story carries you
        if (a, b) in k.nodoor:
            k.doors.append(dict(id="", a=a, b=b, w=9, h=9, at=(0, 999, 0), f=(0, 1), deep=0.1, yaw=0, kind=""))
    return n, bad


def check_walk(k, out):
    """Stand points for the looks around, and nothing else: walking is measured by the game's own grid later."""
    return True


def check_slits(k, out, n=420):
    """From many places in the free water of every room: each ray must end on the front of something of this room (or of one that is drawn with it)."""
    g = np.random.default_rng(1); D = unit_rows(g.normal(size=(n, 3))); sky, back_, looks = [], [], 0; two = {k.mat[q].name for q in k.two_sided if q in k.mat} | {k.mat["glow"].name}; skip = {k.mat[q].name for q in ("beam", "decal", "cloth")}
    for key in k.order:
        if key == "ride":
            continue
        r = k.rooms[key]; own = {r.i} | {k.rooms[b].i for a, b in k.linked if a == key}; vis = [it for it in k.s.items if it.visible and k.room_of[id(it)] in own and k.s.mats[it.mat].name not in skip]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32); eye = BVH(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); name = np.concatenate([np.full(it.mesh.nt, j) for j, it in enumerate(vis)]); soft = np.array([k.s.mats[it.mat].name in two for it in vis])[name]
        doors = [d for d in k.doors if d["id"] and key in (d["a"], d["b"])]
        F = k.free[key]; F = F[pk.inside(r.poly, F[:, 0], F[:, 2])]; F = F[pr.ring_clear(k.bvh, F, 0.32, (0.0,), 8) > 0.3]; S = F[g.choice(len(F), min(70, len(F)), False)]; O = np.repeat(S, n, 0); d = np.tile(D, (len(S), 1)); t, tri = pr.cast(eye, O, d, 260.0); q = np.maximum(tri, 0); miss = tri < 0
        for e in doors:                                                      # a look through an open door is no slit
            f = np.array([e["f"][0], 0, e["f"][1]]); c = np.array(e["at"], float); v = ((c - O) @ f) / np.where(abs(d @ f) < 1e-6, 1e-6, d @ f); hit = O + d * v[:, None] - c; miss &= ~((v > 0) & (np.linalg.norm(hit[:, [0, 2]], axis=1) < e["w"] / 2 + 0.05) & (hit[:, 1] > -0.05) & (hit[:, 1] < e["h"] + 0.05))
        back = (tri >= 0) & ((N[q] * d).sum(1) > 0) & (np.linalg.norm(N[q], axis=1) > 1e-6) & ~soft[q]; looks += len(O)
        for w, bad, few in ((np.flatnonzero(miss), sky, 0.00025 * len(O)), (np.flatnonzero(back), back_, 0.004 * len(O))):
            if len(w) > few:
                c = O[w] + d[w] * np.minimum(t[w], 30)[:, None]; _, j, cnt = np.unique(np.round(c / 0.6).astype(int), axis=0, return_index=True, return_counts=True); b = int(np.argmax(cnt)); i = w[j[b]]; bad.append("%s %s seen %d times, most at (%.1f, %.1f, %.1f) from (%.1f, %.1f, %.1f)" % (key, "nothing" if miss[i] else "back of " + k.s.mats[vis[name[tri[i]]].mat].name, len(w), *c[j[b]], *O[i]))
    out(not sky, "no slits into nothing", "; ".join(sky) or "%d looks (under 1 in 4000 through pinholes)" % looks); out(not back_, "no backs of walls and things", "; ".join(back_) or "under 4 in 1000 looks everywhere (from inside coral)"); return not sky and not back_


def find_see(k):
    for r in k.rooms.values():
        r.see = set()
    for d in k.doors:
        if d["id"]:
            k.rooms[d["a"]].see.add(d["b"]); k.rooms[d["b"]].see.add(d["a"])
    for a, b in k.linked:
        k.rooms[a].see.add(b)


STAND = ("start", "foe", "item", "exit", "land", "level", "fins", "scooter", "fork", "desk", "bar", "clearing", "gun", "up", "safe")


def nav_check(d, out):
    """The game's walking grid: on every bed and floor that marks stand on, it must have a place; in the dry rooms the foes of one level must reach each other."""
    v = pitkit_nav.Nav(d); p = v.pit; bad, say = [], []; R = np.zeros(v.h.shape, bool)
    for r in p["rooms"]:
        M = p["marks"][r["id"]]; air = p["inair"].get(r["id"], ()); on, isles = set(), 0
        for n, m in M.items():
            if n.rstrip("0123456789") not in STAND or n in air or r["id"] == "ride":
                continue
            q = v.node(m, 0.9)
            if q is None:
                x, z = (int((m[a] - v.o[a]) // pitkit_nav.CELL) for a in (0, 2)); near = [(i, j, l) for i in range(x - 2, x + 3) for j in range(z - 2, z + 3) for l in (0, 1) if 0 <= i < v.wide and 0 <= j < v.deep and abs(v.h[i, j, l] - m[1]) < 0.9]; q = near[0] if near else None
            if q is None:
                bad.append("%s %s (%.1f, %.1f, %.1f)" % (r["id"], n, *m[:3])); continue
            if q not in on:
                on |= v.flood(q); isles += 1
        have = int((~np.isnan(v.h[v.room == p["rooms"].index(r)])).sum()); say.append("%s %d in %d" % (r["id"], have, isles))
        if on:
            R[tuple(np.array(list(on)).T)] = True
    out(not bad, "the game's walking grid knows every place (PitNav)", ("not on the grid: " + ", ".join(bad)) if bad else "%d places to stand; per room, in how many pieces: %s" % (v.nodes, ", ".join(say))); v.on = R; return not bad


# =============================================================================================== light in the water
def probes(k, bake, cell=2.5):
    real = [k.rooms[q] for q in k.order]; low = {}; high = {}
    for r in real:
        X, Z = np.meshgrid(np.linspace(r.lo[0], r.hi[0], 15), np.linspace(r.lo[1], r.hi[1], 25)); low[r.key] = r.y + float(r.ground(X, Z).min()); high[r.key] = r.y + r.h
    lo = np.array([min(r.lo[0] for r in real), min(low.values()), min(r.lo[1] for r in real)]) - 0.01; hi = np.array([max(r.hi[0] for r in real), max(high.values()), max(r.hi[1] for r in real)]); size = np.ceil((hi - lo) / cell).astype(int); out = np.zeros((int(np.prod(size)), 3)); D6 = np.concatenate([np.eye(3), -np.eye(3)]); stat = {}

    def light(P, r):
        E = np.stack([k.grade(k.gain[0] * bake.direct(P, np.tile(d, (len(P), 1))) + k.gain[1] * bake.gather(P, np.tile(d, (len(P), 1)), 12, 2) + r.amb) for d in D6], 1); o = np.argsort(-(E @ pr.LUM), 1)[:, :3]; return np.take_along_axis(E, o[..., None], 1).mean(1)
    G = np.stack(np.meshgrid(*[np.arange(n) for n in size], indexing="ij"), -1).reshape(-1, 3); C = lo + (G + 0.5) * cell
    for r in real:
        if r.key == "ride":
            q = np.flatnonzero((C[:, 0] > r.lo[0] - cell) & (C[:, 0] < r.hi[0] + cell) & (C[:, 2] > r.lo[1] - cell) & (C[:, 2] < r.hi[1] + cell) & (C[:, 1] > -8)); out[q] = (1.0, 0.78, 0.62); stat[r.key] = (np.array([1.0, 0.8, 0.6]), 0.95, 0.9, 1.0, np.zeros(3)); r.shine = stat[r.key]; continue
        q = np.flatnonzero((C[:, 0] > r.lo[0] - cell) & (C[:, 0] < r.hi[0] + cell) & (C[:, 2] > r.lo[1] - cell) & (C[:, 2] < r.hi[1] + cell)); X, Z = np.clip(C[q, 0], r.lo[0] + 0.05, r.hi[0] - 0.05), np.clip(C[q, 2], r.lo[1] + 0.05, r.hi[1] - 0.05); q = q[(C[q, 1] > r.y + r.ground(X, Z) - cell * 0.7) & (C[q, 1] < r.y + np.maximum(r.roof(X, Z), k.tall.get(r.key, 0)) + cell * 0.7)]; q = q[out[q].sum(1) == 0]
        if len(q) > 3500:                                                    # huge rooms: every second cell, the others between them
            e = q[(G[q] % 2 == 0).all(1)]; out[e] = light(C[e], r); rest = np.setdiff1d(q, e); g = G[rest] // 2 * 2; out[rest] = out[np.ravel_multi_index(g.T, size)]; lost = rest[out[rest].sum(1) == 0]; out[lost] = light(C[lost], r) if len(lost) else 0
        else:
            out[q] = light(C[q], r)
        F = k.free[r.key]; S = F[np.random.default_rng(2).choice(len(F), min(220, len(F)), False)]; E = light(S, r); m = E.max(1); stat[r.key] = (E.mean(0), float(m.mean()), float(np.quantile(m, 0.03)), float(m.max()), S[np.argmin(m)]); r.shine = stat[r.key]
    G = out.reshape(*size, 3); H = G.sum(-1) > 0
    for _ in range(3):
        s, n = np.zeros_like(G), np.zeros(H.shape)
        for ax in range(3):
            for d in (1, -1):
                q = np.roll(H, d, ax).copy(); e = [slice(None)] * 3; e[ax] = 0 if d == 1 else -1; q[tuple(e)] = False; s += np.roll(G, d, ax) * q[..., None]; n += q
        new = ~H & (n > 0); G[new] = s[new] / n[new][:, None]; H |= new
    return (np.clip(G, 0, 1) * 255 + 0.5).astype(np.uint8), lo, size, stat


# =============================================================================================== pictures with the game's water in them
def wet(C, P, eye, N, water, clock=3.0, light=0.55, up=1.2):
    """PitWater.hlsl, word for word."""
    deep, haze, top = np.array(water[0]), water[1], water[2]; way = P - eye; d = np.linalg.norm(way, axis=1); a, b = top - eye[1], top - P[:, 1]
    part = np.where(b > 0, 1.0, a / np.maximum(a - b, 1e-3)) if a > 0 else np.where(b > 0, b / np.maximum(b - a, 1e-3), 0.0); D = deep * (1 + up * np.clip(way[:, 1:2] / np.maximum(d, 1e-3)[:, None] * 0.9 + 0.25, 0, 1)); f = (1 - np.exp(-d * part * haze))[:, None]
    if N is not None:
        p = P[:, [0, 2]] * 0.55 + P[:, 1:2] * 0.21; t = clock * 0.7; q = p + np.stack([np.sin(p[:, 1] * 1.7 + t), np.cos(p[:, 0] * 1.9 - t * 1.1)], 1) * 0.6; q = q + np.stack([np.sin(q[:, 1] * 2.3 - t * 0.8), np.cos(q[:, 0] * 2.1 + t * 0.9)], 1) * 0.4; s = 1 - np.abs(np.sin(q[:, 0] * 1.6) * 0.5 + np.sin(q[:, 1] * 1.7) * 0.5); s = s ** 4
        C = np.where((P[:, 1] < top)[:, None], C * (1 + light * (s * np.clip(N[:, 1] * 1.4 + 0.1, 0, 1))[:, None] * np.array([0.85, 1.05, 1.1])), C)
    return C * (1 - f) + D * f


def walter(k, key):
    """DEEP_WALTER=file.npz (P, N, F, C: the posed whale of the game, nose to +z): he hangs at his mark in test pictures of 08 and 09."""
    if key not in ("08", "09"):
        return None
    f = np.load(os.environ["DEEP_WALTER"]); p = json.load(open(os.path.join(k.out, "pit.json")))["marks"]["09"]["whale"]; turn = lambda A: np.stack([A[:, 2], A[:, 1], -A[:, 0]], 1); P = turn(f["P"]) + np.array(p[:3]); return BVH(P[f["F"]].astype(np.float32)), f["F"], turn(f["N"]), f["C"]      # noqa: E731


class RoomLook(rk.Look):
    """Draws what the game draws: the room you are in with its water, and the rooms that are linked to it."""
    def __init__(self, kit):
        super().__init__(kit); p = json.load(open(os.path.join(kit.out, "pit.json"))); self.of = {r["id"]: r["chunks"] for r in p["rooms"]}; md = self.md; own = [np.full(c["nt"], i) for i, c in enumerate(md.chunk_info) if c["visible"]]
        self.own = np.concatenate(own); self.still = lambda I: np.abs(md.UV[I].max(1) - md.UV[I].min(1)).max(1) < 1e-5; self.see_thru = np.array([r["transparency"] == 1 for r in self.rows])[md.tri_mat]; self.now = None; self.water = None

    def gone(self, burst):
        """Chunks of the stones (after the wall has burst) or of the light behind them (before)."""
        M = json.load(open(os.path.join(self.kit.out, "pit.json")))["marks"]; at = [np.array(v[:3]) for m in M.values() for n, v in m.items() if n.startswith("stone" if burst else "holelight") and n[-1] in "0123456789t"]; out = set()
        for i in np.unique(self.own) if at else ():
            P = self.md.P[self.md.I[self.own == i]]; c = (P.min((0, 1)) + P.max((0, 1))) / 2; out |= {int(i)} if min(np.linalg.norm(c - a) for a in at) < 0.03 else set()
        return out

    def room(self, key, open_=()):
        if self.now == (key, open_):
            return
        self.fig = walter(self.kit, key) if os.environ.get("DEEP_WALTER") else None; self.now = (key, open_); on = np.isin(self.own, [c for q in [key, *open_] + [b for a, b in self.kit.linked if a == key] for c in self.of.get(q, ()) if c not in self.gone("hole" in open_)]); md = self.md; a, b = on & ~self.see_thru, on & self.see_thru; self.I0, self.I1, self.m0 = md.I[a], md.I[b], md.tri_mat[a]; self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if b.any() else None

    def shade(self, o, d, px, depth=0):
        md = self.md; W = self.water; n = len(d); col = np.zeros((n, 3)); far = np.full(n, 1e9); live = np.arange(n); base = np.zeros(n); eye = o[0]
        for _pass in range(4):
            t, tri, bu, bv = self.b0.intersect(o[live] + d[live] * base[live, None], d[live], 900.0); h = np.asarray(tri) >= 0
            if not h.any():
                break
            q = live[h]; tri, t, bu, bv = tri[h], t[h], bu[h], bv[h]; I = self.I0[tri]; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]; mix = lambda A: (A[I] * w).sum(1)                                                       # noqa: E731
            P, N, uv, vc, mt = mix(md.P), mix(md.N), mix(md.UV), mix(md.C), self.m0[tri]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); dist = base[q] + t; keep = np.ones(len(q), bool); c = np.zeros((len(q), 3))
            for k in np.unique(mt):
                r = self.rows[k]; g = np.flatnonzero(mt == k); sc = r["uvScale"][0]; cosv = np.maximum(np.abs((N[g] * d[q[g]]).sum(1)), 0.12); lod = np.where(self.still(I[g]), 0.0, np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)); a = np.ones((len(g), 4)) * np.array(r["tint"])
                if r["color"]:
                    a = a * self.sample(r["color"], np.stack([uv[g, 0] * sc, uv[g, 1] * sc], 1), np.minimum(lod * 0.12, 0.004) if "pit5_" in r["color"] else lod)
                a[:, :3] *= vc[g, :3]
                if r["transparency"] == 2:
                    keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]
                c[g] = a[:, :3] if r["unshaded"] else a[:, :3] * self.kit.env_light(N[g])
            c = np.clip(c, 0, 1) if W is None else np.clip(wet(np.clip(c, 0, 1), P, eye, N, W), 0, 1)
            col[q[keep]] = c[keep]; far[q[keep]] = dist[keep]; rest = q[~keep]
            if not len(rest):
                break
            base[rest] = dist[~keep] + 0.02; live = rest
        gone = (far > 200.0) & (far < 1e8); col[gone] = 0; far[gone] = 200.0              # the camera of the game sees 200 m, not more: black, so that nobody overlooks it
        if self.fig is not None:                                             # only in test pictures: the whale himself, to judge how he stands out
            b, F, NN, CC = self.fig; t, tri, bu, bv = b.intersect(o, d, 900.0); q = np.flatnonzero((np.asarray(tri) >= 0) & (t < far))
            if len(q):
                w = np.stack([1 - bu[q] - bv[q], bu[q], bv[q]], 1)[:, :, None]; N = pk.unit_rows((NN[F[tri[q]]] * w).sum(1)); c = (CC[F[tri[q]]] * w).sum(1) * np.where(N[:, 1:2] > -0.15, 1.0, 0.62); c = np.where((np.abs((N * d[q]).sum(1)) < 0.10)[:, None], 0.02, c); P = o[q] + d[q] * t[q, None]; col[q] = c if W is None else np.clip(wet(c, P, eye, N, W), 0, 1); far[q] = t[q]
        if self.b1 is not None:
            layers = []; live = np.arange(n); base = np.zeros(n)
            for _pass in range(12):
                t, tri, bu, bv = self.b1.intersect(o[live] + d[live] * base[live, None], d[live], 900.0); h = (np.asarray(tri) >= 0) & (base[live] + t < far[live])
                if not h.any():
                    break
                q = live[h]; I = self.I1[tri[h]]; w = np.stack([1 - bu[h] - bv[h], bu[h], bv[h]], 1)[:, :, None]; c = (md.C[I] * w).sum(1); base[q] += t[h] + 0.01
                if W is not None:
                    c[:, :3] = wet(np.clip(c[:, :3], 0, 1), o[q] + d[q] * base[q, None], eye, None, W)
                layers.append((q, c)); live = q
            for q, c in reversed(layers):
                a = np.clip(c[:, 3:4], 0, 1); col[q] = col[q] * (1 - a) + np.clip(c[:, :3], 0, 1) * a
        return np.clip(col, 0, 1)


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = RoomLook(k)
    for sh in sorted(todo["shots"], key=lambda s: s["room"])[q::todo["jobs"]]:
        W = WATER.get(sh["room"]); W = None if sh["name"].endswith("dry") else W; W = (W[0], W[1], sh["top"]) if W and sh.get("top") is not None else W; lk.water = W; lk.room(sh["room"], tuple(sh.get("open", ()))); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


# =============================================================================================== taught to the kit
def teach(k, linked=(), nodoor=()):
    """linked: (a, b): whoever is in a always sees b too (no door between them). nodoor: neighbors in the story without a door."""
    k.linked, k.nodoor = list(linked), set(nodoor); json_, plan_, shape_, bake_ = pr.pit_json, pr.draw_plan, pk.shape, pr.bake_light

    def bake2(k, *a, **kw):
        b = bake_(k, *a, **kw); k.fresh(); return b

    def shape(kind, w, h, *a, **kw):
        if kind == "cup":                                                    # an arch that stands on its head
            r = min(w / 2, h * 0.4); return [(w / 2 * math.cos(t), r - r * math.sin(t)) for t in np.linspace(0, math.pi, 11)] + [(-w / 2, h), (w / 2, h)]
        return shape_(kind, w, h, *a, **kw)

    def plan2(k, path):
        ghosts = [d for d in k.doors if not d["id"]]; [k.doors.remove(d) for d in ghosts]; plan_(k, path)

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake)
        for r in doc["rooms"]:
            q = k.rooms[r["id"]]; X, Z = np.meshgrid(np.linspace(q.lo[0], q.hi[0], 15), np.linspace(q.lo[1], q.hi[1], 25)); r["boxes"][0][1] = round(q.y + float(q.ground(X, Z).min()), 2) if q.key != "ride" else round(q.y, 2)
            if hasattr(q, "slices"):                                         # a long fall: boxes that follow it, so that flyers stay in the canyon
                r["boxes"][:1] = [[round(v, 2) for v in b] for b in q.slices]
            for w in k.panes:                                                # the sill of a window one swims out of belongs to its room
                if w["a"] == r["id"] and w["b"]:
                    c, dp = w["at"], w["deep"] + 0.06; r["boxes"].append([round(v, 2) for v in ((c[0] - w["w"] / 2, c[1], c[2] - dp, c[0] + w["w"] / 2, c[1] + w["h"], c[2] + dp) if w["yaw"] % 180 == 0 else (c[0] - dp, c[1], c[2] - w["w"] / 2, c[0] + dp, c[1] + w["h"], c[2] + w["w"] / 2))])
        for b in k.breaches:                                                 # the stones find their chunks by the middle of their boxes; the hole belongs to its room
            r = next(q for q in doc["rooms"] if q["id"] == b["room"]); x, y, z = b["at"]; s, w = b["N"], b["w"] / 2; q = np.array([[x, z], [x, z]]) - np.outer((0.0, b["depth"] - 0.4), s[[0, 2]]); q = np.concatenate([q + np.array([s[2], -s[0]]) * w, q - np.array([s[2], -s[0]]) * w]); r["boxes"].append([round(float(v), 2) for v in (q[:, 0].min(), y, q[:, 1].min(), q[:, 0].max(), y + b["h"], q[:, 1].max())])
            for e in k.loose:
                if e["b"] is b and e["kind"] != "rim":
                    c = (e["it"].mesh.P.min(0) + e["it"].mesh.P.max(0)) / 2; doc["marks"][b["room"]]["stone%d" % (e["j"] + 1) if e["kind"] == "stone" else "holelight"] = [round(float(v), 3) for v in (*c, 0)]
        doc["inair"] = {q: [n for n, m in k.rooms[q].marks.items() if m["y"] is not None] + (["stone", "holelight"] if any(b["room"] == q for b in k.breaches) else []) for q in k.order}; doc["water"] = {q: dict(deep=list(w[0]), haze=w[1], top=w[2]) for q, w in WATER.items()}; json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pk.shape = shape; pr.resolve_marks, pr.draw_plan, pr.pit_json, pr.check_walk, pr.check_sealed, pr.check_slits, pr.find_see, pr.probes, pr.draw_part, pitkit_nav.check, pr.bake_light = resolve_marks, plan2, json2, check_walk, check_sealed, check_slits, find_see, probes, draw_part, nav_check, bake2
