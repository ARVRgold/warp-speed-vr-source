"""coat_quarry3_set: puts the third coat on QUARRY LIGHT. Every old visible part is hidden (its collider stays exactly as it was) and drawn again in
flat color: walls with murals, crate creatures on chains, printed trees and rocks, a barber-pole tower, a bridge of piano keys."""
import math

import numpy as np

import coat_print as cp
import coat_quarry3 as q3
import coat_quarry3_crates as cr
import coat_quarry3_walls as w3
import coatkit as ck
from coatkit import frame, mf, rgb, unit

INK, PINK, CREAM, TEAL, GOLD, MINT, CORAL, VIOLET, PLUM, BLUE, WHITE, SKY = "#15102a", "#ff2f7c", "#fff0d2", "#18b5a8", "#ffc21f", "#8ff0cc", "#ff7048", "#8d4fe6", "#4a1c6a", "#3f62ee", "#fffaf0", "#4fd0ec"


def light(s):
    """Dusk, but the paper is lit: near-white from everywhere, so a color prints as it was mixed. The sun only says where the shade falls."""
    s.env.ambient(sky="#dcd4fb", equator="#cfc0e4", ground="#b58aae", intensity=1.0); s.env.sun(azimuth=250, elevation=36, color="#ffd9c4", intensity=0.36, shadows=True, shadowStrength=0.62)


def take(item):
    """Hides an item, keeps what it stops, returns its picture."""
    if item.collide and item.collider is None:
        item.collider = item.mesh.copy()
    m = item.mesh.copy(); item.visible = False; m.C[:] = 1.0; return m


