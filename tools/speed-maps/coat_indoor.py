"""coat_indoor: the second coat of the three indoor maps (GRAVE SHIFT, NO VACANCY, HOT WAX). The rooms, routes and every solid face stay as
roomkit built them. Between tidying and the light bake this module takes the visible skin of walls, floors and ceilings off, cuts it along
straight lines and prints it again: a dado and an upper wall (strips that repeat along the wall), a door shape in the color of the room behind
the door, one big painting per room, floors that point to the hub, an eye (or something else) round every ceiling lamp.

The old faces remain as collision only. Nothing is laid on top of anything, so nothing can flicker. Works on the objects of roomkit.Kit; the
builders of the first coat are imported, never changed."""
import hashlib
import inspect
import json
import math
import os

import numpy as np

import coat_ink as ink
import roomkit as rk
from coatkit_b import rgb
from roomkit import mf, tg

RIGHT = {"N": (1.0, 0, 0), "E": (0, 0, -1.0), "S": (-1.0, 0, 0), "W": (0, 0, 1.0)}      # what is on your right hand when you face that wall
TILE = 2.5                                                                              # meters a wrapped floor or ceiling pattern covers


def lerp(c, q, to=(1.0, 0.97, 0.92)):
    """The same lamp, q of the way to white, as bright as before."""
    c = np.asarray(c, float); w = c * (1 - q) + np.array(to) * q; lum = np.array([0.30, 0.55, 0.15]); return w * (c @ lum) / max(w @ lum, 1e-6)


# ================================================================================================= cutting flat meshes; UV holds (along, up) in meters
def cut(m, axis, at, eps=1e-4):
    """Splits a mesh along the line UV[axis] = at. Returns (below, above); either may be None."""
    d = m.UV[:, axis].astype(float) - at; d[np.abs(d) < eps] = 0; T = d[m.I]; lo, hi = (T <= 0).all(1), (T >= 0).all(1) & ~(T <= 0).all(1); x = np.flatnonzero(~lo & ~hi)
    if not len(x):
        return (m.select(lo) if lo.any() else None), (m.select(hi) if hi.any() else None)
    P, N, UV, C = [np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C)]; new, at_ = {}, []; n0 = len(P); L, H = [], []

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            a, b = k; t = d[a] / (d[a] - d[b]); new[k] = n0 + len(at_); at_.append((a, b, t))
        return new[k]
    for f in x:
        v = m.I[f]; s = d[v]; q = [0, 1, 2]
        for r in range(3):                                                   # turn the triangle until one corner stands alone
            i, j, k = q[r], q[(r + 1) % 3], q[(r + 2) % 3]
            if s[i] != 0 and (s[j] == 0 or s[j] * s[i] < 0) and (s[k] == 0 or s[k] * s[i] < 0) and not (s[j] == 0 and s[k] == 0):
                a, b, c = int(v[i]), int(v[j]), int(v[k]); ab = b if d[b] == 0 else mid(a, b); ac = c if d[c] == 0 else mid(a, c); one = [(a, ab, ac)]
                two = [(ab, c, ac)] if d[b] == 0 else [(ab, b, ac)] if d[c] == 0 else [(ab, b, c), (ab, c, ac)]
                (L if s[i] < 0 else H).extend(one); (H if s[i] < 0 else L).extend(two); break
    if at_:
        A, B, t = np.array([q[0] for q in at_]), np.array([q[1] for q in at_]), np.array([q[2] for q in at_])[:, None]; mix = lambda q: np.concatenate([q, q[A] * (1 - t) + q[B] * t])      # noqa: E731
        P, N, UV, C = mix(P), mix(N), mix(UV), mix(C); UV[n0:, axis] = at

    def part(keep, extra):
        I = np.concatenate([m.I[keep], np.array(extra, int).reshape(-1, 3)]).astype(np.int64)
        if not len(I):
            return None
        u, inv = np.unique(I, return_inverse=True); r = mf.Mesh(P[u], inv.reshape(-1, 3), N[u], UV[u]); r.C[:] = C[u]; return r
    return part(lo, L), part(hi, H)


def box(parts, u0, u1, v0, v1):
    """Takes the rectangle out of a list of meshes: (inside, the rest)."""
    inside, rest = [], []
    for m in parts:
        T = m.UV[m.I]; lo, hi = T.min(1), T.max(1); hit = (lo[:, 0] < u1 - 1e-4) & (hi[:, 0] > u0 + 1e-4) & (lo[:, 1] < v1 - 1e-4) & (hi[:, 1] > v0 + 1e-4)     # only the triangles under the rectangle are cut
        if hit.any() and not hit.all():
            rest.append(m.select(~hit)); m = m.select(hit)
        a, b = m.UV.min(0), m.UV.max(0)
        if a[0] >= u1 - 1e-4 or b[0] <= u0 + 1e-4 or a[1] >= v1 - 1e-4 or b[1] <= v0 + 1e-4:
            rest.append(m); continue
        for axis, at, keep in ((0, u0, 1), (0, u1, 0), (1, v0, 1), (1, v1, 0)):
            q = cut(m, axis, at); o = q[1 - keep]; m = q[keep]
            if o is not None:
                rest.append(o)
            if m is None:
                break
        if m is not None:
            inside.append(m)
    return inside, rest


# ================================================================================================= the coat
class House(object):
    """rooms: key -> dict(up=(strip, tint), dado=(strip, tint), floor=(pattern, tint), ceil=(pattern, tint), sign=color of its doors,
    art=[(painting, side or "floor"/"ceil", center along the wall [, bottom, dict(flip, turn, level)])], run=..., lamp=how far to white)."""
    DADO = 1.25

    def __init__(self, k, script, rooms, sheet, strips, waves, wraps, default, evidence="look", hub=(0.0, 0.0), arts=()):
        self.k, self.rooms, self.sheet, self.strips, self.waves, self.wraps, self.default, self.hub = k, rooms, sheet, strips, waves, wraps, default, np.asarray(hub, float); self.parts, self.count, self.arts = {}, {}, arts
        k.script = os.path.abspath(script); k.evidence = os.path.join(k.evidence, evidence); k.previews = os.path.join(k.evidence, "previews"); self.bake, self.build = k.bake_light, k.s.build; k.bake_light = self.coat; k.s.build = self.finish; self.after = []; self.before = []; self.drop = set(); self.shrink = {}; self.keep_glow = None; self.lids = None; self.extra = []; self.bend = None; self.hung = []; self.over = {}; self.mouth = None; self.riser = "bite"; self.thin = False; self.tear = None; self.keep = set(); self.swap = {}; self.flights = []; stair = k.stair

        def flight(x, z, y0, y1, run, width, toward, *a, **kw):
            L = int(np.argmin(np.abs(np.array(k.levels) - y0))); self.flights.append(((x, z, y0, y1, run, width, toward), k.who(L, x, z))); return stair(x, z, y0, y1, run, width, toward, *a, **kw)
        k.stair = flight

    def room(self, key):
        return {**self.default, **self.rooms.get(key, {})}

    # ---- materials
    def materials(self):
        k = self.k; rev = hashlib.sha1("".join(inspect.getsource(f) for f in (ink, *self.arts)).encode()).hexdigest()[:10]; one = lambda a: dict(albedo=a, height=np.full(a.shape[:2], 0.5), rough=np.full(a.shape[:2], 0.85), metal=np.zeros(a.shape[:2]), ao=np.ones(a.shape[:2]), alpha=np.ones(a.shape[:2]))      # noqa: E731
        slug = k.slug.replace("-", "_")
        for pg in self.sheet.pages:
            g = "ci_%s_%s" % (slug, pg); tg.GENERATORS[g] = lambda size=0, seed=0, pg=pg, **_: one(self.sheet.paint(pg)); k.material(pg, g, 1.0, self.sheet.pages[pg][0], dict(rev=rev))
        g = "ci_%s_strips" % slug; tg.GENERATORS[g] = lambda size=0, seed=0, **_: one(self.strips.paint()); k.material("strips", g, 1.0, self.strips.W, dict(rev=rev))
        for n, f in self.wraps.items():
            g = "ci_%s_%s" % (slug, n); tg.GENERATORS[g] = lambda size=512, seed=0, f=f, **_: one(f(size)); k.material("ink_" + n, g, 1.0, 512, dict(rev=rev))

    # ---- the old skin
    def freeze(self):
        """From here on nothing that is done to a picture can move a solid face."""
        for it in self.k.s.items:
            if it.collide and it.collide != "box" and it.collider is None:
                it.collider = it.mesh.copy()

    def hide(self, it):
        from mapforge.scene import _impact_class
        s = self.k.s; c = _impact_class(s.mats[it.mat].name); it.visible = False; it.mat = s.material(self.hidden.setdefault(c, mf.Material("behind_the_paint" + ("" if c == "default" else "_" + c), tint="#808080")))

    def put(self, mat, mesh, uv, tint, home=None):
        """A finished piece: material, texture coordinates, color."""
        mat = "ink_" + mat if mat in self.wraps else mat
        mesh.UV = np.asarray(uv, np.float32); mesh.C[:, :3] = np.float32(rgb(tint)); self.parts.setdefault((mat, home), []).append(mesh); self.count[mat] = self.count.get(mat, 0) + mesh.nt

    def painting(self, name, meshes, u0, v0, home, flip=False, tint=None, w=None, h=None, turn=0):
        q = self.sheet.todo[name]; w, h = w or q[0], h or q[1]; pg = self.sheet.at[name][0]
        for m in meshes:
            u, v = (m.UV[:, 0] - u0) / w, (m.UV[:, 1] - v0) / h
            for _ in range(turn % 4):
                u, v = v, 1 - u
            self.put(pg, m, self.sheet.uv(name, np.clip(u, 0, 1), np.clip(v, 0, 1), flip), (1.0, 1.0, 1.0) if tint is None else tint, home)

    # ---- walls
    def wall(self, m, key, L, side, home):
        """m.UV = (along to the right hand, height above level L)."""
        k, r = self.k, self.room(key); parts = [m]; sg = 1.0 if side in "NW" else -1.0; ax = "z" if side in "NS" else "x"; y = k.levels[L]; along = "x" if ax == "z" else "z"; lo, hi = m.UV.min(0), m.UV.max(0); done = []
        for a in r.get("art", ()):
            n, where, c = a[:3]
            if where != side:
                continue
            opt = a[4] if len(a) > 4 else {}; w, h = opt.get("w", self.sheet.todo[n][0]), opt.get("h", self.sheet.todo[n][1]); y0 = (a[3] if len(a) > 3 and a[3] is not None else 0.0) + k.levels[opt.get("level", k.spaces[key].level)] - y; u0 = c * sg - w / 2
            if not (u0 < hi[0] - 0.01 and u0 + w > lo[0] + 0.01):
                continue
            got, parts = box(parts, u0, u0 + w, y0, y0 + h); self.painting(n, got, u0, y0, home, opt.get("flip", False), w=w, h=h); done.append((u0, u0 + w, y0, y0 + h)); self.hung.append((side, float(np.mean(m.P[:, 0 if ax == "x" else 2])), u0, u0 + w, y0 + y, y0 + y + h))
        doors = [o for o in k.openings if o["level"] == L and o["axis"] == ax and key in (o["a"], o["b"]) and o["kind"] in ("door", "arch") and self.near(o, m, side)]; mid = sorted(self.along(o, side, m) for o in doors)
        for o in doors:
            c = self.along(o, side, m); wide = o["kind"] == "arch" and o["w"] > 3; n = r.get("arch", "arch_a") if wide else r.get("door", "door_a"); q = self.sheet.todo[n]; f = o["w"] / (4.4 if wide else 2.1); g = (o["h"] + o["sill"]) / (3.6 if wide else 2.8); w, h = q[0] * f, min(q[1] * g, 4.5); u0 = c - w / 2; other = o["b"] if o["a"] == key else o["a"]
            if any(a < c < b and p < 1.0 for a, b, p, _ in done):
                continue
            i = mid.index(c); a = max([u0] + ([(mid[i - 1] + c) / 2] if i else [])); b = min([u0 + w] + ([(mid[i + 1] + c) / 2] if i + 1 < len(mid) else []))
            for d0, d1, p, _ in done:                                        # a painting next to the door keeps its place
                a, b = (max(a, d1) if d1 <= c else a), (min(b, d0) if d0 >= c else b)
            got, parts = box(parts, a, b, 0.0, h); self.painting(n, got, u0, 0.0, home, tint=self.sign(other, key), w=w, h=q[1] * g)
        up, low = r["up"], r["dado"]; flip = self.lean(key, side) if r.get("lean") else False; top = 4.5; todo = [(q, flip) for q in parts]
        if r.get("to"):                                                      # a procession: on both sides of that place the figures walk toward it
            g = r["to"][0] * RIGHT[side][0] + r["to"][1] * RIGHT[side][2]; todo = [(m2, f) for q in parts for m2, f in zip(cut(q, 0, g), (False, True)) if m2 is not None]
        if (L, key) in k.voids:                                              # the upper half of a room two floors high: one tall strip
            up = r.get("high", up); v0 = up[2] if len(up) > 2 else 0.0
            for q, flip in todo:
                self.put("strips", q, self.strips.uv(up[0], q.UV[:, 0], np.clip(v0 + (1 - v0) * q.UV[:, 1] / 4.5, 0, 1), flip), up[1], home)
            todo = []
        for q, flip in todo:
            a, b = cut(q, 1, self.DADO)
            if a is not None:
                self.put("strips", a, self.strips.uv(low[0], a.UV[:, 0], np.clip(a.UV[:, 1] / self.DADO, 0, 1), flip), low[1], home)
            if b is not None:
                b, c = cut(b, 1, top)
                if b is not None and up[0] in self.wraps:                    # a pattern that repeats both ways (bricks), sharp at arm's length
                    self.put(up[0], b, b.UV / TILE, up[1], home)
                elif b is not None:
                    self.put("strips", b, self.strips.uv(up[0], b.UV[:, 0], np.clip((b.UV[:, 1] - self.DADO) / (top - self.DADO), 0, 1), flip), up[1], home)
                if c is not None:                                            # the edge above a ceiling line (two-floor rooms)
                    self.put("plain", c, c.UV, r.get("above", "#141020"), home)

    def lean(self, key, side):
        """Slanted patterns in corridors lean toward the hub on both walls."""
        sp = self.k.spaces[key]; a, b = sp.box(sp.level); c = self.k.cell; mid = np.array([self.k.gx + (a[0] + b[0]) / 2 * c, self.k.gz + (a[1] + b[1]) / 2 * c]); d = self.hub - mid; r = RIGHT[side]; return d[0] * r[0] + d[1] * r[2] < 0

    def near(self, o, m, side):
        p = m.P.mean(0); q = m.UV; c = self.along(o, side, m)
        if self.bend is not None:
            d = np.array([o["x"], o["z"]]) - self.hub; return {"N": d[1], "S": -d[1], "E": d[0], "W": -d[0]}[side] > 9 and q[:, 0].min() - 0.1 < c + o["w"] / 2 and q[:, 0].max() + 0.1 > c - o["w"] / 2
        return abs((p[0] if side in "EW" else p[2]) - (o["x"] if side in "EW" else o["z"])) < 0.6 and q[:, 0].min() - 0.1 < c + o["w"] / 2 and q[:, 0].max() + 0.1 > c - o["w"] / 2

    def along(self, o, side, m):
        if self.bend is not None:                                            # a round wall: the way along the curve
            return float(self.bend(o["x"] - self.hub[0] if side in "NS" else o["z"] - self.hub[1])) * (1.0 if side in "NW" else -1.0)
        return (o["x"] if side in "NS" else o["z"]) * (1.0 if side in "NW" else -1.0)

    def sign(self, key, frm):
        """The color on a door is the color of the room behind it."""
        return self.room(key).get("sign") or self.room(key)["up"][1]

    # ---- floors and ceilings: UV = (x, z)
    def flat(self, m, key, L, what, home):
        k, r = self.k, self.room(key); parts = [m]; mat, tint = r[what][:2]; opt = r[what][2] if len(r[what]) > 2 else {}; t = opt.get("tile", TILE)
        for a in r.get("art", ()):
            if a[1] != what or (len(a) > 4 and a[4].get("level", L) != L):
                continue
            n, _, (cx, cz) = a[:3]; o = a[4] if len(a) > 4 else {}; w, h = o.get("w", self.sheet.todo[n][0]), o.get("h", self.sheet.todo[n][1]); got, parts = box(parts, cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2); self.painting(n, got, cx - w / 2, cz - h / 2, home, o.get("flip", what == "ceil"), w=w, h=h, turn=o.get("turn", 0))
        for (axis, c, a, b, w, strip, col, to) in (r.get("run", ()) if what == "floor" else ()):        # a runner: along x or z, center line c, from a to b, width w, pointing to +1 or -1
            i = "xz".index(axis); lo, hi = [0, 0], [0, 0]; lo[i], hi[i], lo[1 - i], hi[1 - i] = min(a, b), max(a, b), c - w / 2, c + w / 2; got, parts = box(parts, lo[0], hi[0], lo[1], hi[1])
            for q in got:
                v = (q.UV[:, 1 - i] - (c - w / 2)) / w; self.put("strips", q, self.strips.uv(strip, q.UV[:, i] * to, v), col, home)
        if what == "ceil":
            self.over.setdefault((L, key), []).append((m, home))
        for q in parts:
            self.put(mat, q, q.UV / t, tint, home)

    def eyes(self):
        """A drawn shape round every ceiling lamp: one flat piece two centimeters under the ceiling, only where there is ceiling above all of it."""
        k = self.k; n, tint, shape = self.lids; w, h = self.sheet.todo[n][:2]; shape = np.array(shape, float); num = 0
        for (L, key), ms in self.over.items():
            r = self.room(key); a, b = k.spaces[key].box(L); long = (b[0] - a[0]) >= (b[1] - a[1]); seen = []; T = np.concatenate([m.P[m.I][:, :, [0, 2]] for m, _ in ms]).astype(float); y = float(ms[0][0].P[:, 1].mean()); art = [(q[2], q[4] if len(q) > 4 else {}, self.sheet.todo[q[0]]) for q in r.get("art", ()) if q[1] == "ceil"]
            e0, e1 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; det = e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)

            def under(p):
                d = p - T[:, 0]; u, v = (d[:, 0] * e1[:, 1] - d[:, 1] * e1[:, 0]) / det, (e0[:, 0] * d[:, 1] - e0[:, 1] * d[:, 0]) / det; return bool(((u > -1e-3) & (v > -1e-3) & (u + v < 1.001)).any())
            for p, *_ in k.lamps:
                if not (abs(p[1] - y) < 2.4 and p[1] < y and k.who(L, p[0], p[2]) == key and all(math.hypot(p[0] - x, p[2] - z) > 2.2 for x, z in seen)) or any(abs(p[0] - c[0]) < o.get("w", q[0]) / 2 + 0.6 and abs(p[2] - c[1]) < o.get("h", q[1]) / 2 + 0.6 for c, o, q in art):
                    continue
                for f in (1.0, 0.72, 0.5):
                    q = (shape - [w / 2, h / 2]) * f; q = q if long else q[:, ::-1] * [1, -1]; at = np.array([p[0], p[2]]) + q
                    if all(under(c) for c in at):
                        break
                else:
                    continue
                N = len(at); P = np.stack([at[:, 0], np.full(N, y - 0.02), at[:, 1]], 1); I = np.array([(0, i, i + 1) for i in range(1, N - 1)]); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] < 0 else I[:, ::-1]; m = mf.Mesh(P, I, np.tile([0, -1.0, 0], (N, 1)), shape); seen.append((p[0], p[2])); num += 1; self.painting(n, [m], 0.0, 0.0, ms[0][1], tint=r.get("lid", tint))
        print("  eyes round the lamps: %d" % num)

    def teeth(self, m, strip, tint, high=0.5):
        """The cut edge of a hole in a floor is a mouth: a strip that runs once round the hole."""
        q = np.round(m.P * 200).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); par = np.arange(inv.max() + 1)

        def root(i):
            while par[i] != i:
                par[i] = par[par[i]]; i = par[i]
            return i
        for a, b, c in inv[m.I]:
            par[root(a)] = root(b); par[root(b)] = root(c)
        lab = np.array([root(i) for i in inv]); top = m.P[:, 1].max()
        for g in np.unique(lab):
            s = m.select(lab[m.I[:, 0]] == g); P = s.P.astype(float); c = P[:, [0, 2]].mean(0); ang = np.arctan2(P[:, 2] - c[1], P[:, 0] - c[0]); o = np.argsort(ang); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[o][:, [0, 2]], axis=0).T))]; go = np.zeros(len(P)); go[o] = d; full = d[-1] + math.hypot(*(P[o[0]] - P[o[-1]])[[0, 2]]); T = s.I; f = mf.Mesh(P[T].reshape(-1, 3), np.arange(3 * len(T)).reshape(-1, 3), s.N[T].reshape(-1, 3), s.UV[T].reshape(-1, 2)); u = go[T]; u = np.where(u.max(1, keepdims=True) - u > full / 2, u + full, u); k = max(1, round(full * 1.25 / high / self.strips.per)) * self.strips.per / full; self.put("strips", f, self.strips.uv(strip, u.reshape(-1) * k, np.clip(0.30 + 0.70 * (f.P[:, 1] - top + high) / high, 0.30, 1.0)), tint)

    def steps(self):
        """Stairs read as stripes: every riser is a row of teeth, the treads take the color of the room."""
        k, s = self.k, self.k.s; n = 0; plain = k.mat["plain"].name
        for (x, z, y0, y1, run, width, toward), key in self.flights:
            d = np.array({"+z": (0, 0, 1.0), "-z": (0, 0, -1.0), "+x": (1.0, 0, 0), "-x": (-1.0, 0, 0)}[toward]); r = np.cross([0, 1.0, 0], d); foot = np.array([x, y0, z]); look = self.room(key).get("stairs") or (self.riser, self.room(key)["dado"][1], self.room(key)["up"][1])
            for it in s.items:
                if not it.visible or s.mats[it.mat].name != plain or it.collide:
                    continue
                m = it.mesh; c = m.P[m.I].astype(float).mean(1) - foot; fn = m.face_normals(); a, b = c @ d, c @ r; on = (a > -0.05) & (a < run + 0.05) & (np.abs(b) < width / 2 + 0.01) & (np.abs(c[:, 1] - a * (y1 - y0) / run) < 0.36); up = on & (fn[:, 1] > 0.98); front = on & (fn @ d < -0.98) & (np.abs(m.P[m.I].astype(float) @ r - foot @ r).max(1) > width / 2 - 0.02)
                if front.sum() < 8:
                    continue
                rise = (y1 - y0) / (front.sum() / 2); q = m.select(front); q = mf.Mesh(q.P[q.I].reshape(-1, 3), np.arange(3 * q.nt).reshape(-1, 3), q.N[q.I].reshape(-1, 3), np.zeros((3 * q.nt, 2))); h = (q.P[:, 1] - y0) / rise; step = np.repeat(np.floor(h.reshape(-1, 3).mean(1)), 3); f = np.clip(h - step, 0, 1); q.C[:, :3] = 1; p2 = mf.concat([mf.Mesh(q.P, q.I, q.N, self.strips.uv(look[0], (q.P @ -r) * 3.2 + step * 1.7, 0.30 + 0.70 * f))]); p2.C[:, :3] = np.float32(rgb(look[1])); w = s.add(p2, k.mat["strips"], collide=None, shadows=False); w.float_ok = 1; k.shell.add(id(w)); t2 = m.select(up); t2.C[:, :3] = np.float32(rgb(look[2])); rest = m.select(~(up | front)); it.mesh = mf.concat([rest, t2]) if rest.nt else t2; n += 1
        print("  stairs with teeth: %d of %d" % (n, len(self.flights)))

    # ---- everything
    def coat(self):
        k, s = self.k, self.k.s; self.freeze(); self.hidden = {}; n0 = sum(it.mesh.nt for it in s.items if it.visible); self.materials()
        for f in self.before:
            f(self)
        for it in list(s.items):
            if not it.visible or id(it) not in k.shell:
                continue
            m = it.mesh.copy(); fn = m.face_normals(); n = fn[np.argmax([np.sum(np.abs(fn @ d) > 0.99) for d in fn[:24]])]; h = k.home.get(id(it)); name = s.mats[it.mat].name
            if any(f(self, it, m, name) for f in self.extra):                 # round walls and other specials
                self.hide(it); continue
            if h is None:                                                    # door linings, torn edges
                look = self.default["rim" if name in ("concrete", "brick") else "lining"]; top = m.P[:, 1].max()
                if name in ("concrete", "brick") and self.mouth and np.abs(fn[:, 1]).max() < 0.2 and min(abs(top - y) for y in k.levels) < 0.02 and np.ptp(m.P[:, 1]) < 0.56:
                    self.teeth(m, *self.mouth)
                elif name in ("concrete", "brick") and self.tear:            # the torn edge of a wall shows what the wall is made of
                    if self.tear[0] in self.wraps:
                        up_ = np.abs(m.N[:, 1]) > 0.6; self.put(self.tear[0], m, np.where(up_[:, None], m.P[:, [0, 2]], np.stack([m.P[:, 0] + m.P[:, 2], m.P[:, 1]], 1)) / TILE, self.tear[1], None); self.hide(it); continue
                    y = m.P[:, 1] - max(q for q in [-99.0] + list(k.levels) if q < m.P[:, 1].mean()); self.put("strips", m, self.strips.uv(self.tear[0], m.P[:, 0] + m.P[:, 2], np.clip(y / 4.5, 0, 1)), self.tear[1], None)
                else:
                    self.put("plain", m, m.UV, look, None)
                self.hide(it); continue
            L, key = h
            if abs(n[1]) > 0.9:
                m.UV = np.float32(m.P[:, [0, 2]]); self.flat(m, key, L, "floor" if n[1] > 0 else "ceil", h)
            else:
                side = ("W" if n[0] > 0 else "E") if abs(n[0]) > abs(n[2]) else ("S" if n[2] > 0 else "N"); m.UV = np.float32(np.stack([m.P @ np.array(RIGHT[side]), m.P[:, 1] - k.levels[L]], 1)); self.wall(m, key, L, side, h)
            self.hide(it)
        if self.lids:
            self.eyes()
        full = less = 0
        for (mat, home), ms in self.parts.items():                           # one piece per room and material
            m = self.weld(mf.concat(ms)); full += m.nt; m = self.slim(m) if self.thin else m; less += m.nt; it = s.add(m, k.mat[mat], collide=None, shadows=False); it.float_ok = 1; k.shell.add(id(it))
            if home is not None:
                k.home[id(it)] = home
        if self.thin:
            print("  needless corners gone: %d -> %d triangles" % (full, less))
        self.props(); self.lamps(); n1 = sum(it.mesh.nt for it in s.items if it.visible); print("  coat: %d -> %d triangles; %s" % (n0, n1, ", ".join("%s %d" % q for q in sorted(self.count.items(), key=lambda q: -q[1])))); self.bake(); self.clean()

    @staticmethod
    def weld(m):
        q = np.concatenate([np.round(m.P * 1000), np.round(m.N * 50), np.round(m.UV * 4000), np.round(m.C * 128)], 1).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[i], inv.reshape(-1)[m.I], m.N[i], m.UV[i]); r.C[:] = m.C[i]; T = r.I; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return r if ok.all() else r.select(ok)

    @staticmethod
    def slim(m, longest=2.6, rim=True):
        """Corners that cutting left behind in the middle of a flat piece go again (a corner slides onto a neighbor when nothing visible changes);
        no edge gets longer than `longest`, so the lamps still find corners to shine on."""
        P = m.P.astype(float); n = m.N.astype(float); T = [list(map(int, t)) for t in m.I]; at = [set() for _ in range(len(P))]
        for i, t in enumerate(T):
            for v in t:
                at[v].add(i)
        ax = np.abs(n).argmax(1); flat = [P[i][[(ax[i] + 1) % 3, (ax[i] + 2) % 3]].tolist() for i in range(len(P))]; UV = m.UV.astype(float).tolist(); gone = [False] * len(T); limit = longest ** 2
        area = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])                        # noqa: E731
        for _ in range(4):
            moved = 0
            for v in range(len(P)):
                ring = at[v]
                if not ring:
                    continue
                edge = {}
                for i in ring:
                    for w in T[i]:
                        if w != v:
                            edge[w] = edge.get(w, 0) + 1
                if any(c > 2 for c in edge.values()):
                    continue
                rimv = [w for w, c in edge.items() if c == 1]
                if len(rimv) not in (0, 2) or (rimv and not rim):
                    continue
                pv = flat[v]
                if rimv:                                                     # on the rim only a corner in the middle of a straight line may go
                    a, b = flat[rimv[0]], flat[rimv[1]]; long = math.hypot(b[0] - a[0], b[1] - a[1])
                    if long < 1e-6 or abs(area(a, b, pv)) / long > 1e-3 or (pv[0] - a[0]) * (pv[0] - b[0]) + (pv[1] - a[1]) * (pv[1] - b[1]) > 0:
                        continue
                best = None
                for w in (rimv or edge):
                    pw = flat[w]; bad = False; worst = 0.0
                    for i in ring:
                        t = T[i]
                        if w in t:
                            continue
                        q = [flat[x] for x in t]; r = [pw if x == v else flat[x] for x in t]; s0, s1 = area(*q), area(*r)
                        if s0 * s1 <= 0 or abs(s1) < 2e-4:
                            bad = True; break
                        for x in range(3):
                            d = (r[x][0] - r[x - 1][0]) ** 2 + (r[x][1] - r[x - 1][1]) ** 2; worst = max(worst, d)
                        d = [(r[x][0] - r[x - 1][0]) ** 2 + (r[x][1] - r[x - 1][1]) ** 2 for x in range(3)]
                        if abs(s1) / max(d) < 0.02 <= abs(s0) / max((q[x][0] - q[x - 1][0]) ** 2 + (q[x][1] - q[x - 1][1]) ** 2 for x in range(3)):
                            bad = True; break
                        k = t.index(v); a, b = t[(k + 1) % 3], t[(k + 2) % 3]; A, B, C = q[k], flat[a], flat[b]; den = area(A, B, C); l1, l2 = area(A, pw, C) / den, area(A, B, pw) / den      # the picture at w must be what this triangle says it is
                        if any(abs(UV[v][c] + l1 * (UV[a][c] - UV[v][c]) + l2 * (UV[b][c] - UV[v][c]) - UV[w][c]) > 6e-4 for c in (0, 1)):
                            bad = True; break
                    if not bad and (worst <= limit) and (best is None or worst < best[0]):
                        best = (worst, w)
                if best is None:
                    continue
                w = best[1]; moved += 1
                for i in list(ring):
                    if w in T[i]:
                        gone[i] = True
                        for x in T[i]:
                            at[x].discard(i)
                    else:
                        T[i][T[i].index(v)] = w; at[w].add(i)
                at[v] = set()
            if not moved:
                break
        I = np.array([t for t, g in zip(T, gone) if not g], np.int64).reshape(-1, 3); u, inv = np.unique(I, return_inverse=True); r = mf.Mesh(m.P[u], inv.reshape(-1, 3), m.N[u], m.UV[u]); r.C[:] = m.C[u]; return r

    def lamps(self):
        k = self.k; out = []
        for p, c, w, r, aim, half in k.lamps:
            L = int(np.clip(np.searchsorted(np.array(k.levels), p[1] + 0.05, "right") - 1, 0, len(k.levels) - 1)); key = k.who(L, p[0], p[2]); o = self.room(key) if key else self.default; out.append((p, lerp(c, o.get("lamp", 0.55)), w * o.get("power", 1.0), r, aim, half))
        k.lamps[:] = out

    def props(self):
        """Furniture that wore a wall material goes to plain color; chips, cracks and bare lath come off the walls."""
        k, s = self.k, self.k.s; keep = {"plain", "cloth", "glow", "beam", "trim", "props", "screen", "decal", "glass"} | self.keep | set(self.sheet.pages) | {"ink_" + q for q in self.wraps} | {"strips"}; names = {m.name: q for q, m in k.mat.items()}
        for it in s.items:
            q = names.get(s.mats[it.mat].name)
            if it.visible and q == "decal" and self.drop:
                c = it.mesh.UV[it.mesh.I].mean(1); bad = np.zeros(len(c), bool)
                for n in self.drop:
                    u0, v0, u1, v1 = np.ravel(k.decals[n])[:4]; u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1); bad |= (c[:, 0] > u0) & (c[:, 0] < u1) & (c[:, 1] > v0) & (c[:, 1] < v1)
                if bad.any():
                    it.mesh = it.mesh.select(~bad)
            if q is not None and q not in keep and not it.visible and it.collide:
                self.hide(it)
            elif q in self.swap and it.visible:                              # water and other sheets the props laid down get a pattern of their own
                w, t = self.swap[q]; m = it.mesh.copy(); it.mesh = it.mesh.select(np.zeros(it.mesh.nt, bool)) if not it.collide else it.mesh; self.hide(it) if it.collide else None
                m.UV = np.asarray(m.P[:, [0, 2]] / 2.5, np.float32); m.C[:, :3] = np.float32(rgb(t)); n = s.add(m, k.mat["ink_" + w], collide=None, shadows=False); n.float_ok = 1
            elif q is not None and q not in keep and it.visible:
                a = np.array(s.mats[it.mat].mean_albedo()); it.mesh.C[:, :3] *= np.float32(a)
                if it.collide:
                    m = it.mesh.copy(); self.hide(it); n = s.add(m, k.mat["plain"], collide=None, shadows=False); n.float_ok = 1
                else:
                    it.mat = s.material(k.mat["plain"])
        self.steps()
        for f in self.after:
            f(self)

    def bare(self, deep=0.09, mats=("props", "trim", "decal", "plain", "cloth")):
        """Old posters, frames and moldings that hang in front of a new painting come down (only flat things without collision)."""
        k, s = self.k, self.k.s; names = {k.mat[q].name for q in mats if q in k.mat}; n = 0
        for it in s.items:
            if not it.visible or it.collide or id(it) in k.shell or s.mats[it.mat].name not in names:
                continue
            P = it.mesh.P[it.mesh.I].astype(float); bad = np.zeros(len(P), bool)
            for side, pos, u0, u1, y0, y1 in self.hung:
                i = 0 if side in "EW" else 2; d = (P[:, :, i] - pos) * (1.0 if side in "WS" else -1.0); u = P @ np.array(RIGHT[side]); bad |= ((d > -0.03) & (d < deep) & (u > u0 - 0.02) & (u < u1 + 0.02) & (P[:, :, 1] > y0 + 0.02) & (P[:, :, 1] < y1 + 0.02)).all(1)
            if bad.any():
                n += int(bad.sum()); it.mesh = it.mesh.select(~bad)
        print("  taken down in front of the paintings: %d triangles" % n)

    def frames(self, tint=0.13, mats=("trim",), wide=0.30, kinds=("door", "arch", "window", "grille")):
        """Door frames are black shapes, so that a doorway reads at speed."""
        k, s = self.k, self.k.s; names = {k.mat[q].name for q in mats if q in k.mat}; n = 0
        for it in s.items:
            if not it.visible or s.mats[it.mat].name not in names:
                continue
            c = it.mesh.P[it.mesh.I].astype(float).mean(1); on = np.zeros(len(c), bool)
            for o in k.openings:
                if o["kind"] in kinds:
                    i, j = (0, 2) if o["axis"] == "x" else (2, 0); u = np.abs(c[:, j] - o["xz"[j // 2]]); v = c[:, 1] - k.levels[o["level"]]; near = np.abs(c[:, i] - o["xz"[i // 2]]) < o["t"] / 2 + 0.16; on |= near & (u < o["w"] / 2 + wide) & (v < o["sill"] + o["h"] + wide) & (v > o["sill"] - 0.2) & ((u > o["w"] / 2 - 0.12) | (v > o["sill"] + o["h"] - (0.12 if o["kind"] != "arch" else 2.4)))
            if on.any():
                m = it.mesh; n += int(on.sum()); a, b = m.select(on), m.select(~on); a.C[:, :3] = np.float32(tint); it.mesh = mf.concat([a, b]) if b.nt else a
        print("  black frames: %d triangles" % n)

    def clean(self):
        """Materials nobody wears any more leave the list (24 is the limit, and every row brings its textures)."""
        s = self.k.s; s.items[:] = [it for it in s.items if it.mesh.nt and (it.visible or it.collide)]; used = sorted({it.mat for it in s.items}); gone = [m.name for i, m in enumerate(s.mats) if i not in used]; new = {o: i for i, o in enumerate(used)}
        for it in s.items:
            it.mat = new[it.mat]
        s.mats[:] = [s.mats[i] for i in used]; s._matidx = {id(m): i for i, m in enumerate(s.mats)}; print("  materials: %d left, %d gone (%s)" % (len(used), len(gone), ", ".join(gone)))

    def finish(self, *a, **kw):
        out = self.build(*a, **kw); rows = json.load(open(os.path.join(out, "map.json")))["materials"]
        for r in rows:
            if r["name"] in self.shrink and r["color"]:
                size, amount = self.shrink[r["name"]]; ink.inkify(os.path.join(out, r["color"]), size, **amount)
        return out