class Third(object):
    def __init__(self, g):
        self.g = g; self.s = g["s"]; self.coat = g["coat"]; self.M = q3.pages(); self.quiet = []; self.toon = []; self.H = g["H"]

    def flat(self, m, col):
        """Old geometry in one color."""
        m.C[:, :3] = np.float32(rgb(col)); m.UV[:] = 0; self.coat.parts.setdefault("paint", []).append(m); return m

    def cut(self, c):
        import inspect
        m = c.mesh(); self.quiet.append(m); f = inspect.stack()[1].function; self.n = getattr(self, "n", {}); self.n[f] = self.n.get(f, 0) + m.nt

    def count(self):
        print("    cut paper by maker:", getattr(self, "n", {}))
        print("    biggest flat parts:", [(m.nt, np.round(m.center()).astype(int).tolist()) for m in sorted(self.coat.parts_seen, key=lambda q: -q.nt)[:14]], sum(m.nt for m in self.coat.parts_seen))

    # ---- walls
    def walls(self, items, ruins):
        outer = [w3.m_singer, w3.m_skull, w3.m_octopus, w3.m_fish, w3.m_hand, w3.m_tooth, w3.m_eye, w3.m_spider, w3.m_octopus, w3.m_skull]; back = [w3.m_fish, w3.m_eye, w3.m_singer, w3.m_tooth, w3.m_octopus, w3.m_hand, w3.m_spider, w3.m_skull, w3.m_eye, w3.m_fish]; H = self.H
        for i, (k, ((x0, z0), (x1, z1))) in enumerate(zip(items, ruins)):
            r = np.random.default_rng(20 + i); p0, p1 = np.array([x0, H(x0, z0) - .3, z0]), np.array([x1, H(x1, z1) - .3, z1]); L = float(np.linalg.norm((p1 - p0)[[0, 2]])); n = max(4, int(L / .8)); h = 3.6 + (i % 3) * .8; top = [(L * j / n, max(.6, h * (.45 + .55 * math.sin(math.pi * (.15 + .7 * j / n))) + r.uniform(-.6, .3))) for j in range(n + 1)]; cx = r.uniform(.25, .75) * L; w = r.uniform(.9, 1.6); ya = r.uniform(.9, 1.3); hh = r.uniform(1.0, 1.5)
            d = unit((p1 - p0) * [1, 0, 1]); hole = p0 + d * cx + [0, ya + hh / 2, 0]; nn = unit([-(z1 - z0), 0, x1 - x0]); mid = (p0 + p1) / 2; nn = nn if nn @ mid > 0 else -nn; m = take(self.s.items[k]); fn = m.face_normals(); used = np.zeros(m.nt, bool); cells = []
            for f, fnc in ((nn, outer[i]), (-nn, back[i])):
                cell = w3.CELLS.index(fnc); sel = fn @ f > .9; used |= sel; a = m.select(sel); right = unit(np.cross(f, [0, 1.0, 0])); u, y = a.P @ right, a.P[:, 1]; uh = hole @ right; sc = min((w3.X0 - .08) / (uh - u.min()), (w3.W - w3.X0 - .08) / (u.max() - uh), 1.12); a.UV = w3.cell_uv(cell, w3.X0 + (u - uh) * sc, w3.Y0 + (y - hole[1]) * sc).astype(np.float32); a.C[:, :3] = 1.0; self.coat.parts.setdefault("mural", []).append(a); cells.append(cell)
                face = float((a.P @ f).max()); o = hole - f * (hole @ f) + f * face; c = cp.Cut(o, f); R = math.hypot(w, hh) / 2; c.lathe(0, 0, [(R + .24, 0), (R + .22, .07), (R + .05, .07), (R + .01, .0)], [INK, w3.FRAME[cell], INK], 26)
                hx, hy = w / 2, hh / 2; b = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; c.flat(cp.oval(0, 0, R + .02, n=26), INK, .008, holes=[b]); sg = 1 if d @ right > 0 else -1; line = [(sg * (x - cx), p0[1] + yy + (p1 - p0)[1] * 0 - hole[1]) for x, yy in top]; line = [(line[0][0], -2.2)] + line + [(line[-1][0], -2.2)]; c.stroke([(x * (1 - .05 / max(abs(x), .5)), y_ - .055) for x, y_ in line], .11, INK, .010); self.cut(c)
            rest = m.select(~used); cen = rest.P[rest.I].mean(1); al, yy = (cen - p0) @ d, cen[:, 1] - p0[1]; inside = (np.abs(al - cx) < w / 2 + .03) & (yy > ya - .03) & (yy < ya + hh + .03); N = rest.face_normals(); col = np.where(inside[:, None], rgb(w3.INSIDE[cells[0]]), np.where(N[:, 1:2] > .3, rgb(CREAM), rgb(w3.FRAME[cells[0]]))); self.quiet.append(cp.paint_by(rest, lambda _n, _c, col=col: col))
            for it in self.s.items[k + 1:(items[i + 1] if i + 1 < len(items) else k + 2)]:                # the rubble: a photo of stone in 1,800 pieces. Now five bricks.
                if not it.collide and it.mesh.nt > 100 and np.linalg.norm(it.mesh.center()[[0, 2]] - mid[[0, 2]]) < 4:
                    it.visible = False
            for j in range(5):
                t = r.uniform(.05, .95) * L; e = r.choice([-1, 1]) * r.uniform(.45, 1.1); q = p0 + d * t + nn * e; z = r.uniform(.28, .50); q[1] = H(q[0], q[2]); b = mf.box(z * 1.7, z, z, 0).rotate(y=float(r.uniform(0, 180)), z=float(r.uniform(-12, 12))).move(*q); self.coat.parts.setdefault("paint", []).append(cp.paint_by(b, lambda N_, _c, c_=(CREAM, GOLD, PINK, TEAL, VIOLET)[(i + j) % 5]: np.where(N_[:, 1:2] > .5, rgb(c_), rgb(c_) * .72)))

    # ---- crates
    def crates(self, rows, spots):
        """rows: (item, yaw, number); stacked ones have number >= 4 of their own."""
        S, E = cr.SIDES, cr.ENDS; plan = [("gold", 0, 1, 3, 0), ("mint", 7, 5, 1, 4), ("pink", 2, 6, 5, 6), ("violet", 3, 4, 0, 2), ("sky", 5, 3, 6, 1), ("coral", 1, 2, 4, 5), ("mint", 6, 0, 2, 3), ("gold", 4, 7, 1, 0), ("cream", 0, 3, 6, 1), ("violet", 1, 5, 6, 2), ("coral", 7, 0, 3, 6), ("sky", 2, 1, 0, 5), ("pink", 3, 6, 4, 1), ("gold", 5, 2, 1, 4)]
        for n, (it, yaw, _k) in enumerate(rows):
            m = take(it); lo, hi = m.P[:, 1].min(), m.P[:, 1].max(); c = (m.P.min(0) + m.P.max(0)) / 2; c = np.array([c[0], (lo + hi) / 2, c[2]]); a = math.radians(yaw); side = np.array([math.sin(a), 0, math.cos(a)]); end = np.array([math.cos(a), 0, -math.sin(a)]); skin, s0, s1, e0, e1 = plan[n % len(plan)]; k = cr.SKINS[skin]
            self.coat.parts.setdefault("paint", []).append(self.tint(mf.box(6.05, 2.6, 2.43, 0).rotate(y=yaw).move(c[0], lo, c[2]), INK)); alt = list(cr.SKINS); k2 = cr.SKINS[alt[(alt.index(skin) + 3) % 7]]
            for f, dist, fnc, kk in ((side, 1.222, S[s0], k), (-side, 1.222, S[s1], k), (end, 3.032, E[e0], k2), (-end, 3.032, E[e1], k2)):
                u = cp.Cut(c + f * dist, f); u.q = 1.18 if f @ unit(c * [1, 0, 1]) > .3 else .62; fnc(u, *kk); self.cut(u)                    # the starts lie outside: those sides are rounder
            under = n + 1 < len(rows) and rows[n + 1][2] == rows[n][2] + 4 and np.linalg.norm(rows[n + 1][0].mesh.center()[[0, 2]] - c[[0, 2]]) < 1.0
            u = cp.Cut(c + [0, 1.302, 0], [0, 1, 0], side); cr.paper(u, 6.06, 2.44, k[0]); under or u.star(0, 0, .95, k[2], line=.06); [u.disc(x, 0, .42, k[3], .05) for x in (-2.0, 2.0)]; self.cut(u)
            if rows[n - 1][0] is not it and n and rows[n][2] >= 4 and rows[n - 1][2] == rows[n][2] - 4:      # the one on top hangs
                u = cp.Cut(c - [0, 1.302, 0], [0, -1, 0], side); cr.belly(u, k[0], CREAM); self.cut(u); self.hoist(c + [0, 1.3, 0], side, end, k)

    def tint(self, m, col):
        m.C[:, :3] = np.float32(rgb(col)); m.UV[:] = 0; return m

    def hoist(self, p, side, end, k):
        """Four chains, a gold block with one eye, a hook, and a cable up to whatever holds it."""
        coat = self.coat; top = p + [0, 5.0, 0]; C = q3.BALL; r = float(np.hypot(p[0] - C[0], p[2] - C[2]))
        for a in (-1, 1):
            for b in (-1, 1):
                q0 = p + end * a * 2.85 + side * b * 1.05; coat.rod(q0 - [0, .02, 0], q0 + [0, .22, 0], .13, GOLD, 5); L = float(np.linalg.norm(top - q0)); n = 13
                for j in range(n):                                                            # links: flat lozenges, turned every second one
                    u0, u1 = q0 + (top - q0) * (j + .08) / n + [0, .1, 0], q0 + (top - q0) * (j + .98) / n + [0, .1, 0]; coat.rod(u0, u1, .075 if j % 2 else .05, CREAM if j % 2 else INK, 4)
        f = unit((C - p) * [1, 0, 1]); M = frame(top, f); self.coat.parts.setdefault("paint", []).append(self.tint(mf.box(1.3, 1.5, .5, 0).move(0, -.1, 0).transform(M), INK))
        for e in (1, -1):
            c = cp.Cut(top + [0, .65, 0] + f * e * .26, f * e); c.flat([(-.6, -.70), (.6, -.70), (.6, .70), (-.6, .70)], GOLD, .004); c.z = .02; c.speaker(0, .1, .42, PINK, CREAM, INK, WHITE, 14, .06); c.shape([(-.4, -.48), (.4, -.48), (.34, -.64), (-.34, -.64)], INK, 0); self.cut(c)
        up = top + [0, 1.4, 0]
        if r < 34:
            q = self.g["on_ring"](math.degrees(math.atan2(p[0] - C[0], p[2] - C[2])), 25.4, 37.2); coat.rod(up, q, .07, INK, 4)
        else:                                                                                 # a thin wire from the stage ring to the rim carries it
            az = math.atan2(p[0] - C[0], p[2] - C[2]); a = self.g["on_ring"](math.degrees(az), 26, 37.5); e = np.array([C[0] + 108 * math.sin(az), 0, C[2] + 108 * math.cos(az)]); e[1] = self.H(e[0], e[2]) + 6; t = (r - 26) / (108 - 26); w = a + (e - a) * t - [0, 3.0, 0]; coat.rod(a, w, .05, INK, 3); coat.rod(w, e, .05, INK, 3); coat.rod(e - [0, 7, 0], e, .2, CORAL, 5); coat.rod(up, w, .07, INK, 4); coat.bead(w, .5, GOLD)

    # ---- trees and rocks
    def trees(self, pines, rounds, items):
        for it in items:
            take(it)
        H = self.H; r = np.random.default_rng(5); C = q3.BALL
        for n, p in enumerate(pines):
            q = np.asarray(p["pos"], float); hgt = (12, 9)[n % 2] * p.get("scale", 1.0); trunk = mf.cylinder(.05 * hgt, .24 * hgt, 5).move(*(q - [0, .4, 0])); self.toon.append(cp.toon(self.tint(trunk, PLUM), 0)); near = math.hypot(q[0], q[2]) < 100
            for k, (y0, y1, rad) in enumerate(((.14, .52, .25), (.36, .76, .195), (.58, 1.02, .135))):
                a = np.arange(7) / 7 * 2 * math.pi + k * .4 + n; b = np.stack([rad * hgt * np.sin(a), 0 * a + y0 * hgt, rad * hgt * np.cos(a)], 1) * (1 + .10 * ((np.arange(7) % 2) * 2 - 1))[:, None] ** [1, 0, 1]; tip = np.array([0, y1 * hgt, 0]); mid = np.array([0, (y0 + .05) * hgt, 0]); V = np.concatenate([b, [tip], [mid]]) + q; I = [w for i in range(7) for w in ((i, 7, (i + 1) % 7), ((i + 1) % 7, 8, i))[:2 if near else 1]]; m = mf.Mesh(V, np.array(I), None, np.zeros((9, 2)))
                f = np.cross(m.P[m.I[0][1]] - m.P[m.I[0][0]], m.P[m.I[0][2]] - m.P[m.I[0][0]]); m.I = m.I if f @ (m.P[m.I[0]].mean(0) - q - mid) > 0 else m.I[:, ::-1]; h = cp.hull(m, .012 * hgt); m = m.flat() or m; self.toon.append(cp.toon(self.tint(m, WHITE), 1)); self.quiet.append(h) if near else None
            if near and n % 3 == 0:
                self.stare(q + [0, .33 * hgt, 0], .20 * hgt, .055 * hgt, 0)
        for n, p in enumerate(rounds):                                                        # hair that saw a comb once
            q = np.asarray(p["pos"], float); hgt = 8 * p.get("scale", 1.0); self.toon.append(cp.toon(self.tint(mf.cylinder(.055 * hgt, .55 * hgt, 7).move(*(q - [0, .4, 0])), PLUM), 0)); c = q + [0, .72 * hgt, 0]
            for dx, dy, dz, rr in ((0, .06, 0, .30), (.24, -.04, .06, .21), (-.23, -.02, -.08, .22), (.02, -.06, .24, .20), (-.04, -.05, -.25, .20)):
                m = mf.icosphere(rr * hgt, 1).move(*(c + np.array([dx, dy, dz]) * hgt)); self.toon.append(cp.toon(self.tint(m, WHITE), 2)); self.quiet.append(cp.hull(m, .014 * hgt))
            self.stare(c, .30 * hgt, .085 * hgt, 1); f = unit((C - q) * [1, 0, 1]); sd = np.cross(f, [0, 1, 0]); o = c + sd * .20 * hgt + [0, .34 * hgt, 0]
            for j in range(5):
                self.coat.rod(o + sd * (j - 2) * .032 * hgt - [0, .10 * hgt, 0], o + sd * (j - 2) * .032 * hgt + [0, .02 * hgt, 0], .010 * hgt, GOLD, 3)
            self.coat.rod(o - sd * .08 * hgt + [0, .03 * hgt, 0], o + sd * .08 * hgt + [0, .03 * hgt, 0], .022 * hgt, GOLD, 4)

    def stare(self, c, dist, r, lids):
        """Two eyes in a crown. They watch the ball."""
        C = q3.BALL; f = unit((C - c) * [1, 0, 1]); sd = np.cross(f, [0, 1, 0])
        for s in (-1, 1):
            u = cp.Cut(np.asarray(c) + f * dist * 1.02 + sd * s * r * 1.15, f); u.flat(cp.oval(0, 0, r * 1.16, n=11), INK, 0); u.flat(cp.oval(0, 0, r, n=11), CREAM, .02); u.flat(cp.oval(s * -.15 * r, .15 * r, r * .42, n=8), INK, .04)
            if lids:
                u.z = .05; u.flat([(-r * 1.1, r * .35 + s * .25 * r), (r * 1.1, r * .35 - s * .25 * r), (r * .8, r * 1.1), (-r * .8, r * 1.1)], PINK, .06)
            self.cut(u)

    def rocks(self, items, places):
        for it in items:
            take(it)
        pal = ["#ffffff", "#f3e2ff", "#dff4ff"]
        for i, p in enumerate(places):
            m = mf.boulder_cluster(3, 2.2, (0.8, 2.6), seed=60 + i, detail=1).place(**p); self.toon.append(cp.toon(self.tint(m, pal[i % 3]), 3, k=.95)); self.quiet.append(cp.hull(m, .045)) if math.hypot(p["pos"][0], p["pos"][2]) < 72 else None

    def flush(self):
        self.coat.parts_seen = list(self.coat.parts.get("paint", ())); s = self.s; from_ = [(self.quiet, self.coat.mat["paint"], False), (self.toon, self.M["toon"], True)]
        for ms, mat, sh in from_:
            if ms:
                m = mf.concat(ms); s.add(m, mat, collide=None, shadows=sh, hung=True); print("    %-8s %6d" % ("cut" if mat is self.coat.mat["paint"] else "toon", m.nt))


def plain(s, keep=()):
    """Materials that nobody sees any more lose their pictures; the names stay (the game picks footsteps and bullet marks by name)."""
    seen = {it.mat for it in s.items if it.visible}
    for k, m in enumerate(s.mats):
        if k not in seen:
            s.mats[k] = mf.Material(name=m.name, tint=(.5, .5, .5, 1), roughness=.9, metallic=0.0)


def barber(c, prof, n, col, turns=2.0, step=.75):
    """A pole with two stripes that run round it."""
    ys = np.arange(prof[0][1], prof[-1][1] + step * .99, step); ys[-1] = prof[-1][1]; P, C, I = [], [], []; rad = np.interp(ys, [y for _, y in prof], [r for r, _ in prof]); tw = 2 * math.pi * turns * (ys - ys[0]) / (ys[-1] - ys[0])
    for j in range(len(ys) - 1):
        for i in range(n):
            a = [2 * math.pi * i / n, 2 * math.pi * (i + 1) / n]; b = len(P); P += [(rad[j] * math.sin(a[0] + tw[j]), ys[j], rad[j] * math.cos(a[0] + tw[j])), (rad[j] * math.sin(a[1] + tw[j]), ys[j], rad[j] * math.cos(a[1] + tw[j])), (rad[j + 1] * math.sin(a[1] + tw[j + 1]), ys[j + 1], rad[j + 1] * math.cos(a[1] + tw[j + 1])), (rad[j + 1] * math.sin(a[0] + tw[j + 1]), ys[j + 1], rad[j + 1] * math.cos(a[0] + tw[j + 1]))]; C += [rgb(col[i * len(col) // n])] * 4; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    P = np.array(P); N = unit(np.array([1.0, 0, 0])); N = P * [1, 0, 1]; N = N / np.linalg.norm(N, axis=1, keepdims=True); m = mf.Mesh(P + c, np.array(I), N, np.zeros((len(P), 2))); f = m.face_normals(); m.I = np.where(((f * N[m.I[:, 0]]).sum(1) < 0)[:, None], m.I[:, ::-1], m.I).astype(np.int32); m.C[:, :3] = np.float32(np.array(C)); return cp.weld(m)


# ================================================================================================= everything else that was a photograph
def keys(path):
    """The deck of the bridge as a keyboard: path is the middle line of its top, 4 m wide, 0.35 m thick."""
    p = np.asarray(path, float); y = lambda z: np.interp(z, p[:, 2], p[:, 1]); x = p[0, 0]; z0, z1 = p[0, 2], p[-1, 2]; n = 42; st = (z1 - z0) / n; Q, C = [], []  # noqa: E731

    def q(xa, xb, za, zb, dy, col):
        Q.append([(xa, y(za) + dy, za), (xb, y(za) + dy, za), (xb, y(zb) + dy, zb), (xa, y(zb) + dy, zb)]); C.append(rgb(col))
    for k in range(n):
        a = z0 + k * st; q(x - 1.72, x + 1.72, a + .025, a + st - .025, 0, GOLD if k == 17 else WHITE); q(x - 1.72, x + 1.72, a - .025 * (k > 0), a + .025, 0, INK)
        if k % 7 not in (2, 6) and k < n - 1:
            q(x - 1.72, x + .15, a + st * .69, a + st * 1.31, .012, INK)
    for a, b in zip(p[:-1], p[1:]):
        for s in (-1, 1):
            q(*sorted((x + s * 1.72, x + s * 2.0)), a[2], b[2], 0, PINK); Q.append([(x + s * 2, a[1], a[2]), (x + s * 2, b[1], b[2]), (x + s * 2, b[1] - .35, b[2]), (x + s * 2, a[1] - .35, a[2])]); C.append(rgb(CORAL))
        Q.append([(x - 2, a[1] - .35, a[2]), (x + 2, a[1] - .35, a[2]), (x + 2, b[1] - .35, b[2]), (x - 2, b[1] - .35, b[2])]); C.append(rgb(PLUM))
    m = ck.quads_mesh(np.array(Q), np.array(C)); f = m.face_normals(); c = m.P[m.I].mean(1); mid = np.stack([0 * c[:, 0] + x, y(c[:, 2]) - .17, c[:, 2]], 1); m.I = np.where(((f * (c - mid)).sum(1) < 0)[:, None], m.I[:, ::-1], m.I).astype(np.int32); m.recompute_normals(); return m


def face(c, w, h, col, eye, k, teeth=True):
    """A small flat face for a small box."""
    cr.paper(c, w, h, col, .045); s = min(w, h); r = s * (.17, .21, .15)[k % 3]; x = w * .21; y = h * .13; z = c.z
    for e in (-1, 1):
        if k % 5 == 3 and e == 1:                                                            # one eye gave up
            c.stroke([(x - r * .7, y - r * .7), (x + r * .7, y + r * .7)], .05); c.stroke([(x - r * .7, y + r * .7), (x + r * .7, y - r * .7)], .05); continue
        c.flat(cp.oval(e * x, y, r + .035, n=11), INK, z); c.flat(cp.oval(e * x, y, r, n=11), CREAM if col != CREAM else GOLD, z + .011); c.flat(cp.oval(e * x + r * .15, y - r * .2, r * .5, n=8), INK, z + .022)
        if k % 2:
            c.flat([(e * x - r * 1.15, y + r * (.35 + .3 * e)), (e * x + r * 1.15, y + r * (.35 - .3 * e)), (e * x + r * 1.0, y + r * 1.15), (e * x - r * 1.0, y + r * 1.15)], INK, z + .033)
    if teeth:
        a, b = w * .30, -h * .14; c.flat([(-a, b), (a, b), (a * .8, b - h * .20), (-a * .8, b - h * .20)], INK, z); n = 3 + k % 3
        for j in range(n):
            u0, u1 = -a * .92 + 1.84 * a * j / n, -a * .92 + 1.84 * a * (j + 1) / n; c.flat([(u0, b - .01), (u1, b - .01), ((u0 + u1) / 2, b - h * .13)], eye if j == 1 else WHITE, z + .012)


def old(T, tower_c=(-40, 0.8, 35)):
    """Bridge, tower, house, scaffold, small crates, barriers."""
    s, coat = T.s, T.coat; n = {"crate": 0, "bar": 0}; pal = [PINK, TEAL, GOLD, VIOLET, CORAL, MINT, CREAM, BLUE]
    for it in list(s.items[:coat.solid0[1]]):
        if not it.visible:
            continue
        name = s.mats[it.mat].name; m = it.mesh; c = m.center(); sz = m.P.max(0) - m.P.min(0); at_tower = math.hypot(c[0] + 40, c[2] - 35) < 7
        if name == "wood_deck":
            it_m = take(it)
            if abs(c[0] - 12) < 1 and c[2] < -10:
                coat.parts.setdefault("paint", []).append(keys(T.g["path"]))
            elif at_tower and sz[0] > 5:
                T.quiet.append(cp.paint_by(it_m, lambda N, _c: np.where(N[:, 1:2] > .5, rgb(CREAM), np.where(N[:, 1:2] < -.5, rgb(PLUM), rgb(PINK))))); u = cp.Cut((c[0], m.P[:, 1].max() + .012, c[2]), (0, 1, 0), (0, 0, 1)); u.disc(0, 0, 3.9, PINK, .08, n=24); u.star(0, 0, 3.2, GOLD, line=.08); T.cut(u)
            else:
                T.flat(it_m, GOLD if at_tower else "#ffb36b")
        elif name == "tower_stone":
            m = take(it)
            if at_tower and sz[1] > 10:
                coat.parts.setdefault("paint", []).append(barber(np.array(tower_c), [(4.2, -1.0), (4.0, 0.0), (3.3, 17.0)], 24, [PINK, CREAM, PINK, CREAM], 1.5, 1.0)); coat.parts["paint"].append(cp.paint_by(m.select(m.P[m.I].mean(1)[:, 1] > 17.75), lambda N, _c: np.where(np.abs(N[:, 1:2]) > .5, rgb(PLUM), rgb(GOLD))))
            else:
                coat.parts.setdefault("paint", []).append(cp.paint_by(m, lambda N, _c: np.where(N[:, 1:2] > .5, rgb(GOLD), rgb(CORAL if at_tower else VIOLET))))
        elif name == "rail_metal" and abs(abs(c[0] - 12) - 1.85) < .3 and c[2] < -10:         # the bridge's rails, with half the triangles
            take(it); pt = np.asarray(T.g["path"], float) + [math.copysign(1.85, c[0] - 12), 0, 0]
            for a, b in zip(pt[:-1:2], np.r_[pt[2::2], pt[-1:]]):
                coat.rod(a + [0, 1.0, 0], b + [0, 1.0, 0], .06, PINK, 4); coat.rod(a - [0, .05, 0], a + [0, 1.0, 0], .05, CREAM, 4); coat.rod(a + [0, .5, 0], b + [0, .5, 0], .025, CREAM, 3)
        elif name == "cliff_stone":                                                          # the hem of the world, far behind the peaks
            it.visible = False; T.flat(T.g["t"].skirt(lod=8), "#5a3aa2")
        elif name == "rail_metal":
            T.flat(take(it), GOLD if at_tower else TEAL if sz[1] > 8.5 and c[0] < 0 else PINK if sz[1] > 5 else CREAM)
        elif name == "hazard_metal":
            m = take(it); u = cp.Cut((c[0], m.P[:, 1].max() + .004, c[2]), (0, 1, 0), (0, 0, 1)); cr.paper(u, 3.0, 3.0, GOLD); u.star(0, 0, 1.1, PINK); T.cut(u); T.flat(m, INK)
        elif name == "lantern_glow":
            m = take(it); m.C[:, :3] = np.float32(rgb(GOLD)); m.UV[:] = 0; coat.parts.setdefault("glow", []).append(m)
        elif name == "crate_wood":
            m = take(it); N = m.face_normals(); ar = np.linalg.norm(np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]]), axis=1); hz = np.abs(N[:, 1]) < .1; f = N[hz][np.argmax(ar[hz])].astype(float); f = unit(f * [1, 0, 1]); a = float((m.P @ f).max() - (m.P @ f).min()); lo = m.P[:, 1].min(); k = n["crate"]; n["crate"] += 1; col = pal[k % 8]; mid = np.array([c[0], lo + a / 2, c[2]])
            coat.parts.setdefault("paint", []).append(T.tint(mf.box(a - .01, a - .01, a - .01, 0).rotate(y=math.degrees(math.atan2(f[0], f[2]))).move(mid[0], lo, mid[2]), INK)); sd = np.cross(f, [0, 1, 0])
            for j, g in enumerate((f, -f, sd, -sd)):
                u = cp.Cut(mid + g * a / 2, g); face(u, a, a, col, GOLD if col != GOLD else PINK, k + j); T.cut(u)
            u = cp.Cut(mid + [0, a / 2 + .002, 0], (0, 1, 0), f); cr.paper(u, a, a, col, .045); T.cut(u)
        elif name == "concrete" and sz[1] < 1.4 and max(sz[0], sz[2]) < 3.5:                  # barriers: jaws
            m = take(it); k = n["bar"]; n["bar"] += 1; N = m.face_normals(); g = N[(np.abs(N[:, 1]) < .5) & (np.abs(N[:, 1]) > .05)]; T.flat(m, INK); y0 = m.P[:, 1].min()
            for e in (1, -1):
                f = unit(g[0] * [1, 0, 1]) * e; nf = unit(f + [0, .2, 0]); u = cp.Cut(np.array([c[0], y0 + .5, c[2]]) + f * .25 + nf * .004, nf); cr.paper(u, 2.98, 1.0, (PINK, GOLD, TEAL)[k % 3], .045); u.flat([(-1.3, .30), (1.3, .30), (1.2, -.34), (-1.2, -.34)], INK); u.z += .011
                for j in range(9):
                    x0, x1 = -1.26 + 2.52 * j / 9, -1.26 + 2.52 * (j + 1) / 9; u.flat([(x0 + .01, .28), (x1 - .01, .28), ((x0 + x1) / 2, -.02)], WHITE); j < 8 and u.flat([(x0 + .17, -.32), (x1 + .11, -.32), ((x0 + x1) / 2 + .14, -.06)], GOLD if j == 5 else WHITE)
                T.cut(u)
        elif name == "concrete":                                                             # the pump house, inside and on top
            m = take(it); top = 7.9

            def paint(N, q):
                y = q[:, 1:2]; up = N[:, 1:2] > .5; dn = N[:, 1:2] < -.5; wall = np.where(y < .6 + 3.6, rgb("#c7a6ff"), np.where(y < top, rgb("#7fe3d2"), rgb(PINK))); return np.where(up, np.where(y > top, rgb("#ffd76a"), rgb(CORAL)), np.where(dn, rgb(PLUM), wall))
            coat.parts.setdefault("paint", []).append(cp.paint_by(m, paint))
            if m.P[:, 1].min() < 1.0:                                                        # a checkered floor, 4 cm over the ground that lies level with the slab
                a = math.radians(8); u = cp.Cut((17, .64, 15), (0, 1, 0), (math.sin(a), 0, math.cos(a))); u.flat([(-6.7, -4.7), (6.7, -4.7), (6.7, 4.7), (-6.7, 4.7)], INK, 0)
                for i in range(7):
                    for j in range(5):
                        x, y = -6.66 + 13.32 / 7 * i, -4.66 + 9.32 / 5 * j; u.flat([(x + .03, y + .03), (x + 1.87, y + .03), (x + 1.87, y + 1.83), (x + .03, y + 1.83)], CORAL if (i + j) % 2 else "#ffd76a", .008)
                T.cut(u)
        elif name.startswith("pad_"):
            m = take(it); glow = "glow" in name; self_ = s.mats[it.mat]; col = np.asarray(self_.emission[:3] if self_.emission is not None else self_.tint[:3], float); m.C[:, :3] = np.float32(col / max(col.max(), 1e-3) if glow else rgb(PLUM)); m.UV[:] = 0; coat.parts.setdefault("glow" if glow else "paint", []).append(m)
        elif name not in ("creek_water",):
            print("    still old:", name, m.nt, np.round(c, 1).tolist()); T.flat(take(it), VIOLET)
    for it in s.items[:coat.solid0[1]]:
        if it.visible and s.mats[it.mat].name == "creek_water":
            m = take(it); m.UV = np.float32(m.P[:, [0, 2]]); m.C[:] = 1.0; m.N[:] = np.float32([0, 1, 0]); s.add(m, T.M["water"], collide=None, shadows=False)


def board(c, w, h, col):
    """The front of a flying stage: a row of teeth."""
    cr.paper(c, w, h, col, .05); n = max(3, int(w / .62)); z = c.z; a = w / 2 - .12
    c.flat([(-a, h * .30), (a, h * .30), (a, -h * .32), (-a, -h * .32)], INK, z)
    for j in range(n):
        x0, x1 = -a + 2 * a * j / n + .02, -a + 2 * a * (j + 1) / n - .02; c.flat([(x0, h * .28), (x1, h * .28), ((x0 + x1) / 2, -h * .24)], GOLD if j % 5 == 2 else WHITE, z + .012)
