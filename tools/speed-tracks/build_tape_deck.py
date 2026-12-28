"""TAPE DECK: an abandoned record shop at midnight, and you are the size of a bee.
    ./run.sh build_tape_deck.py --fast --fly | --fly | --install | --shots 330,790 (single pictures from the pilot's eye)
    --look: pictures of the last build, no bake (with --shots, --fly). NOHULL=1: no ink shells, for pictures only (the preview shows them pink)

The lap: lamp and counter > record canyon > through both hubs of a giant cassette (with the machine room behind it) > the tape road >
over the edge of the shelf > down onto a spinning record > between the amplifier's meters and tubes > in at the back of a speaker and out
through its torn cone. World: y 0 is the counter top, the shop window is south (-z), the shelves are north."""
import json
import math
import os
import sys

import numpy as np

import giants
import tape_deck_art as art
import trackkit as tk
from trackkit import V, mf, moved

INK, CREAM, PINK, YELLOW, TEAL, RED, COBALT, ORANGE, MINT, VIOLET, BROWN = "#17131f", "#f0e6cc", "#ff2b88", "#ffc31c", "#18a89a", "#e8402a", "#3357e0", "#ff7d22", "#9fe3c4", "#7440d8", "#5c3423"
HUB_Y, REC = 122.0, V(582, 34, 140)

t = tk.Track("tape-deck", "TAPE DECK", song="tape_deck", bpm=140, tagline="a record shop at midnight", far=1700)

# =============================================================================================== the line
pen = t.pen(0, 20, 0, heading=0)
pen.straight(150, 0).mark("canyon").arc(120, 50, 14).arc(120, -100, 28).arc(120, 50, 14).mark("canyon_end")
pen.straight(110, 44).mark("cassette").straight(106, 2).mark("behind").arc(75, 180, 0).mark("back_in").straight(110, 0).mark("tape")
pen.arc(75, -90, 8).mark("run").straight(90, 8).mark("bulge").arc(60, -69, 6).arc(60, 138, 6).arc(60, -69, 6).mark("bulge_end").straight(64, 6).mark("turn")
pen.arc(75, 90, 4).mark("edge").straight(14, 0).mark("drop").straight(30, -16).straight(88, -80).straight(44, -20).mark("landed")   # 44 degrees: steeper than that the pilots fly over the ring
pen.straight(160, 0).mark("spindle").arc(92, 90, 0).mark("off").straight(100, 0).mark("amp")
pen.go(0, 50, -480, heading=0, r=85, turns="lsr").mark("port").straight(170, 0).mark("cone").straight(110, -30).mark("final").straight(200, 0)
pen.pts.pop()
t.line(pen)
S = t.s
L = t.length

# ---- rings: uneven, because the bulge has none (that is where the shortcut is)
b0, b1 = S("bulge") + 16, S("bulge_end") - 16
t.gates = [100, 205, 320, 432, S("canyon_end") + 14, S("cassette") - 4, S("behind") + 34, S("behind") + 168, S("back_in") + 62, S("tape") + 66, b0, b1, S("turn") + 40, S("edge") + 2,
           0.5 * (S("drop") + S("landed")) + 16, S("spindle") + 0, S("spindle") + 118, S("amp") - 8, S("amp") + 84, S("amp") + 186, S("amp") + 294, S("amp") + 398, S("amp") + 502, S("amp") + 600, S("port") - 205, S("port") - 104, S("port") + 6, S("cone") - 44, S("cone") + 78, L - 100]
t.radius(S("cassette") - 40, S("back_in") + 55, 10.5)
t.radius(S("port") - 30, S("cone") + 30, 10.5)
t.radius(S("back_in") + 56, S("landed") + 12, 12.0)


# =============================================================================================== materials: twelve printed pages, one that shines, one of light
R = art.rev(); PM = art.PM
M = lambda name, gen, **k: t.mat(name, gen, relief=0.0, rev=R, **k)  # noqa: E731
WOOD = M("wood", art.desk, tile=120, size=1024); SHELF = M("shelf", art.shelf, tile=300, size=1024); VINYL = M("vinyl", art.grooves, tile=120, size=1024); WORKS = M("works", art.works, tile=110, size=1024)
PAINT = M("paint", art.paint, tile=52, size=512); WEAVE = M("weave", art.weave, tile=60, size=512); PIC = M("pics", art.small_pictures, tile=PM, size=1024); BIG = M("big", art.big_pictures, tile=PM, size=1024); STRIP = M("strips", art.strips, tile=PM, size=1024)
COVS = [M("sleeves%d" % k, art.sleeves, tile=PM, size=1024, part=k) for k in range(3)]; LIT = M("pics_lit", art.small_pictures, kind="glow", tile=PM, size=1024)      # the same page without the light of the shop, for things that must be seen
GLOW = t.mat("glow", kind="glow", emit=1.4); BEAM = t.mat("beam", kind="beam")
for q_ in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q_.m.unshaded and q_.m.gen:
        q_.m.textures = lambda f=q_.m.textures: {k: v for k, v in f().items() if k != "orm"}
LINES = not os.environ.get("NOHULL")                                          # the preview shows ink shells pink: NOHULL=1 leaves them out there
ROOM = np.float32([(-1100, -70, -734), (1300, 720, 1002)])                    # the space of the first version
OUT = []                                                                      # prints and ink shells: they neither catch nor block a lamp


# =============================================================================================== small tools
ball, pipe, cone_ = (lambda *a, f_=f_, **k: giants.out(f_(*a, **k)) for f_ in (giants.ball, giants.tube, giants.cone))      # facing outward


def flat(poly, color=1.0, z=0.0, holes=()):
    """A flat cut-out in the xy plane facing -z (toward an oncoming pilot)."""
    pts, tri = mf.prims.triangulate([tuple(map(float, q)) for q in poly], [[tuple(map(float, q)) for q in h] for h in holes]); pts = np.asarray(pts, float); m = mf.Mesh(np.c_[pts, np.full(len(pts), float(z))], np.array(tri), np.repeat([[0, 0, -1.0]], len(pts), 0), pts); f = m.P[m.I]; bad = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2] > 0; m.I[bad] = m.I[bad][:, ::-1]
    return tk.tinted(m, color)


def cbox(w, h, d, bevel=0.0):
    """A box around its own middle."""
    return mf.box(w, h, d, bevel).move(0, -h / 2, 0)


def solid(m):
    """Turns a closed mesh right side out."""
    f = m.P[m.I].astype(float); f = f - m.center(); return m.flip() if np.einsum("ij,ij->i", f[:, 0], np.cross(f[:, 1], f[:, 2])).sum() < 0 else m


def lay(m, y=0.0):
    """Flat art (facing -z) laid on a table: it faces up, its top points north."""
    return m.rotate(90, 0, 0).move(0, y, 0)


def ngon(x, y, r, n=24, phase=0.0, squash=1.0):
    a = np.arange(n) * 2 * math.pi / n + math.radians(phase); return [(x + r * math.cos(q), y + r * squash * math.sin(q)) for q in a]


def quadp(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(w, h, r, n=5, x=0.0, y=0.0):
    return [(px + x, py + y) for px, py in mf.prims.rounded_rect(w, h, r, n)]


def grown(poly, d):
    """The same outline, d wider all round."""
    p = np.asarray(poly, float); p = p if giants.area(p) > 0 else p[::-1]; return giants.grow(p, d).tolist()


def band(x, y, r0, r1, color, a0=0.0, a1=360.0, n=32, z=0.0):
    """A flat arc, facing -z."""
    a = np.radians(np.linspace(a0, a1, n + 1)); c = np.stack([np.cos(a), np.sin(a)], 1); P = np.concatenate([c * r0 + (x, y), c * r1 + (x, y)]); i = np.arange(n); k = n + 1
    m = mf.Mesh(np.c_[P, np.full(len(P), float(z))], np.concatenate([np.stack([i, i + 1, i + k], 1), np.stack([i + 1, i + k + 1, i + k], 1)]), np.repeat([[0, 0, -1.0]], len(P), 0), P); f = m.P[m.I]
    if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0:
        m.I = m.I[:, ::-1].copy()
    return tk.tinted(m, color)


def stroke(points, w, color, z=0.0):
    """A fat hand-drawn line in the xy plane, facing -z."""
    p = np.asarray(points, float); d = tk.unit(np.gradient(p, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; k = len(p); P = np.concatenate([p - n, p + n]); i = np.arange(k - 1)
    m = mf.Mesh(np.c_[P, np.full(2 * k, float(z))], np.concatenate([np.stack([i, i + 1, i + k], 1), np.stack([i + 1, i + k + 1, i + k], 1)]), np.repeat([[0, 0, -1.0]], 2 * k, 0), P); f = m.P[m.I]
    if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0:
        m.I = m.I[:, ::-1].copy()
    return tk.tinted(m, color)


def rod(a, b, r, seg=10, r1=None):
    """A round bar from a to b."""
    a, b = V(a), V(b); d = b - a; m = mf.cylinder(r, float(np.linalg.norm(d)), seg, r_top=r1); R_ = tk.look_rotation(tk.unit(d), (0, 1, 0) if abs(tk.unit(d)[1]) < 0.95 else (1, 0, 0)); M_ = np.eye(4); M_[:3, 0], M_[:3, 1], M_[:3, 2] = R_[:, 0], R_[:, 2], -R_[:, 1]
    if np.linalg.det(M_[:3, :3]) < 0:
        M_[:3, 0] *= -1
    M_[:3, 3] = a
    return m.transform(M_)


def zcyl(r, z0, z1, seg=24, r1=None):
    """A solid cylinder along z."""
    return rod((0, 0, z0), (0, 0, z1), r, seg, r1)


def zring(profile, seg=48):
    """A closed (radius, z) outline turned round the z axis: rings, tubes, wheels with a hole. Faces point away from the outline."""
    q = np.asarray(profile, float); out = []; k = len(q); area = sum(q[i][0] * q[(i + 1) % k][1] - q[(i + 1) % k][0] * q[i][1] for i in range(k)); q = q if area > 0 else q[::-1]
    a = np.arange(seg + 1) * 2 * math.pi / seg; c, s = np.cos(a), np.sin(a); i = np.arange(seg)
    for (r0, z0), (r1, z1) in zip(q, np.roll(q, -1, 0)):
        d = math.hypot(r1 - r0, z1 - z0)
        if d < 1e-6:
            continue
        nr, n_z = (z1 - z0) / d, -(r1 - r0) / d; P = np.concatenate([np.stack([c * r0, s * r0, 0 * a + z0], 1), np.stack([c * r1, s * r1, 0 * a + z1], 1)]); N = np.tile(np.stack([c * nr, s * nr, 0 * a + n_z], 1), (2, 1))
        UV = np.concatenate([np.stack([a * max(r0, r1), 0 * a], 1), np.stack([a * max(r0, r1), 0 * a + d], 1)]); m = mf.Mesh(P, np.concatenate([np.stack([i, i + 1, i + seg + 1], 1), np.stack([i + 1, i + seg + 2, i + seg + 1], 1)]), N, UV); f = m.P[m.I]
        if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * m.N[m.I[:, 0]]).sum() < 0:
            m.I = m.I[:, ::-1].copy()
        out.append(m)
    return mf.concat(out)


def upright(m):
    """z axis to y axis (a wheel lies down)."""
    return m.rotate(-90, 0, 0)


def slab(x0, x1, y0, y1, z0, z1, bevel=0.0):
    return cbox(x1 - x0, y1 - y0, z1 - z0, bevel).move((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def panel(x0, x1, z0, z1, y, cell=60.0):
    """A level floor made of cells, so the light on it has somewhere to live."""
    nx, nz_ = max(1, int(round((x1 - x0) / cell))), max(1, int(round((z1 - z0) / cell))); X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz_ + 1), indexing="ij"); P = np.stack([X, 0 * X + y, Z], -1).reshape(-1, 3); a = (np.arange(nx)[:, None] * (nz_ + 1) + np.arange(nz_)[None]).reshape(-1); b = a + nz_ + 1
    return mf.Mesh(P, np.concatenate([np.stack([a, a + 1, b], 1), np.stack([b, a + 1, b + 1], 1)]), np.repeat([[0, 1.0, 0]], len(P), 0), P[:, [2, 0]])


def screen(p, du, dv, nu, nv, normal, uv=None):
    """A flat wall made of cells: corner p, edges du and dv. uv: metres along the edges, or a box (u0, v0, u1, v1) stretched over it."""
    p, du, dv = V(p), V(du), V(dv); a, b = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); a, b = a.reshape(-1), b.reshape(-1); P = p + a[:, None] * du + b[:, None] * dv; lu, lv = np.linalg.norm(du), np.linalg.norm(dv); UV = np.stack([a * lu, b * lv], 1) if uv is None else np.stack([uv[0] + a * (uv[2] - uv[0]), uv[1] + b * (uv[3] - uv[1])], 1)
    k = (np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)[None]).reshape(-1); j = k + nv + 1; return _face(mf.Mesh(P, np.concatenate([np.stack([k, j, k + 1], 1), np.stack([j, j + 1, k + 1], 1)]), None, UV), normal)


def _face(m, n):
    """Turns flat art toward direction n."""
    f = m.P[m.I]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); bad = c @ np.asarray(n, float) < 0; m.I = np.array(m.I); m.I[bad] = m.I[bad][:, ::-1]; m.N = np.float32(np.repeat([tk.unit(np.asarray(n, float))], len(m.P), 0)); return m


def heading(s):
    f = t.fwd(s); return math.degrees(math.atan2(f[0], f[2]))


def corridor(a, b, x, floor=0.0, top=999.0):
    """Soft walls left and right with the ground below, in pieces because the line climbs."""
    n = max(1, int(round((b - a) / 34))); q = np.linspace(a, b, n + 1)
    for s0, s1 in zip(q[:-1], q[1:]):
        t.wall(s0, s1 - 0.1, x0=-x, x1=x, y0=-(min(t.at(s0)[1], t.at(s1)[1]) - floor) + 0.5, y1=top)


def stand(m, s, lat, y=0.0, turn=0.0, rx=0.0, rz=0.0, ahead=0.0):
    """Puts a prop (base at its y 0, front facing -z) on the ground beside the line."""
    p = t.off(s, 0, 0) + unit_flat(t.right(s)) * lat + unit_flat(t.fwd(s)) * ahead; return moved(m, p[0], y, p[2], rx=rx, ry=heading(s) + turn, rz=rz)


def unit_flat(v):
    return tk.unit(V(v[0], 0, v[2]))


def _star(r0, r1, n):
    return [((r0 if k % 2 == 0 else r1) * math.sin(k * math.pi / n), (r0 if k % 2 == 0 else r1) * math.cos(k * math.pi / n)) for k in range(2 * n)]


# =============================================================================================== ink and pictures
def ink(m, w):
    """The ink line round a body: the body again, w bigger and turned inside out. Corners that share a place move together, so the line has no gaps."""
    P, N = m.P.astype(float), tk.unit(m.N.astype(float)); _, first, k = np.unique(np.round(P * 50).astype(np.int64), axis=0, return_index=True, return_inverse=True); k = k.reshape(-1); S_ = tk.unit(np.stack([np.bincount(k, N[:, q]) for q in range(3)], 1)); low = np.ones(len(S_)); np.minimum.at(low, k, (S_[k] * N).sum(1))
    I = k[m.I][:, ::-1]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; return tk.tinted(mf.Mesh(P[first] + S_ * (w / np.clip(low, 0.5, 1))[:, None], I, -S_, np.zeros((len(S_), 2))), INK)


def printed(mat, mesh, tint=None, soft=True, **k):
    """Scenery with its own flat colors: no lamp reaches it and it throws no shadow. soft=False: the clearance check still sees it."""
    n = len(t.items); t.add(mat, mesh, tint=tint, bake=False, refine=False, soft=soft, **k); OUT.extend(t.items[n:])
    for i in t.items[n:]:
        i.mesh.P = np.clip(i.mesh.P, *ROOM)                                 # no ink line makes the map any bigger


def outline(mesh, w, **k):
    if LINES:
        printed(PAINT, [ink(m, w) for m in (mesh if isinstance(mesh, (list, tuple)) else [mesh])], **k)


def body(mesh, tint, w=0.6, mat=None, **k):
    """A thing of the shop: lit paint with an ink line."""
    t.add(mat or PAINT, mesh, tint=tint, **k); outline(mesh, w, **({"vis": k["vis"]} if "vis" in k else {}))


def rimline(poly, depth, z0, inset, w, f=lambda m: m):
    """The ink line round a plate with a way through it: only the edge gets a shell, the middle stays open."""
    outline(f(solid(mf.extrude_xy(poly, depth, [grown(poly, -inset)], z0=z0))), w)


def dress(m, name, box):
    """Lays a picture of an atlas page over flat art: box = the metres (x0, y0, x1, y1) it covers."""
    c = art.cell(name); m.UV = np.float32(np.stack([c[0] + (m.P[:, 0] - box[0]) / (box[2] - box[0]) * (c[2] - c[0]), c[1] + (m.P[:, 1] - box[1]) / (box[3] - box[1]) * (c[3] - c[1])], 1)); return m


def card(name, w, h, z=0.0, part=(0.0, 1.0)):
    """A picture w x h around its middle, facing -z. part: which share of its width is shown."""
    a, b = part; full = w / (b - a); return dress(flat(quadp(-w / 2, -h / 2, w / 2, h / 2), 1.0, z), name, (-w / 2 - a * full, -h / 2, -w / 2 + (1 - a) * full, h / 2))


def pdisc(name, r, n=26, hole=0.0, z=0.0, bleed=1.0):
    """A round picture facing -z, with a hole if you like."""
    m = band(0, 0, hole, r, 1.0, 0, 360, n, z) if hole else flat(ngon(0, 0, r, n), 1.0, z); return dress(m, name, (-r * bleed, -r * bleed, r * bleed, r * bleed))


def ribbon(name, P0, P1, along, normal, scale=1.0):
    """A strip picture between two lines of points. along: metres at every point; one picture is 1024 / its height in pixels times as long as it is wide."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float); n = len(P0); v0, v1 = art.band(name); wide = float(np.linalg.norm(P1 - P0, axis=1).mean()); y0, y1 = art.BANDS[name]; per = PM / (wide * 1024 / (y1 - y0)) * scale; u = np.asarray(along, float) * per; i = np.arange(n - 1)
    m = mf.Mesh(np.concatenate([P0, P1]), np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]), None, np.concatenate([np.stack([u, np.full(n, v0)], 1), np.stack([u, np.full(n, v1)], 1)])); f = m.P[m.I]; c = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); N = np.asarray(normal, float); N = np.broadcast_to(N, (len(f), 3)) if N.ndim == 1 else N[np.minimum(m.I.min(1) % n, len(N) - 1)]; bad = (c * N).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); return m


def hoop(name, r, z0, z1, seg=36, turns=None, out=True, taper=0.0):
    """A strip picture once round a cylinder along z (radius r), seen from outside or from inside."""
    a = np.arange(seg + 1) * 2 * math.pi / seg; c = np.stack([np.cos(a), np.sin(a)], 1); P0, P1 = np.c_[c * r, np.full(seg + 1, z0)], np.c_[c * (r + taper), np.full(seg + 1, z1)]; m = ribbon(name, P0, P1, a * r, np.c_[c, 0 * a] * (1 if out else -1)); y0, y1 = art.BANDS[name]; whole = 2 * math.pi * r * PM / (np.linalg.norm(P1[0] - P0[0]) * 1024 / (y1 - y0)); k = turns or max(1, round(whole / PM)); m.UV[:, 0] *= np.float32(k * PM / whole); return m


def apart(ms, step):
    """Flat art in layers: every layer gets the same distance to the next, enough for the depth buffer at the distance it is seen from (d * d / 671 km)."""
    z = np.unique(np.round(np.concatenate([m.P[:, 2] for m in ms]), 2))[::-1]
    for m in ms:
        m.P[:, 2] = -np.float32(step) * np.argmin(np.abs(m.P[:, 2:3] - z[None]), 1)
    return ms


def where(name):
    return next((COVS[k] for k, q in enumerate(art.SETS) if name in q), PIC)


# ---- cut paper for everything that moves and must be seen: flat tones, ink line, no light of the shop
TONES = np.array([(0.46, 0.34, 0.60), (0.78, 0.68, 0.84), (1.0, 1.0, 1.0)])


def toon(m, color, light=(-0.45, 0.70, -0.62), cut=(-0.05, 0.45)):
    """Three flat tones, chosen by the way each face looks."""
    f = m.P[m.I].astype(float); n = tk.unit(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])); a = tk.unit(m.N[m.I].astype(float).mean(1)); n = np.where((n * a).sum(1)[:, None] < 0, -n, n); k = n @ tk.unit(V(light)); g = (k > cut[0]).astype(int) + (k > cut[1]); r = mf.Mesh(f.reshape(-1, 3), np.arange(3 * len(f)).reshape(-1, 3), np.repeat(n, 3, 0), np.zeros((3 * len(f), 2))); r.C[:, :3] = np.float32(np.repeat(tk.rgb(color) * TONES[g], 3, 0)); return r


def comic(solids, flats=(), w=0.4, light=(-0.45, 0.70, -0.62)):
    """[(mesh, color)] in flat tones with an ink line round them, plus flat art that has its colors already: one mesh, one draw call."""
    out = [toon(m, c, light) for m, c in solids] + list(flats)
    if LINES and w:
        out += [ink(m, w) for m, _ in solids]
    return (GLOW, giants.weld(mf.concat(out)))


def disc_(x, y, r, color, z, n=14, sq=1.0, turn=0.0):
    return flat(ngon(x, y, r, n, turn, sq), color, z)


def peeper(x, y, r, iris, z, look=(0, 0), n=14, slit=False):
    """An eye cut from paper: ink, white, iris, pupil, glint."""
    ix, iy = x + look[0] * r * 0.4, y + look[1] * r * 0.4; return [disc_(x, y, r * 1.16, INK, z, n), disc_(x, y, r, CREAM, z - 0.10, n), disc_(ix, iy, r * 0.56, iris, z - 0.20, n - 2), flat(ngon(ix, iy, r * 0.42, 8, 0, 1.0) if not slit else [(ix, iy - r * 0.5), (ix + r * 0.16, iy), (ix, iy + r * 0.5), (ix - r * 0.16, iy)], INK, z - 0.30) if slit else disc_(ix, iy, r * 0.30, INK, z - 0.30, 8), disc_(ix - r * 0.2, iy + r * 0.24, r * 0.14, "#ffffff", z - 0.38, 5)]


def bite(x, y, w, h, z, n=5, color=CREAM, back="#7a0f30", bend=0.0):
    """A mouth full of points."""
    f = lambda u: y + bend * (u * 2 - 1) ** 2  # noqa: E731
    u = np.linspace(0, 1, 9); up, low = [(x + (q - 0.5) * w, f(q) + h / 2 * (1 - abs(q * 2 - 1) ** 3)) for q in u], [(x + (q - 0.5) * w, f(q) - h / 2 * (1 - abs(q * 2 - 1) ** 3)) for q in u]; o = low[:-1] + up[::-1][:-1]; out = [flat(grown(o, 0.28 * h ** 0.5), INK, z), flat(o, back, z - 0.08)]; at = lambda c, q: np.array([np.interp(q, u, [p[j] for p in c]) for j in (0, 1)])  # noqa: E731
    for k in range(n):
        a, b = (k + 0.12) / n, (k + 0.88) / n; m = (a + b) / 2; out.append(flat([at(up, a), at(up, m) * 0.36 + at(low, m) * 0.64, at(up, b)], color, z - 0.16))
        if k:
            a, b = (k - 0.36) / n, (k + 0.36) / n; m = (a + b) / 2; out.append(flat([at(low, a), at(low, b), at(low, m) * 0.52 + at(up, m) * 0.48], color, z - 0.18))
    return out


def bent(ms, r):
    """Flat art on the front (-z) of an upright drum of radius r."""
    for m in ms:
        m.P[:, 2] += np.float32(r - np.sqrt(np.maximum(r * r - m.P[:, 0] ** 2, 0.0))) * 1.0
    return ms


# =============================================================================================== air and light
def air():
    path = os.path.join(tk.STAGE, t.slug, "sky.jpg"); os.makedirs(os.path.dirname(path), exist_ok=True); art.room(path, V(240, 90, 60))
    t.sky("#141f4c", "#34539c", "#0d1128", light=1.25, floor=(0.085, 0.080, 0.13), panorama=path); t.fog("#1a2c62", 0.00022); t.ground_y = 0.0
    t.sun(188, 17, "#a9c0ff", 1.05, glow=0.0); t.racers_light("#8092c8", "#7a7ca0", "#6a4a3a", 0.75)
    t.lamp((-8, 136, 40), "#ffa838", level=1.75, at=136, reach=640)         # the lamp over the counter
    t.floor_y = -90.0; t.roof = 720.0                                       # the play space of the first version


def bake_without_prints():
    rows = t.items[:]; mine = {id(q) for q in OUT}; t.budget_total -= sum(q.mesh.nt for q in OUT); t.items = [q for q in rows if id(q) not in mine]; kit_bake(); t.items += [q for q in rows if id(q) in mine]


kit_bake, t._bake = t._bake, bake_without_prints


# =============================================================================================== the shop
WX0, WX1, WZ = -420.0, 900.0, -720.0                                       # counter's west edge and east end; the window wall


def shop():
    t.add(WOOD, panel(-330, 900, -690, 980, 0, 55), tint=(0.74, 0.70, 0.84)); body(slab(-346, -330, -70, 1.2, -690, 980), 0.8, 2.0, WOOD)
    # The street outside: one print behind the frame of the window. It cuts the moonlight into panes.
    w = art.WIN; printed(BIG, screen((w[2], w[1], WZ - 13), (w[0] - w[2], 0, 0), (0, w[3] - w[1], 0), 1, 1, (0, 0, 1), art.cell("window", 1.0))); fr = []
    x, y, r_ = art.MOON; fl = [disc_(0, 0, r_ + 9, INK, 0, 44), disc_(0, 0, r_, "#ffefb0", -1.0, 44)] + [flat([(r_ * 0.985 * math.cos(q), r_ * 0.985 * math.sin(q)) for q in np.radians(np.linspace(-120, 45, 22))] + [(r_ * 0.93 * math.cos(q) - r_ * 0.17, r_ * 0.93 * math.sin(q) + r_ * 0.12) for q in np.radians(np.linspace(38, -112, 20))], "#f0a63a", -1.8)]
    fl += [disc_(*q, "#e8a03c", -2.6, 16) for q in ((-68, 66, 17), (22, 98, 12), (-94, -38, 11), (82, -52, 17))] + bite(0, -56, 142, 62, -2.6, 9, "#fffbe8", "#5a1034", bend=16)      # the moon looks in, and it is no friend of yours
    for sx in (-1, 1):
        eye_ = [(sx * 14, 12), (sx * 24, 34), (sx * 52, 46), (sx * 72, 36), (sx * 66, 12), (sx * 40, 2)]; fl += [flat(grown(eye_, 5), INK, -2.6), flat(eye_, "#fffbe8", -3.6), disc_(sx * 36, 20, 13, INK, -4.6, 16), disc_(sx * 36 - 4, 25, 4, "#ffffff", -5.6, 8), flat([(sx * 6, 22), (sx * 82, 58), (sx * 80, 72), (sx * 4, 38)], INK, -5.6)]
    printed(GLOW, [m.rotate(0, 180, 0).move(x, y, WZ - 9.5) for m in apart(fl, 1.7)])      # less than 1.7 m and the layers fight in the depth buffer at s 2046
    for x in (-560, -300, -44, 330, 630, 930):
        fr.append(slab(x - 11, x + 11, 0, 700, WZ - 12, WZ + 14))
    for y0, y1 in ((-60, 34), (284, 304), (640, 720)):
        fr.append(slab(-900, 1300, y0, y1, WZ - 12, WZ + 12))
    t.add(PAINT, fr, tint="#4a2f9c", bake=False); outline(fr, 3.0)
    side = [slab(-1100, -550, -60, 720, WZ - 14, WZ + 10), slab(920, 1300, -60, 720, WZ - 14, WZ + 10)]; t.add(PAINT, side, tint="#2a2478", bake=False)
    # Shelves of records along the other three walls: prints, a little darker toward the top.
    for p, d, n in (((-560, 0, 1000), (1490, 0, 0), (0, 0, -1)), ((925, 0, 1000), (0, 0, -1734), (-1, 0, 0)), ((-560, 0, -734), (0, 0, 1734), (1, 0, 0))):
        q = screen(p, d, (0, 450, 0), 5, 3, n); q.C[:, :3] *= np.float32(0.80 - 0.30 * q.P[:, 1:2] / 450) * np.float32([0.88, 0.80, 1.12]); printed(SHELF, q)
    for a, b in (((-572, 978), (937, 1002)), ((905, -734), (937, 1002)), ((-572, -734), (-540, 1002))):
        q = slab(a[0], b[0], 446, 460, a[1], b[1]); t.add(PAINT, q, tint="#7a3a2c", bake=False); outline(q, 2.5)


def posters():
    """Six covers pinned to the wall of records, each with its own little light."""
    for k, (z, w, kind) in enumerate(((470, 190, "wings"), (210, 170, "bolt_eye"), (-30, 190, "punk"))):
        m = moved(mf.concat([card(kind, w, w)]), 916, 225 - 20 * (k % 2), z, ry=90, rz=(-4, 3, -3)[k]); t.add(where(kind), m); outline(moved(cbox(w, w, 1.0), 917, 225 - 20 * (k % 2), z, ry=90, rz=(-4, 3, -3)[k]), 3.0); t.lamp((860, 330, z), "#ffc27a", level=0.9, at=110, reach=260)
    for k, (x, w, kind) in enumerate(((-180, 190, "horns"), (420, 200, "coil"), (640, 170, "heart"))):
        t.add(where(kind), moved(card(kind, w, w), x, 330, 966, rz=(3, -4, 4)[k])); outline(moved(cbox(w, w, 1.0), x, 330, 967, rz=(3, -4, 4)[k]), 3.0); t.lamp((x, 440, 930), "#ffc27a", level=0.9, at=110, reach=260)


def sleeve(name, w, f, back=INK, both=None, line=1.4, h=None, **k):
    """A record sleeve standing on its lower edge, front to -z, put in place by f."""
    h = h or w; m = cbox(w, h, 2.2).move(0, h / 2, 0); t.add(where(name), f(card(name, w, h, -1.1).move(0, h / 2, 0)), **k); fz = m.N[m.I[:, 0], 2]; t.add(PAINT, f(m.select(np.abs(fz) < 0.5 if both else fz > -0.5)), tint=back, **k); outline(f(m), line, **k)
    if both:
        t.add(where(both), f(card(both, w, h, -1.1).move(0, h / 2, 0).rotate(0, 180, 0)), **k)


def facing(ms, at, d, up=(0, 1, 0)):
    """Flat art (or a list of it) that faces -z is put at a place and turned toward direction d."""
    M_ = np.eye(4); M_[:3, :3] = tk.look_rotation(-tk.unit(V(d)), up); M_[:3, 3] = V(at); return [m.copy().transform(M_) for m in (ms if isinstance(ms, (list, tuple)) else [ms])]


def ball_eye(c, r, d, iris, n=12, slit=False):
    """An eyeball that looks in direction d: (solids, flats) for comic()."""
    c, d = V(c), tk.unit(V(d)); return [(ball(c, r, n, 8), CREAM)], facing([disc_(0, 0, r * 0.62, INK, 0, n), disc_(0, 0, r * 0.54, iris, -0.03 * r, n), disc_(0, 0, r * 0.28, INK, -0.06 * r, 8) if not slit else flat([(0, -r * 0.5), (r * 0.15, 0), (0, r * 0.5), (-r * 0.15, 0)], INK, -0.06 * r), disc_(-r * 0.22, r * 0.24, r * 0.13, "#ffffff", -0.09 * r, 6)], c + d * r * 0.90, d)


def cutout(solids, flats=(), w=0.8, soft=True, light=(-0.45, 0.70, -0.62), **k):
    """A character cut from paper that stands still."""
    printed(GLOW, comic(solids, flats, w, light)[1], soft=soft, **k)


# =============================================================================================== 1. the counter under the lamp
def counter():
    # The lamp: an enamel dome on an arm. From below it has eyes and a mouth full of teeth, and its breath is warm.
    c = V(-8, 140, 40); dome = [(74, 0), (73, 8), (64, 30), (46, 48), (24, 58), (10, 62), (9, 74)]
    body(mf.lathe(dome, 28).move(*c), "#22b585", 1.8); sh = mf.lathe(dome[:-2], 28).flip().scale(0.975, 0.95, 0.975).gradient((1.0, 0.70, 0.30), (1.25, 1.08, 0.72)); t.add(PAINT, sh.move(*c), bake=False)
    t.add(GLOW, mf.sphere(15, 12).move(c[0], c[1] + 14, c[2]), tint="#ffe2a0"); a = np.arange(26) * 2 * math.pi / 26; so, fl = [], []
    so += [(cone_(c + V(73.5 * math.sin(q), 5, 73.5 * math.cos(q)), c + V(71 * math.sin(q), -17 if k % 2 else -11, 71 * math.cos(q)), 8.6, 4), CREAM) for k, q in enumerate(a)]
    for sx in (-1, 1):
        s_, f_ = ball_eye(c + V(sx * 27, 37, -52), 19, (-sx * 0.10, -0.42, -1), (PINK, YELLOW)[sx > 0]); so += s_; fl += f_
        fl += facing(flat([(-22, 5), (22, 15), (22, 24), (-22, 12)] if sx < 0 else [(-22, 15), (22, 5), (22, 12), (-22, 24)], INK), c + V(sx * 27, 45, -71), (0, -0.35, -1))
    cutout(so, fl, 1.4)
    body(mf.tube(mf.catmull_rom([(-128, 4, 66), (-134, 110, 66), (-112, 200, 58), (-60, 236, 46), (-8, 204, 40)], 5), 4.6, 8), YELLOW, 1.2); body(mf.lathe([(48, 0), (47, 6), (38, 11), (9, 15), (8, 22)], 26, cap_ends=False).move(-128, 0, 66), "#22b585", 1.4)
    x = np.linspace(-64, 64, 9); printed(STRIP, ribbon("checker", np.c_[x, 0 * x + 0.8, 0 * x + 8], np.c_[x, 0 * x + 0.8, 0 * x - 8], x, (0, 1, 0)), tint=0.95)      # the finish: a strip of checkered paper tape


# =============================================================================================== 2. the canyon
KINDS = ["bolt_eye", "mouth", "horns", "moon", "spider", "cyclops", "coil", "cat", "punk", "heart", "spooks", "wings"]


def canyon():
    a, b = S("canyon") + 4, S("canyon_end") - 2; rng = np.random.default_rng(12); n = 0
    # Walls of records on display: every sleeve stands half open to the lane, so you read its cover before you pass it.
    for side in (-1, 1):
        s = a + (52 if side > 0 else 34)
        while s < b + 18:
            bend = float(t.right(s) @ (t.fwd(s + 12) - t.fwd(s - 12))) * side; q = 58.0 if bend > 0.02 else 66.0; w = 62.0 if bend > 0.02 else 72.0; lat = 20.8 + rng.uniform(0, 1.6); y0 = 0.0; h = w; base = t.at(s - 20)[1]
            for g in t.gate_s():
                lat = max(lat, 22.0) if abs(g - s) < 8 else lat
            rows = 2 if base < 48 else 3; q += rng.uniform(-3, 3); c, sn = math.cos(math.radians(q)), math.sin(math.radians(q))
            for j in range(rows):
                f = lambda m, j=j: stand(m.move(0, y0 + j * (h + 3.0), 0), s, side * (lat + w / 2 * c), 0, turn=side * q, ahead=-w / 2 * sn)  # noqa: E731
                sleeve(KINDS[(n * 5 + j * 3 + (side > 0) * 2) % len(KINDS)], w, f, [PINK, YELLOW, TEAL, RED, COBALT, ORANGE][(n + j) % 6], KINDS[(n * 7 + j * 5 + 4) % len(KINDS)], line=1.0)
            if n % 3 == 1:                                                 # a record peeks out of its sleeve
                f = lambda m: stand(m.move(4, y0 + rows * (h + 3) - 2, 2.6), s, side * (lat + w / 2 * c), 0, turn=side * q, ahead=-w / 2 * sn)  # noqa: E731
                t.add(VINYL, f(polar_disc(28, 3, 26, 0.9)), tint=1.2); outline(f(solid(zcyl(28, -0.45, 0.45, 26))), 1.1); t.add(PIC, [f(pdisc("label", 12.5, 20, z=-0.7)), f(pdisc("label", 12.5, 20, z=-0.7).rotate(0, 180, 0))])
            s += 37.0; n += 1
    # Crate boards along the foot of both walls.
    q = np.arange(a - 6, b + 6, 14.0)
    for side in (-1, 1):
        p = t.off(q, side * 22.6, 0); p[:, 1] = 0; body(solid(mf.sweep([(-1.6, 0), (1.6, 0), (1.6, 13), (-1.6, 13)], p, True, True, smooth=False)), 1.1, 0.8, WOOD)
    corridor(a, b, 18.2)
    # The pink one, first time: at the mouth, in the lamp light. Its neighbor has teeth.
    sleeve("pinkface", 150, lambda m: moved(m, 104, 0, 146, ry=5, rx=6), PINK, "pinkface", 2.2); sleeve("mouth", 140, lambda m: moved(m, -104, 0, 172, ry=-7, rx=6), TEAL, "mouth", 2.2)


def polar_disc(r, hole, seg=48, thick=1.6):
    """A record in the xy plane with its print running round it (for VINYL: tile 120, v across the grooves)."""
    m = zring([(hole, -thick / 2), (r, -thick / 2), (r, thick / 2), (hole, thick / 2)], seg); rho = np.hypot(m.P[:, 0], m.P[:, 1]); up = np.abs(m.N[:, 2]) > 0.5
    m.UV[:, 0] = m.UV[:, 0] / np.maximum(rho.max(), 1) / (2 * math.pi) * 120 * max(1, round(2 * math.pi * r / 240)); m.UV[up, 1] = rho[up]; return m


# =============================================================================================== 3. the cassette and the room behind it
CX, CZ = 75.0, 0.0


def cassette():
    z0 = float(t.at(S("cassette") + 46)[2]); hubs = [ngon(x, 0, 18.2, 30) for x in (-75, 75)]; W2, Y0, Y1, D = 178.0, -HUB_Y, 108.0, 46.0
    rim = [(-W2 + 8, Y0), (W2 - 8, Y0), (W2, Y0 + 8), (W2, Y1 - 10), (W2 - 10, Y1), (-W2 + 10, Y1), (-W2, Y1 - 10), (-W2, Y0 + 8)]; P = lambda m: moved(m, CX, HUB_Y, z0)  # noqa: E731
    t.add(PAINT, P(mf.extrude_xy(rim, 5, hubs, z0=0)), tint="#5a35c8"); t.add(PAINT, P(mf.extrude_xy(rim, 5, hubs, z0=D - 5)), tint="#5a35c8"); t.add(PAINT, P(mf.extrude_xy(rim, D - 10, z0=5, caps=False)), tint="#3f2496"); rimline(rim, D, 0, 12, 3.0, P)
    # The label is a face: the two hubs are its eyes, and the thick foot of the cassette is its grin.
    lab = rrect(318, 138, 9, 4, 0, 20); printed(BIG, P(dress(flat(lab, 1.0, -1.0, [ngon(-75, 0, 18.4, 30), ngon(75, 0, 18.4, 30)]), "tape", (-159, -49, 159, 89))), soft=False); printed(PAINT, P(flat(grown(lab, 3.0), INK, -0.4, [ngon(-75, 0, 18.4, 30), ngon(75, 0, 18.4, 30)])))
    foot = [(-118, Y0), (118, Y0), (106, -56), (-106, -56)]; body(P(mf.extrude_xy(foot, 6, z0=-6)), "#4a2ab0", 2.0); printed(BIG, P(dress(flat([(-110, Y0 + 5), (110, Y0 + 5), (100, -61), (-100, -61)], 1.0, -7.2), "grin", (-116, Y0 + 2, 116, -58))))
    for x, y in ((-162, 94), (162, 94), (-162, -106), (162, -106)):
        printed(PIC, P(pdisc("screw", 9.0, 16, z=-1.4).move(x, y, 0)))
    for x, r in ((-75, 66), (75, 41)):                                       # the reels, seen through the hubs and from the machine room
        printed(STRIP, P(hoop("wound", 27, 6, D - 6, 30, 4, out=False).move(x, 0, 0)))
    # A bright collar on the far side: from the machine room the way out is the lightest thing there is.
    for x, col in ((-75, "#ff4a6a"), (75, YELLOW)):
        printed(GLOW, P(mirror(band(0, 0, 18.2, 21.0, col, 0, 360, 36)).move(x, 0, D + 1.4)))
        q = np.linspace(0, 2 * math.pi, 41); ci = np.stack([np.cos(q), np.sin(q)], 1); printed(STRIP, P(ribbon("danger", np.c_[ci * 21.0, 0 * q], np.c_[ci * 31.0, 0 * q], q * 26, (0, 0, 1)).move(x, 0, D + 1.0))); printed(PAINT, P(mirror(band(0, 0, 30.6, 33.0, INK, 0, 360, 40)).move(x, 0, D + 0.8)))
    # Hubs turn a tooth on every beat. The deck's spindle stands in the middle with three fins and an eye.
    for k, (s, x, sg) in enumerate(((S("cassette") + 69, -75, 1), (t.length, 75, -1))):
        s = s if k == 0 else S("back_in") + float(t.at(S("back_in"))[2]) - z0 - D / 2; p = (CX + x, HUB_Y, z0); fw = 1 if k == 0 else -1
        teeth = [(zring([(17.4, -1.5), (23.5, -1.5), (23.5, 0.5), (17.4, 0.5)], 30), CREAM)] + [(moved(cbox(4.2, 4.6, D - 2), 15.9 * math.sin(math.radians(q)), 15.9 * math.cos(math.radians(q)), D / 2, rz=-q), CREAM) for q in range(0, 360, 60)]
        t.mover(t.part([comic(teeth, (), 0.45)], "turn", pivot=p, world=True, a1=30 * sg))
        fins = [(moved(cbox(1.9, 11.4, 7), 6.2 * math.sin(math.radians(q)), 6.2 * math.cos(math.radians(q)), 0, rz=-q), YELLOW) for q in (0, 120, 240)]; s_, f_ = ball_eye((0, 0, -3.4 * fw), 3.4, (0, 0, -fw), PINK, 10); tips = [(moved(cbox(2.3, 2.6, 7.6), 10.8 * math.sin(math.radians(q)), 10.8 * math.cos(math.radians(q)), 0, rz=-q), RED) for q in (0, 120, 240)]
        t.hazard("SPINDLE", s, t.part([comic(fins + tips + s_, f_, 0.5, (-0.45, 0.70, -0.62 * fw))], "spin", pivot=(CX + x, HUB_Y, z0 + D / 2), world=True, a1=sg * (22.5 if k == 0 else 30), shapes=[tk.capsule((0, 0, 0), (11.6 * math.sin(math.radians(q)), 11.6 * math.cos(math.radians(q)), 0), 1.0) for q in (0, 120, 240)] + [tk.capsule((0, 0, -4), (0, 0, 4), 2.3)]), sound="hz_reel", reach=4)
    t.wall(S("cassette") + 44, S("cassette") + 94, r=13.4); t.wall(S("back_in") + 0, S("back_in") + 46, r=13.4)
    machine(z0 + D)
    t.lamp((CX - 90, 26, z0 - 74), "#ffb050", level=1.0, at=70, reach=250); t.lamp((CX + 130, 30, z0 - 60), "#ff6aa0", level=0.7, at=60, reach=220)


def mirror(m):
    """Flat art that faces the other way (+z)."""
    m.I = m.I[:, ::-1].copy(); m.N = -m.N; return m


def gear(r, n, thick=4.0, hole=0.0):
    """A toothed wheel around its middle, axis z."""
    o = []
    for k in range(n):
        for u, q in ((-0.34, r), (-0.20, r + 4.6), (0.20, r + 4.6), (0.34, r)):
            a = (k + u) * 2 * math.pi / n; o.append((q * math.sin(a), q * math.cos(a)))
    return solid(mf.extrude_xy(o, thick, [ngon(0, 0, hole, 18)] if hole else [], z0=-thick / 2))


def machine(z):
    a, b = S("behind") - 14, S("back_in") + 2; x0, x1, y0, y1, z1 = -58.0, 208.0, 52.0, 196.0, z + 132; c = V(CX, HUB_Y, z + 14)
    # The room: one print of pipes and wheels that grin, darker into the corners.
    def wall_(p, du, dv, nu, nv, n):
        q = screen(p, du, dv, nu, nv, n); m = tk.unit(V(n)); e = np.abs(q.P - q.P.mean(0)) / np.maximum(np.ptp(q.P, 0) / 2, 1); e = e[:, np.abs(m) < 0.5].max(1); q.C[:, :3] *= np.float32(1.12 - 0.42 * e[:, None] ** 3); printed(WORKS, q, soft=False)
    wall_((x0, y0, z), (0, 0, z1 - z), (0, y1 - y0, 0), 3, 3, (1, 0, 0)); wall_((x1, y0, z), (0, 0, z1 - z), (0, y1 - y0, 0), 3, 3, (-1, 0, 0)); wall_((x0, y0, z1), (x1 - x0, 0, 0), (0, y1 - y0, 0), 5, 3, (0, 0, -1)); wall_((x0, y0, z), (x1 - x0, 0, 0), (0, 0, z1 - z), 5, 3, (0, 1, 0)); wall_((x0, y1, z), (x1 - x0, 0, 0), (0, 0, z1 - z), 5, 3, (0, -1, 0))
    t.add(PAINT, [slab(x0 - 4, x0 - 0.6, y0, y1, z, z1), slab(x1 + 0.6, x1 + 4, y0, y1, z, z1), slab(x0 - 4, x1 + 4, y0, y1, z1 + 0.5, z1 + 4), slab(x0 - 4, x1 + 4, y1 + 0.5, y1 + 4, z, z1 + 4)], tint="#3f2496", soft=True)
    # The flywheel you race round: tape wound on it, shining, and a belt of eyes that follows you.
    dr = [upright(hoop("wound", 36, y, y + 14, 34, 4)).move(*c) for y in (-22, 8)] + [upright(hoop("beads", 36.6, -8, 8, 34, 2)).move(*c)]; printed(STRIP, dr, tint=1.05, soft=False); body(mf.cylinder(11, y1 - y0, 16, caps=False).move(c[0], y0, c[2]), YELLOW, 0.8, bake=False)
    for y in (-28, 28):
        g = [(upright(gear(47, 20, 4.4, 40)), (ORANGE, TEAL)[y > 0]), (upright(zring([(11, -2.4), (17, -2.4), (17, 2.4), (11, 2.4)], 18)), YELLOW)] + [(moved(cbox(7, 3, 26), 29 * math.sin(math.radians(q)), 0, 29 * math.cos(math.radians(q)), ry=q), (ORANGE, TEAL)[y > 0]) for q in range(0, 360, 72)]
        t.mover(t.part([comic(g, (), 0.8)], "spin", pivot=c + V(0, y, 0), world=True, axis=(0, 1, 0), a1=12 if y > 0 else -12))
    for x, y, r, col, sg, eyes in ((CX - 86, HUB_Y + 16, 38, YELLOW, 1, PINK), (CX - 18, HUB_Y - 22, 30, "#22c0a8", -1, None), (CX + 44, HUB_Y + 20, 40, PINK, 1, YELLOW), (CX + 108, HUB_Y - 16, 28, ORANGE, -1, None)):
        n = int(r / 3.2); fl = [disc_(0, 0, r * 0.74, INK, -3.6, 22), disc_(0, 0, r * 0.70, tuple(tk.rgb(col) * 0.62), -4.0, 22)]
        if eyes:                                                           # two of them have noticed the race
            fl += peeper(-r * 0.27, r * 0.16, r * 0.20, eyes, -4.5, (0.2, -0.6)) + peeper(r * 0.27, r * 0.16, r * 0.20, eyes, -4.5, (0.2, -0.6)) + bite(0, -r * 0.30, r * 0.92, r * 0.36, -4.5, 6)
        else:
            fl += [flat([(r * 0.70 * math.sin(q - 0.12), r * 0.70 * math.cos(q - 0.12)), (r * 0.70 * math.sin(q + 0.12), r * 0.70 * math.cos(q + 0.12)), (r * 0.2 * math.sin(q + 0.5), r * 0.2 * math.cos(q + 0.5)), (r * 0.2 * math.sin(q - 0.5), r * 0.2 * math.cos(q - 0.5))], col, -4.5) for q in np.arange(5) * 2 * math.pi / 5] + [disc_(0, 0, r * 0.24, INK, -4.9, 14), disc_(0, 0, r * 0.17, CREAM, -5.3, 12)]
        if eyes:                                                           # the wheel turns, the face in it stays where it is
            printed(GLOW, giants.weld(mf.concat(fl)).move(x, y, z1 - 9)); fl = []
        t.mover(t.part([comic([(gear(r - 2, n, 5), col)], fl, 0.9)], "turn", pivot=(x, y, z1 - 9), world=True, a1=sg * 360 / n * 1.0))
    # Two lines of light lead round the bend.
    for v in (-10.5, 10.5):
        t.add(GLOW, t.loft(a, b, [(-17.2, v - 0.45), (-16.5, v - 0.45), (-16.5, v + 0.45), (-17.2, v + 0.45)], step=8), tint=(YELLOW, "#ff4a7a")[v > 0], refine=False)
    for s in np.linspace(a + 20, b - 20, 5):
        printed(GLOW, comic([(t.put(cbox(0.9, 6, 2.2), s, -17.6, 0), "#ffd35a")], (), 0.4)[1]); t.lamp(t.off(s, -11, 0), "#ff8a48", level=1.25, at=30, reach=170)
    t.wall(a, b, r=16.5); t.lamp((CX, y1 - 14, z + 100), "#ffb060", level=1.1, at=60, reach=230); t.lamp((CX - 70, y0 + 16, z + 70), "#ff3a5a", level=1.0, at=50, reach=200); t.lamp((CX + 100, y0 + 16, z + 60), "#ff3a5a", level=0.9, at=50, reach=200)
    # A fist shoots across the lane, high, then low.
    s = S("behind") + 101; rows = []
    for k, v in enumerate((4.2, -4.2)):
        m = [(rod((-26, 0, 0), (-6.5, 0, 0), 2.6, 10), "#dfe4f4"), (rod((-8.4, 0, 0), (-4.4, 0, 0), 4.3, 12), YELLOW), (ball((-0.9, 0, 0), (4.9, 4.7, 4.5), 12, 8), RED), (ball((-1.4, 2.7, -3.4), (3.0, 1.7, 1.9), 8, 5), "#ff6a4a")]
        fl = peeper(-1.9, 0.2, 1.05, YELLOW, -5.0, (0.6, 0), 10) + peeper(1.1, 0.2, 1.05, YELLOW, -4.8, (0.6, 0), 10) + bite(-0.4, -2.3, 4.2, 1.5, -4.6, 4); rows.append(t.part([comic(m, fl, 0.45)], "shoot", s, -15, v, slide=(1, 0, 0), d0=-4, d1=16, period=4, phase=2 * k, shapes=[tk.capsule((-22, 0, 0), (-1, 0, 0), 4.2)]))
        cutout([(t.put(rod((-32, 0, 0), (-21, 0, 0), 7.5, 14), s, -8, v), "#5a6cf0")], (), 0.7, soft=False)
    t.hazard("SOLENOID", s, rows, sound="hz_roller", reach=5)


# =============================================================================================== 4. the tape road
def ripple(s):
    """Height and roll of the tape under the line."""
    u = np.clip((s - TAPE0) / 40, 0, 1); return -14.7 + 1.3 * math.sin(s * 2 * math.pi / 74) * u, 5.0 * math.sin(s * 2 * math.pi / 118 + 1) * u


TAPE0, TAPE1 = S("back_in") + 40, S("landed") + 18


def strip(s, x0, x1, lift=0.0, thick=0.5):
    v, roll = ripple(s); c, q = math.cos(math.radians(roll)), math.sin(math.radians(roll)); g = np.clip((s - TAPE0) / 46, 0, 1); k = 0.34 + 0.66 * g * g * (3 - 2 * g); e = np.clip((TAPE1 - s) / 22, 0, 1)
    f = lambda x, y: (x * k * c - y * q, v + x * k * q + y * c + 0.0045 * (x * k) ** 2 - 2.0 * (1 - e))  # noqa: E731
    return [f(x0, lift - thick), f(0.5 * (x0 + x1), lift - thick), f(x1, lift - thick), f(x1, lift), f(0.5 * (x0 + x1), lift), f(x0, lift)]


def road():
    """The tape: arrows, a sawtooth edge, and shine that runs along it. Dark on the back."""
    n = int(round((TAPE1 - TAPE0) / 6)) + 1; q = np.linspace(TAPE0, TAPE1, n); X = np.linspace(-13.5, 13.5, 5); v0, v1 = art.band("road"); P = np.array([[t.off(s, *strip(s, x, x)[5]) for x in X] for s in q]); D = np.array([[t.off(s, *strip(s, x, x)[0]) for x in (X[0], X[2], X[4])] for s in q])
    k = P.shape[1]; UV = np.stack([np.repeat(((q - TAPE0) / 54.0 * PM)[:, None], k, 1), np.repeat((v0 + (X + 13.5) / 27.0 * (v1 - v0))[None], n, 0)], 2)
    def grid(A, uv, up):
        m, j = A.shape[:2]; a = (np.arange(m - 1)[:, None] * j + np.arange(j - 1)[None]).reshape(-1); r = mf.Mesh(A.reshape(-1, 3), np.concatenate([np.stack([a, a + j, a + 1], 1), np.stack([a + 1, a + j, a + j + 1], 1)]), None, uv.reshape(-1, 2)); f = r.P[r.I]
        if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 1].sum() > 0) != up:
            r.flip()
        r.recompute_normals(); return r
    printed(STRIP, grid(P, UV, True), tint=1.0, soft=False); printed(PAINT, grid(D, np.zeros(D.shape[:2] + (2,)), False), tint="#4a2030", soft=False)
    for x in (-13.5, 13.5):                                                 # the ink line along both edges
        e = np.array([[t.off(s, *strip(s, x * z_, x * z_, 0.05)[5]) for z_ in (0.995, 1.05)] for s in q]); printed(PAINT, grid(e, np.zeros(e.shape[:2] + (2,)), True), tint=INK)


def tape():
    road()
    # Pinch rollers clap from the left, then from the right. They hate each other.
    s = S("run") + 40; parts = []
    for sg, dz, ph in ((-1, -9, 0), (1, 9, 2)):
        col = (ORANGE, "#22c0a8")[sg > 0]; m = [(mf.cylinder(8, 30, 16).move(0, -15, 0), col), (mf.cylinder(3, 46, 10).move(0, -23, 0), "#dfe4f4"), (mf.cylinder(8.5, 3.0, 16).move(0, 15, 0), YELLOW), (mf.cylinder(8.5, 3.0, 16).move(0, -18, 0), YELLOW)]
        fl = peeper(-3.3, 5.6, 2.7, PINK, -8.3, (-0.5 * sg * -1, -0.2)) + peeper(3.3, 5.6, 2.7, PINK, -8.3, (0.5 * sg, -0.2)) + [flat([(-7.0, 11.6), (-0.6, 7.9), (-0.6, 6.2), (-7.0, 9.4)], INK, -8.9), flat([(7.0, 11.6), (0.6, 7.9), (0.6, 6.2), (7.0, 9.4)], INK, -8.9)] + bite(0, -5.0, 11.5, 7.5, -8.3, 5, bend=-1.2)
        parts.append(t.part([comic(m, bent(fl, 8.2), 0.5)], "pump", s + dz, sg * 14, 2, slide=(sg, 0, 0), d0=14, d1=-6.4, period=4, phase=ph, shapes=[tk.capsule((0, -13, 0), (0, 13, 0), 8)]))
    t.hazard("PINCH ROLLER", s, parts, sound="hz_roller", reach=17)
    # A razor blade on an arm, and it smiles: the splicer.
    s = S("turn") - 22; bl = [(x * 0.74, y) for x, y in [(-9, 0), (9, 0), (9, 3.4), (7.4, 3.4), (7.4, 7.2), (9, 7.2), (9, 10.6), (-9, 10.6), (-9, 7.2), (-7.4, 7.2), (-7.4, 3.4), (-9, 3.4)]]
    m = [(solid(mf.extrude_xy(bl, 0.9, z0=-0.45)).move(0, -29, 0), "#f4f7ff"), (rod((0, 0, 0), (0, -17, 0), 1.0, 8), YELLOW), (cbox(7, 4.4, 2.6).move(0, -17.2, 0), RED), (zcyl(3.4, -2.5, 2.5, 14), RED)]
    fl = peeper(-2.7, -21.4, 1.35, RED, -0.62, (0.2, -0.3), 10) + peeper(2.7, -21.4, 1.35, RED, -0.62, (-0.2, -0.3), 10) + bite(0, -25.6, 10.2, 3.6, -0.62, 7, bend=0.7) + [flat([(-4.8, -19.0), (-1.0, -20.3), (-1.0, -20.9), (-4.8, -20.0)], INK, -1.2), flat([(4.8, -19.0), (1.0, -20.3), (1.0, -20.9), (4.8, -20.0)], INK, -1.2)]
    t.hazard("SPLICER", s, t.part([comic(m, fl, 0.45)], "swing", s, 0, 18.5, a1=52, period=4, shapes=[tk.box((0, -23.7, 0), (6.7, 5.3, 0.6)), tk.capsule((0, 0, 0), (0, -19, 0), 1.0)]), sound="hz_reel", reach=2)
    for x in (-1, 1):
        cutout([(t.put(rod((x * 38, -70, 0), (x * 15, 20, 0), 2.2, 8), s), YELLOW)], (), 0.6, soft=False)
    # The signal: bright arrows run along the tape at racing speed, so the road itself moves with the song.
    way = np.arange(TAPE0 + 20, TAPE1 - 26, 14.0); P = np.array([t.off(q, 0, ripple(q)[0] + 1.3) for q in way]); total = float(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()); live = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); v = 26.0
    a_ = [(-9, -4), (0, 3), (9, -4), (9, -1), (0, 6), (-9, -1)]
    for k in range(5):
        ar = mf.concat([lay(flat(grown(a_, 1.1), INK)), lay(flat(a_, "#fff2a0" if k % 2 else "#ff6ab0"), 0.35)]); t.mover(t.part([(GLOW, ar)], "path", path=P, world=True, d1=v, phase=total / v * k / 5, period=total / v, window=(0, live / v)))
    singles()
    shelf()
    headphones(S("edge") - 4)


def headphones(s):
    """Somebody left their headphones on the edge of the shelf: spikes, two eyes, and the drop behind them."""
    q = lambda g: t.put(g, s, level=True); a = np.radians(np.linspace(-6, 186, 15)); arc = [(43 * math.cos(u), 12 + 40 * math.sin(u), 0) for u in a]  # noqa: E731
    body(q(solid(mf.sweep([(-7, -1.8), (7, -1.8), (7, 1.8), (-7, 1.8)], arc, True, True, up=(0, 0, 1)))), PINK, 0.8); body(q(solid(mf.sweep([(-5.4, -1.3), (5.4, -1.3), (5.4, 1.3), (-5.4, 1.3)], [(39.0 * math.cos(u), 12 + 36.0 * math.sin(u), 0) for u in a[3:-3]], True, True, up=(0, 0, 1)))), YELLOW, 0.6)
    so = [(q(cone_((44 * math.cos(u), 12 + 41 * math.sin(u), 0), (57 * math.cos(u), 12 + 55 * math.sin(u), 0), 3.6, 5)), CREAM) for u in np.radians(np.linspace(28, 152, 9))]; fl = []
    for x in (-1, 1):
        body(q(mf.concat([rod((x * 33, 2, 0), (x * 44, 2, 0), 20, 20, 15), cbox(3, 26, 9).move(x * 43, 16, 0)])), "#5a35c8", 0.9); body(q(rod((x * 26, 2, 0), (x * 33, 2, 0), 17, 20)), TEAL, 0.6)
        t.add(LIT, q(moved(pdisc(("eyeball", "eyeball2")[x > 0], 14.2, 24), x * 25.8, 2, 0, ry=90 * x)))
        fl += [q(m) for m in peeper(x * 17.5, 41.5, 6.2, (YELLOW, "#40e0d0")[x > 0], -8.2, (-0.2 * x, -0.7), 16)]
    cutout(so, fl, 0.7); c = t.put(cbox(0.1, 0.1, 0.1).move(-40, -18, 0), s, level=True).center(); w = [c + V(6 * math.cos(u * 2.6), -3.0 * u, 6 * math.sin(u * 2.6)) for u in np.linspace(0, 18, 54)]; t.add(PAINT, mf.tube(w, 1.6, 5), tint=PINK, refine=False)
    t.lamp(t.off(s, 0, 30), "#ffb45a", level=1.0, at=34, reach=170)


def singles():
    """A stack of singles stands in the way, and it is hungry. The tape goes round it. The hole goes through it: that is the shortcut."""
    a, b = t.at(S("bulge")), t.at(S("bulge_end")); c = (a + b) / 2; f = tk.unit(V(b[0] - a[0], 0, b[2] - a[2])); ry = math.degrees(math.atan2(f[0], f[2])); cols = [1.35, PINK, YELLOW, 1.2, TEAL, ORANGE, 1.2, PINK, 1.35]
    for k in range(9):
        p = c + f * (-22 + 5.5 * k); q = lambda m: moved(m, p[0], p[1], p[2], ry=ry)  # noqa: E731
        if isinstance(cols[k], float):
            t.add(VINYL, q(polar_disc(50, 14.2, 36, 1.7)), tint=cols[k])
        else:
            t.add(PAINT, q(polar_disc(50, 14.2, 36, 1.7)), tint=cols[k])
        outline(q(zring([(40, -0.9), (50, -0.9), (50, 0.9), (40, 0.9)], 32)), 0.9) if k in (0, 4, 8) else None
        if k in (0, 8):
            t.add(PIC, q(pdisc("single", 25.6, 32, 14.2, -1.2).rotate(0, 0 if k == 0 else 180, 0))); printed(PAINT, q(band(0, 0, 25.4, 27.2, INK, 0, 360, 32, -1.1).rotate(0, 0 if k == 0 else 180, 0)))
    for z in (-24.4, 24.4):
        t.add(GLOW, moved(tk.ring_pipe(15.0, 0.6, 32, 5), *(c + f * z), ry=ry), tint="#ffc229")
    # The yellow three-armed adapter spins in the middle of the hole and keeps an eye on it.
    s_, f_ = ball_eye((0, 0, 0), 3.0, (0, 0, -1), RED, 10); g_ = ball_eye((0, 0, 0), 3.0, (0, 0, 1), RED, 10)[1]
    arm = [(zring([(11.6, -1), (13.8, -1), (13.8, 1), (11.6, 1)], 26), YELLOW)] + [(moved(cbox(2.3, 9.4, 2.0), 7.5 * math.sin(math.radians(q)), 7.5 * math.cos(math.radians(q)), 0, rz=-q), YELLOW) for q in (0, 120, 240)] + s_
    ad = t.part([comic(arm, f_ + g_, 0.4)], "spin", pivot=c, world=True, rot=(0, ry, 0), a1=15, shapes=[tk.capsule((0, 0, 0), (12 * math.sin(math.radians(q)), 12 * math.cos(math.radians(q)), 0), 1.0) for q in (0, 120, 240)])
    hard = [t.part([], "hold", pivot=c + f * z, world=True, rot=(0, ry, 0), shapes=[tk.capsule((22 * math.sin(q), 22 * math.cos(q), 0), (43 * math.sin(q), 43 * math.cos(q), 0), 7) for q in np.arange(10) * 2 * math.pi / 10]) for z in (-18, 0, 18)]
    t.hazard("ADAPTER", (S("bulge") + S("bulge_end")) / 2, [ad] + hard, sound="hz_reel", reach=30, solid=True)
    s = S("bulge") + 42; t.gold(s, 18.6, 0)


def shelf():
    y = 98.0; body(slab(262, 800, y - 14, y, 408, 790), 1.1, 2.0, WOOD); body([slab(262, 276, 0, y - 14, 420, 780), slab(786, 800, 0, y - 14, 420, 780), slab(520, 532, 0, y - 14, 420, 780)], 1.0, 1.4, WOOD)
    q = screen((262, 0, 788), (538, 0, 0), (0, y, 0), 3, 1, (0, 0, -1)); printed(SHELF, q, tint="#8a80c0")
    # Box sets at the corner, just under the tape.
    e = t.at(S("edge")); body(slab(e[0] - 74, e[0] + 66, y, y + 20, e[2] - 54, e[2] + 74), TEAL, 1.0); body(moved(slab(-64, 60, 0, 15, -32, 66), e[0] - 2, y + 20, e[2] + 2, ry=6), YELLOW, 1.0); body(moved(slab(-60, 52, 0, 10, -14, 60), e[0] + 2, y + 35, e[2] + 6, ry=-5), RED, 1.0)
    for name, x0, x1, z0, z1, y0_, y1_, f in (("beads", -74, 66, -54, 74, 4, 16, lambda m: m.move(e[0], y, e[2])), ("checker", -64, 60, -32, 66, 3.5, 11.5, lambda m: moved(m, e[0] - 2, y + 20, e[2] + 2, ry=6)), ("fangs", -60, 52, -14, 60, 1, 9, lambda m: moved(m, e[0] + 2, y + 35, e[2] + 6, ry=-5))):
        for a, b, n in (((x0 - 0.5, z1), (x0 - 0.5, z0), (-1, 0, 0)), ((x0, z0 - 0.5), (x1, z0 - 0.5), (0, 0, -1))):
            ln = math.hypot(b[0] - a[0], b[1] - a[1]); X = np.linspace(a[0], b[0], 2); Z = np.linspace(a[1], b[1], 2); printed(STRIP, f(ribbon(name, np.c_[X, [y0_] * 2, Z], np.c_[X, [y1_] * 2, Z], [0, ln], n)), tint=0.85)
    for x0, y0_, w, h, z in ((e[0] - 74, y + 1, 140, 18, e[2] - 54.4),):    # an eye peers out of the lowest box
        cutout([], peeper(x0 + w * 0.3, y0_ + h / 2, 5.6, PINK, z - 1, (0.3, 0.2)) + peeper(x0 + w * 0.42, y0_ + h / 2, 5.6, PINK, z - 1, (0.3, 0.2)))
    sleeve("pinkface", 170, lambda m: moved(m, 760, y, 560, ry=62, rx=5), PINK, "pinkface", 2.0); sleeve("cat", 120, lambda m: moved(m, 560, y, 640, ry=24, rx=6), YELLOW, False, 1.6); sleeve("spider", 110, lambda m: moved(m, 330, y, 690, ry=-20, rx=6), TEAL, False, 1.6)


# =============================================================================================== 5. the record
def record():
    x, y, z = REC; body(moved(mf.prism(mf.prims.rounded_rect(500, 430, 16, 4), 25, y0=0), x + 40, 0, z), 1.0, 2.4, WOOD); t.add(PAINT, moved(mf.prism(mf.prims.rounded_rect(486, 416, 12, 4), 1.4, y0=0), x + 40, 24.4, z), tint="#17a596")
    r = 178.0; disc = upright(polar_disc(r, 3, 80, 2.4)); disc.C[:, :3] = 1.25; lab = []
    # The label: a sun with one eye and a mouthful of teeth. It goes round and round and looks at everybody.
    lab += [disc_(0, 0, 61, INK, -1.6, 44), disc_(0, 0, 58, PINK, -1.9, 44)] + [flat([(0, 0), (57.5 * math.sin(q - 0.13), 57.5 * math.cos(q - 0.13)), (57.5 * math.sin(q + 0.13), 57.5 * math.cos(q + 0.13))], YELLOW, -2.2) for q in np.arange(12) * 2 * math.pi / 12]
    lab += [flat(grown(_star(45, 33, 14), 2.0), INK, -2.5), flat(_star(45, 33, 14), ORANGE, -2.8), disc_(0, 0, 32.5, INK, -3.1, 32), disc_(0, 0, 30, CREAM, -3.4, 32)] + peeper(0, 9, 12.5, "#22c0b0", -3.7, (0.1, -0.1), 22) + bite(0, -14, 38, 15, -3.7, 7, bend=2.5) + [disc_(0, 0, 3.4, INK, -5.0, 12)]
    # The scratch: a white-hot crack that comes round and round.
    rng = np.random.default_rng(5); pts = np.array([(64 + 9.2 * k, (9 if k % 2 else -9) * (0.4 + 0.6 * math.sin(k * 0.26)) + rng.uniform(-2, 2)) for k in range(13)]); w_ = lambda k: np.concatenate([pts + [0, k], (pts - [0, k])[::-1]])  # noqa: E731
    gash = [flat(w_(5.4), INK, -1.8), flat(w_(2.6), "#e8f0ff", -2.2)]
    for k in range(18):
        a, q = rng.uniform(0, 2 * math.pi), rng.uniform(72, 170); gash.append(disc_(q * math.cos(a), q * math.sin(a), rng.uniform(0.5, 1.3), "#cfd4f4", -1.8, 6, rng.uniform(0.5, 1), rng.uniform(0, 60)))
    rim = upright(zring([(r, -1.4), (r + 2.6, -1.4), (r + 2.6, 0.6), (r, 0.6)], 64)); t.mover(t.part([(VINYL, disc), (GLOW, giants.weld(mf.concat([lay(m) for m in lab + gash] + [tk.tinted(rim, INK)])))], "spin", pivot=(x, y, z), world=True, axis=(0, 1, 0), a1=-6))
    plat = [(upright(zring([(150, -7), (186, -7), (186, -1.6), (150, -1.6)], 64)), "#c8b8f0")]; bead = upright(hoop("beads", 187.0, -8.2, -1.0, 64)); t.mover(t.part([comic(plat, (), 1.0), (STRIP, bead)], "spin", pivot=(x, y, z), world=True, axis=(0, 1, 0), a1=-6)); body(mf.lathe([(3, 0), (3, 7), (2.2, 9), (0.1, 10)], 12).move(x, y, z), CREAM, 0.6)
    for az, al, col in ((8, 0.34, "#a8c0ff"), (188, 0.34, "#a8c0ff")):       # the shine stays put while the record turns
        for q0, q1 in ((-13, 0), (13, 0)):
            u = np.radians([az + q0, az + q1]); P = [(x + ra * math.sin(q), y + 2.6, z + ra * math.cos(q)) for ra in (64, 172) for q in u]; m = mf.Mesh(P, [(0, 1, 3), (0, 3, 2)], [(0, 1, 0)] * 4); m.C[:, 3] = [0, al, 0, al]; t.add(BEAM, tk.tinted(m, col))
    # A little gooseneck lamp on the deck picks out the label. It is a snake with a hat.
    c = V(x + 210, 26, z + 176); body([mf.tube(mf.catmull_rom([c, c + V(2, 70, -4), c + V(-40, 118, -40), c + V(-86, 104, -86)], 5), 3.0, 8), mf.lathe([(13, 0), (12, 4), (5, 7)], 16, cap_ends=True).move(*c)], YELLOW, 0.9); h = c + V(-92, 92, -92); hat = mf.lathe([(13, -14), (12, 0), (7, 10), (0.1, 13)], 18); body(moved(hat, *h, rx=-20, rz=20), RED, 0.9); t.add(PAINT, moved(mf.lathe([(12.6, -14), (11.6, -0.4), (6.8, 9.4), (0.1, 12.4)], 18).flip(), *h, rx=-20, rz=20), tint="#ffd070", bake=False); t.add(GLOW, mf.sphere(6, 10).move(*(h - V(1, 7, 1))), tint="#ffdf9a")
    t.lamp(h - V(6, 20, 6), "#ffb450", level=2.1, at=70, reach=330)
    t.wall(S("landed") + 22, S("off") + 24, y0=-13.8); t.wall(S("off") + 24, S("off") + 52, y0=-13.8, x0=-20)
    # The deck: knobs with a spiral, a badge, a speed slide and four screws.
    def kn(x_, z_, r_, h_, col, face=None):
        body(mf.lathe([(r_, 0), (r_, h_ - 1.5), (r_ - 1.5, h_), (0.1, h_)], 20).move(x + x_, 25.8, z + z_), col, 0.9)
        if face:
            t.add(PIC, lay(pdisc(face, r_ - 1.6, 20)).move(x + x_, 25.8 + h_ + 0.25, z + z_))
    kn(-172, 178, 17, 9, CREAM, "knob"); kn(-128, 186, 9, 6, PINK); kn(252, -170, 12, 12, CREAM, "eyeball"); kn(-178, -176, 13, 7, YELLOW, "knob"); t.lamp((x - 172, 52, z + 172), "#ff4a2a", level=0.9, at=24, reach=120)
    t.add(PIC, lay(card("deckbadge", 62, 62)).move(x + 246, 26.3, z + 176)); body(slab(x + 226, x + 236, 25.8, 26.6, z - 30, z + 108), INK, 0.0); body(slab(x + 216, x + 246, 26, 34, z + 20, z + 36), RED, 0.8); printed(PAINT, [slab(x + 246, x + 254, 25.8, 26.2, z - 27 + 24 * k, z - 24 + 24 * k) for k in range(6)], tint=CREAM)
    for x_, z_ in ((-198, 194), (278, -194), (-198, -194)):
        t.add(PIC, lay(pdisc("screw", 7, 14)).move(x + x_, 26.2, z + z_))
    sleeve("pinkface", 150, lambda m: moved(m, x - 238, 0, z + 150, ry=258, rx=7), PINK, "pinkface", 2.0)
    # The tonearm sweeps across the lane twice a line of the song: a pink snake with one needle for a fang.
    s = S("spindle") - 72; p = t.at(s); piv = V(p[0] + 68, y + 30, z - 152); head = V(p[0] - 3, y + 8, p[2] + 34); d = head - piv; ln = float(np.linalg.norm(d)); f = tk.unit(d); R_ = tk.look_rotation(f, (0, 1, 0)); e = [math.degrees(math.asin(-R_[1, 2])), math.degrees(math.atan2(R_[0, 2], R_[2, 2])), 0]
    way = np.array(mf.catmull_rom([(0, 0, -30), (0, 0, 20), (0, 0, ln * 0.45), (5, 0, ln * 0.68), (0, 0, ln * 0.92)], 6)); cut = np.linspace(0, len(way) - 1, 11).astype(int); m = [(mf.tube(way[i:j + 1], 3.0, 8), PINK if k % 2 == 0 else YELLOW) for k, (i, j) in enumerate(zip(cut[:-1], cut[1:]))]
    q = ln * 0.9 + 10; m += [(zcyl(9, -50, -30, 16), "#5a35c8"), (zcyl(10.4, -44, -36, 16), YELLOW), (ball((0, 0.4, q), (6.0, 4.4, 13), 12, 8), PINK), (ball((0, -3.7, q - 1), (4.6, 1.7, 10), 10, 5), "#ff8ac0"), (cone_((0, -2.6, q + 8.5), (0, -9.8, q + 10.5), 1.7, 5), "#ffffff")]
    fl = []
    for sx in (-1, 1):
        s_, f_ = ball_eye((sx * 3.7, 3.6, q + 6.5), 2.9, (sx * 0.25, 0.05, 1), YELLOW, 10, True); m += s_; fl += f_ + facing(disc_(0, 0, 0.55, INK, 0, 6), (sx * 1.6, 1.2, q + 13.0), (0, 0, 1))
    t.hazard("TONEARM", s - 6, t.part([comic(m, fl, 0.7, (-0.3, 0.75, 0.6))], "swing", pivot=piv, world=True, rot=e, axis=(0, 1, 0), a1=4.4, period=8, shapes=[tk.capsule((0, 0, -30), (0, 0, ln * 0.9), 2.8), tk.box((0, -1.5, ln * 0.9 + 10), (5.5, 4, 12))]), sound="hz_tonearm", reach=42)   # the reach covers every place where the arm can cross the lane
    body(mf.lathe([(24, 0), (24, 6), (15, 9), (13, 30), (6, 33)], 20).move(piv[0], 25, piv[2]), "#5a35c8", 1.0)
    # A cleaning brush on a lever comes down on the way out, and it is in a foul temper.
    s = S("off") + 38; m = [(rod((0, 0, 0), (0, 21, 0), 1.9, 8), YELLOW), (cbox(12.4, 11.6, 7).move(0, 25.8, 0), RED), (zcyl(4, -4, 4, 12), YELLOW)] + [(cone_((x_, 31.4, z_), (x_ * 1.28, 38.6 - abs(x_) * 0.18, z_ * 1.3), 1.9, 4), "#8a5cff") for x_ in (-4.6, -1.5, 1.6, 4.7) for z_ in (-1.7, 1.7)]
    fl = peeper(-2.9, 27.8, 2.0, YELLOW, -3.7, (0.25, -0.3), 12) + peeper(2.9, 27.8, 2.0, YELLOW, -3.7, (-0.25, -0.3), 12) + [flat([(-5.8, 31.0), (-0.5, 28.9), (-0.5, 27.8), (-5.8, 29.5)], INK, -4.2), flat([(5.8, 31.0), (0.5, 28.9), (0.5, 27.8), (5.8, 29.5)], INK, -4.2)] + bite(0, 22.9, 9.6, 3.6, -3.7, 5, bend=-0.6)
    t.hazard("BRUSH", s, t.part([comic(m, fl, 0.5)], "strike", s, -27, 3, a0=8, a1=-88, period=4, phase=1, shapes=[tk.capsule((0, 0, 0), (0, 21, 0), 1.8), tk.box((0, 28, 0), (6, 9.5, 3.5))]), sound="hz_roller", reach=5); cutout([(t.put(mf.cylinder(5, 30, 12).move(0, -30, 0), s, -27, 3), "#5a35c8")], (), 0.6, soft=False)


# =============================================================================================== 6. the amplifier
def aside(ms, x=0.0):
    """Flat art turned to look at the lane from the wall on the right."""
    return [moved(m, x, 0, 0, ry=90) for m in (ms if isinstance(ms, (list, tuple)) else [ms])]


def amp():
    a, b = S("amp"), S("port"); mid = lambda u: a + u  # noqa: E731
    for k, (u, ph) in enumerate(((135, 0), (240, 2))):
        s = mid(u); vu(s, ph, k)
    # The front panel runs along on the right with its knobs and tuning scale; tubes glow on the left against the window.
    s0, s1 = mid(300), S("port") - 262; ln = s1 - s0; m = (s0 + s1) / 2; box_ = slab; q = lambda g: stand(g, m, 0)  # noqa: E731
    H = ln / 2 + 24; p_ = screen((27, 6, -H), (0, 0, 2 * H), (0, 118, 0), 6, 4, (-1, 0, 0)); p_.C[:, :3] *= np.float32(0.62 + 0.38 * p_.P[:, 1:2] / 124); printed(PAINT, q(p_), tint="#ff7432", soft=False); body([q(box_(31, 136, 0, 132, -H - 4, H + 4)), q(box_(23, 136, 124, 133, -H - 4, H + 4)), q(box_(22, 34, 0, 6, -H - 4, H + 4))], 1.0, 1.4, WOOD)
    n = int(round(2 * (H - 12) / 62)); w = 2 * (H - 12) / n
    for k in range(n):                                                     # the tuning scale: bats, bolts, eyes and stars
        c_ = dress(flat(quadp(-w / 2, -9, w / 2, 9), 1.0), "gauge", (-w / 2, -9, w / 2, 9)); printed(BIG, q(aside(c_.move(-(-H + 12 + w * (k + 0.5)), 92, 0), 26.2)[0]))
    printed(PAINT, [q(g) for g in aside([flat(quadp(-H + 9, 80, H - 9, 104), INK)], 26.7)] + [q(g) for g in aside([flat(quadp(-H, 70, H, 73), INK), flat(quadp(-H, 73, H, 76), YELLOW), flat(quadp(-H, 8, H, 11), INK)], 26.6)])
    for k, z in enumerate(np.linspace(-H + 40, H - 40, 4)):                # two of the knobs are eyes, two are only knobs
        r = (21, 13, 13, 23)[k]; big = k % 3 == 0; body(q(rod((27, 42, z), (21, 42, z), r, 22, r * 0.94)), CREAM if not big else YELLOW, 0.9); t.add(LIT if big else PIC, q(aside(pdisc("eyeball2" if k == 3 else "eyeball" if big else "knob", r * 0.93, 24).move(-z, 42, 0), 20.7)[0]))
        fl = [flat(ngon(-z, 42, r + 5, 26), INK, 0)] + [stroke([(-z + (r + 7) * math.sin(u), 42 + (r + 7) * math.cos(u)), (-z + (r + 11.5) * math.sin(u), 42 + (r + 11.5) * math.cos(u))], 1.7, INK) for u in np.radians(np.arange(-135, 136, 27 if big else 45))]
        fl += [flat([(-z - 26, 74), (-z + 24, 64), (-z + 24, 59), (-z - 26, 66)] if k == 0 else [(-z - 24, 64), (-z + 26, 74), (-z + 26, 66), (-z - 24, 59)], INK, -0.4)] if big else []; printed(PAINT, [q(g) for g in aside(fl, 26.5)])
    for g, c in enumerate((-90, 0, 90)):                                    # the level display climbs into the red on the way to the speaker
        fl = [flat(quadp(-c - 21, 13, -c + 21, 67), INK, 0)]
        for j in range(7):
            top = 2 + 3 * g + (1, 3, 0, 2, 3, 1, 2)[j]
            for i in range(10):
                col = "#46f0a0" if i < 5 else "#ffd23a" if i < 8 else "#ff4a3a"; u = -c + 17.4 - 5 * j; fl.append(flat(quadp(u - 4, 16.4 + 4.8 * i, u, 19.8 + 4.8 * i), col if i < top else "#3a2a78", -0.5))
        printed(GLOW, giants.weld(mf.concat([q(m_) for m_ in aside(fl, 26.0)])))
    for k, z in enumerate(np.linspace(-H + 34, H - 20, 5)):
        tube_(m, z, -33 - 6 * (k % 2), 0, k)
    body(q(box_(-60, -22, 0, 16, -H, H)), "#d8402a", 1.0); corridor(s0 - 20, s1 + 14, 20)
    # The cooling fan at the end of the amplifier: three yellow blades, one eye, and a frame with teeth.
    s = S("port") - 156; bl = [(moved(cbox(6.5, 13.5, 1.2), 9.6 * math.sin(math.radians(q_)), 9.6 * math.cos(math.radians(q_)), 0, ry=26, rz=-q_), YELLOW) for q_ in (0, 120, 240)]; s_, f_ = ball_eye((0, 0, -1.0), 4.3, (0, 0, -1), PINK, 12)
    t.hazard("FAN", s, t.part([comic(bl + s_, f_, 0.55)], "spin", s, a1=30, shapes=[tk.capsule((0, 0, 0), (15 * math.sin(math.radians(q_)), 15 * math.cos(math.radians(q_)), 0), 2.2) for q_ in (0, 120, 240)]), sound="hz_wheel", reach=3)
    fr = rrect(50, 50, 6, 4); body(t.put(solid(mf.extrude_xy(fr, 9, [ngon(0, 0, 18.4, 30)])), s), "#5a35c8", 0.0); rimline(fr, 9, -4.5, 3.0, 1.0, lambda m_: t.put(m_, s)); t.add(LIT, t.put(dress(flat(fr, 1.0, -4.9, [ngon(0, 0, 18.4, 30)]), "fan", (-25, -25, 25, 25)), s)); body([t.put(cbox(10, 60, 9).move(x_, -52, 0), s) for x_ in (-16, 16)], "#5a35c8", 0.8)
    t.wall(s - 10, s + 10, r=16.6); t.lamp(t.off(s, 0, 2, -30), "#ff9a4a", level=1.1, at=30, reach=130); t.lamp(t.off(s, 0, 2, 24), "#ff4f8a", level=0.9, at=24, reach=110); sleeve("pinkface", 140, lambda m_: stand(m_, s + 70, -98, 0, turn=-38, rx=6), PINK, "pinkface", 1.8)


def tube_(s, z, x, y, k=0):
    """A glowing amplifier tube, and it is haunted."""
    q = lambda g: stand(g.move(x, y, z), s, 0)  # noqa: E731
    body(q(mf.lathe([(13, 14), (13, 26), (11, 28), (0.1, 28)], 16)), "#2a2060", 0.8); col = ("#ffd98a", "#ffb8d8", "#a8ffe0")[k % 3]; sheet = mf.lathe([(8.2, 0), (8.0, 8), (7.6, 22), (6.0, 30), (3.0, 34.5), (0.1, 36)], 12); low = sheet.P[:, 1] < 1; sheet.P[low, 1] += np.float32(3.6 * (np.round(np.degrees(np.arctan2(sheet.P[low, 2], sheet.P[low, 0])) / 30) % 2))
    fl = [flat(ngon(sx * 3.0, 24, 1.7, 10, 0, 1.6), INK, -7.9) for sx in (-1, 1)] + [flat(ngon(0, 15.5, 2.3, 10, 0, 1.5), INK, -8.2)] + [disc_(sx * 3.0 - 0.4, 25.4, 0.5, "#ffffff", -8.3, 6) for sx in (-1, 1)]
    printed(GLOW, q(moved(comic([(sheet, col)], fl, 0.7)[1], 0, 34, 0, ry=-34, rz=(-6, 5, -4, 7, -5)[k])))
    pane = [(11.5, 28), (13.4, 34), (13.4, 66), (11, 76), (5.5, 83), (1.4, 88)]; g = mf.lathe(pane, 16); warm = mf.lathe([(r_ - 0.3, y_) for r_, y_ in pane], 16).flip(); u = np.clip((warm.P[:, 1:2] - 28) / 56, 0, 1); warm.C[:, :3] = np.float32(tk.rgb("#ffc23a") * (1 - u) + tk.rgb(("#ff5a2a", "#e8307a", "#ff7a1a")[k % 3]) * u); printed(GLOW, q(warm)); outline(q(g), 0.7)      # hot glass: the far side shines, the edge is ink
    printed(GLOW, q(moved(stroke([(-8.6, 40), (-9.4, 66), (-7.2, 74)], 1.4, "#fffbe8", -9.6), 0, 0, 0, ry=-34))); g.C[:, 3] = 0.07; t.add(BEAM, q(tk.tinted(g, "#fff0d0")))
    body(q(mf.sphere(3, 8).move(0, 87, 0)), CREAM, 0.6); p = stand(cbox(0.1, 0.1, 0.1).move(x, y + 50, z), s, 0).center(); t.lamp(p + V(0, 6, 0), "#ff8a3a", level=1.0, at=22, reach=95)


def vu(s, phase, k):
    """A meter you fly through: its dial is a face, you go in at the mouth, and the needle swings across it like a tongue."""
    q = lambda g: t.put(g, s)  # noqa: E731
    outer = rrect(104, 86, 9, 5, 0, 8); inner = [(-22, -23), (22, -23)] + [(27 * math.cos(a), 27 * math.sin(a) - 4) for a in np.radians(np.linspace(-40, 220, 30))]
    body(q(solid(mf.extrude_xy(outer, 12, [rrect(90, 70, 6, 5, 0, 9)], z0=-2))), ("#e8306a", "#18a89a")[k], 0.0); rimline(outer, 12, -2, 5.0, 1.4, q); t.add(PAINT, q(mf.extrude_xy(rrect(91, 71, 6, 5, 0, 9), 2, [inner], z0=3.4)), tint="#5a2038")
    t.add(LIT, q(dress(flat(rrect(90, 70, 6, 5, 0, 9), 1.0, 2.6, [inner]), "meter", (-45.5, -26.5, 45.5, 44.5)))); body(q(cbox(120, 34, 16).move(0, -56 + 4, 4)), "#5a35c8", 1.2)
    for sx in (-1, 1):                                                     # horns on the frame
        body(q(cone_((sx * 40, 49, 4), (sx * 53, 72, 4), 8, 6)), CREAM, 1.0)
    s_, f_ = ball_eye((0, 0, 0), 4.6, (0, 0, -1), YELLOW, 12); nd = [(rod((0, 0, 0), (0, 36, 0), 1.45, 7, 1.0), "#ff3a5a"), (cone_((0, 34, 0), (0, 41.5, 0), 2.6, 5), YELLOW)] + s_
    t.hazard("METER NEEDLE", s, t.part([comic(nd, f_, 0.45)], "swing", s, 0, -20, a1=40, period=4, phase=phase, shapes=[tk.capsule((0, 0, 0), (0, 40, 0), 0.9)]), sound="hz_tonearm", reach=2); t.wall(s - 7, s + 7, x0=-19, x1=19, y0=-15, y1=16)
    t.lamp(t.off(s, 0, 30, -26), "#ffd08a", level=0.8, at=30, reach=130)


# =============================================================================================== 7. the speaker
def speaker():
    z0, z1 = float(t.at(S("port"))[2]) + 14, float(t.at(S("cone"))[2]); y = 50.0; w, top = 84.0, 250.0; back = quadp(-w, 0, w, top); hole = [(0 + 19.5 * math.cos(a), y + 19.5 * math.sin(a)) for a in np.arange(32) * 2 * math.pi / 32]; big = [(46 * math.cos(a), y + 1 + 46 * math.sin(a)) for a in np.arange(40) * 2 * math.pi / 40]
    t.add(WEAVE, mf.extrude_xy(back, 6, [hole], z0=z0), tint="#b47cff"); t.add(WOOD, mf.extrude_xy(back, 7, [big, ngon(0, 158, 30, 26), ngon(-52, 216, 11, 16), ngon(52, 216, 11, 16)], z0=z1 - 7), tint=1.0)
    t.add(WEAVE, [slab(-w - 5, -w, 0, top, z0, z1 + 3), slab(w, w + 5, 0, top, z0, z1 + 3), slab(-w - 5, w + 5, top, top + 5, z0, z1 + 3)], tint="#a06cf0"); rimline(quadp(-w - 5, 0, w + 5, top + 5), z1 + 3 - z0, z0, 4.5, 2.6)
    # Its back is a face, and the port is the mouth.
    so = [(zring([(19.2, z0 - 7), (24.5, z0 - 7), (24.5, z0 + 1), (19.2, z0 + 1)], 32).move(0, y, 0), YELLOW)]; fl = []
    for k, a in enumerate(np.arange(16) * 2 * math.pi / 16):
        u, v = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0); tip = 17.3 if k % 2 else 18.0; o = V(0, y, z0 - 7.4); P3 = [o + u * 24.4 - v * 4.4, o + u * 24.4 + v * 4.4, o + u * tip]; m = _face(mf.Mesh(P3, [(0, 1, 2)], None, None), (0, 0, -1)); fl += [tk.tinted(m, CREAM)]
    so += [(rod((sx * 13, 108, z0 - 12), (sx * 13, 108, z0 - 1), 7, 14), RED if sx > 0 else "#2a2060") for sx in (-1, 1)]; cutout(so, fl, 0.9)
    printed(PAINT, [band(0, y, 24.5, 32, INK, 0, 360, 40, z0 - 0.5), flat(rrect(66, 34, 5, 3, 0, 108), INK, z0 - 0.4), flat(rrect(62, 30, 4, 3, 0, 108), "#ffd65a", z0 - 0.9)])
    for sx in (-1, 1):
        t.add(LIT, pdisc(("eyeball", "eyeball2")[sx > 0], 31, 32, z=z0 - 1.6).move(sx * 42, 172, 0)); printed(PAINT, [disc_(sx * 42, 172, 33.6, INK, z0 - 0.6, 32), flat([(sx * 80, 224), (sx * 6, 192), (sx * 6, 178), (sx * 80, 206)], INK, z0 - 2.6)])
        for j in (0, 3):
            printed(PIC, pdisc("screw", 6, 12, z=z0 - 1.0).move(sx * (w - 9), 12 + 74 * j, 0))
    t.add(PIC, [pdisc("st_ghost", 14, 18, z=z0 - 1.0).move(-60, 30, 0), pdisc("st_cat", 15, 18, z=z0 - 1.0).move(58, 34, 0), pdisc("st_bolt", 13, 18, z=z0 - 1.0).move(60, 118, 0), pdisc("st_moon", 13, 18, z=z0 - 1.0).move(-58, 112, 0)]); t.lamp((0, 150, z0 - 70), "#ff7aa8", level=0.8, at=80, reach=230)
    t.wall(S("port") - 8, S("port") + 40, r=16); t.wall(S("port") + 40, S("cone") - 56, x0=-30, x1=30, y0=-30, y1=34); t.wall(S("cone") - 56, S("cone") + 16, r=14.6)
    # Inside: the same print of pipes as in the machine, and somebody lives here.
    e0, e1 = z0 + 6.5, z1 - 7.5
    for p, du, dv, n_ in (((-w + 0.5, 0, e0), (0, 0, e1 - e0), (0, 200, 0), (1, 0, 0)), ((w - 0.5, 0, e0), (0, 0, e1 - e0), (0, 200, 0), (-1, 0, 0)), ((-w, 0.8, e0), (2 * w, 0, 0), (0, 0, e1 - e0), (0, 1, 0)), ((-w, 0, e1), (2 * w, 0, 0), (0, 200, 0), (0, 0, -1)), ((-w, 200, e0), (2 * w, 0, 0), (0, 0, e1 - e0), (0, -1, 0))):
        g = screen(p, du, dv, 1, 1, n_)
        if n_[2]:                                                          # the front board has its round openings
            g = flat(quadp(-w, 0, w, 200), 1.0, e1, [big, ngon(0, 158, 30, 26)])
        g.C[:, :3] *= np.float32([1.05, 0.80, 0.95]); printed(WORKS, g)
    eyes = []; rng = np.random.default_rng(6)
    for sx in (-1, 1):
        for i, (yy, zz) in enumerate(((104, z0 + 40), (26, z0 + 76), (92, z0 + 104))):
            r_ = 4.6 - 0.6 * i; eyes += facing(peeper(-r_ * 1.2, 0, r_, (YELLOW, PINK, "#40e0d0")[(i + (sx > 0)) % 3], 0, (0, -0.1), 12) + peeper(r_ * 1.2, 0, r_, (YELLOW, PINK, "#40e0d0")[(i + (sx > 0)) % 3], 0, (0, -0.1), 12), (sx * (w - 4), yy, zz), (-sx, 0, -0.75))
        printed(STRIP, hoop("wound", 17, -8, 8, 20, 2).move(sx * 48, 30, z0 + 60)); cutout([(zring([(8, -10), (19, -10), (19, -8), (8, -8)], 20).move(sx * 48, 30, z0 + 60), YELLOW)], (), 0.6); t.add(PAINT, mf.tube(mf.catmull_rom([(sx * 46, 44, z0 + 60), (sx * 40, 92, z0 + 80), (sx * 26, 100, z0 + 110), (sx * 24, 74, z1 - 40)], 5), 1.8, 6), tint=(RED, "#40e0d0")[sx > 0], bake=False, refine=False)
    cutout([], eyes)
    # Basket, cone and the hole the last pilot left in it. The cone kicks on the beat.
    st = [zring([(20, z1 - 44), (25, z1 - 44), (25, z1 - 39), (20, z1 - 39)], 30)] + [rod((23 * math.sin(q), 23 * math.cos(q), z1 - 42), (47 * math.sin(q), 47 * math.cos(q), z1 - 9), 2.0, 6) for q in np.arange(8) * 2 * math.pi / 8 + 0.2]
    cutout([(m.move(0, y, 0), "#ff4a7a" if i == 0 else "#5a6cf0") for i, m in enumerate(st)], (), 0.7, soft=False); n = 44; rng = np.random.default_rng(8); jag = 17.0 + np.where(np.arange(n) % 2 == 0, rng.uniform(0, 1.2, n), rng.uniform(3.5, 9, n)); jag = np.append(jag, jag[0]); a = np.arange(n + 1) * 2 * math.pi / n; hgt = lambda r: -30 + 28 * ((r - 16) / 26) ** 0.85  # noqa: E731
    cone = []
    for u0, u1, col, lift in ((0, 0.10, INK, 0), (0.10, 0.36, "#ffe9b8", 0), (0.36, 0.42, "#c86a2a", 0), (0.42, 0.68, "#ffb040", 0), (0.68, 0.74, "#c86a2a", 0), (0.74, 1, "#ff8a2a", 0)):
        r0, r1 = jag * (1 - u0) + 41.5 * u0, jag * (1 - u1) + 41.5 * u1; P = np.concatenate([np.stack([np.cos(a) * r_, np.sin(a) * r_, hgt(r_)], 1) for r_ in (r0, r1)]); i = np.arange(n); m = _face(mf.Mesh(P, np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)]), None, None), (0, 0, -1)); f = m.copy(); f.I = f.I[:, ::-1].copy(); cone += [tk.tinted(m, col), tk.tinted(f.move(0, 0, 0.35), "#6a3aa0")]
    for k in range(1, n, 2):                                               # flaps of torn paper
        if k % 3 != 1:
            q0, q1, r = a[k - 1], a[k + 1], jag[k]; tip = 17.5 + rng.uniform(0, 3); z = hgt(r); P3 = [(math.cos(q0) * r, math.sin(q0) * r, z), (math.cos(q1) * r, math.sin(q1) * r, z), (math.cos(a[k]) * tip, math.sin(a[k]) * tip, z + rng.uniform(5, 13))]; cone += [tk.tinted(_face(mf.Mesh(P3, [(0, 1, 2)], None, None), (0, 0, -1)), CREAM), tk.tinted(_face(mf.Mesh(P3, [(0, 1, 2)], None, None), (0, 0, 1)).move(0, 0, 0.2), "#6a3aa0")]
    sur = [(zring([(41, -2.5), (43.5, 1.6), (46.2, -2.5), (43.5, -4)], 36), "#3a2a78")]; t.mover(t.part([comic(sur, cone, 0.6)], "pump", pivot=(0, y, z1 - 1), world=True, slide=(0, 0, 1), d0=-2.5, d1=3.5, period=2))
    t.lamp((0, y + 46, z0 + 66), "#ffa040", level=1.0, at=46, reach=170)
    for k, (ax, ay) in enumerate(((-30, 24), (26, 32), (35, -14), (-36, -10), (4, 40))):
        t.add(BEAM, tk.tinted(tk.beam((ax * 0.9, y + ay * 0.9, z1 - 6), (ax * 2.1, y + ay * 1.5 - 10, z0 + 30), 1.6, 8.5, 6, 0.20), "#ffc66a"))
    # The front, which you see from the record: tweeters for eyes, a horn for a nose, and a broken mouth.
    fl = [mirror(band(0, 0, 46, 53, INK, 0, 360, 40)).move(0, y + 1, z1 + 0.6)]
    for x in (-52, 52):
        fl += facing(apart(peeper(0, 0, 17, PINK if x > 0 else YELLOW, 0, (-0.2, -0.1), 18), 0.7), (x, 216, z1 + 1.0), (0, 0, 1)) + facing(flat([(-26, 12 if x > 0 else 24), (26, 24 if x > 0 else 12), (26, 14 if x > 0 else 4), (-26, 4 if x > 0 else 14)], INK), (x, 216, z1 + 5.0), (0, 0, 1))
    so = [(cone_((30 * math.cos(q) * 1.6, y + 1 + 30 * math.sin(q) * 1.6, z1 + 2), (30 * math.cos(q) * 1.16, y + 1 + 30 * math.sin(q) * 1.16, z1 + 7), 6.0, 4), CREAM) for q in np.arange(14) * 2 * math.pi / 14]; cutout(so, fl, 0.9); body(mf.lathe([(9, -26), (12, -14), (30, 0)], 22).flip().rotate(90, 0, 0).move(0, 158, z1), YELLOW, 0.0)
    t.lamp((0, y + 8, z1 + 34), "#ffb85a", level=1.5, at=34, reach=210); t.lamp((0, y, z0 - 26), "#7f9cff", level=0.7, at=30, reach=110)


# =============================================================================================== the cat of the shop
CAT, CAT_EYE = V(560, 0, -590), V(420, 40, 60)


def cat():
    """The cat of the shop: as high as a hill, a mint mohawk, a pin through one ear, and it has seen you. Its tail beats time."""
    k = 3.05; g = giants.Giant(CAT, CAT_EYE, k, light=(-0.55, 0.65, 0.55), line=1.35 if LINES else 0, tones=((0.50, 0.30, 0.50), (0.80, 0.62, 0.70))); fur, dark, milk, pink, mint = (giants.rgb(c) for c in ("#ff8f2e", "#b8441e", "#ffeccc", "#ff4a9a", "#3df0b4")); paper = lambda m, h, bake=None, refine=None, **q: printed(m, h, **q)  # noqa: E731
    bars = lambda c, f: np.where((np.sin(c[:, 1:2] * 0.42 + np.abs(c[:, :1]) * 0.10) > 0.55) & (np.abs(c[:, :1]) > 13), dark, f)  # noqa: E731
    g.solid(ball((0, 36, -14), (33, 42, 32), 14, 9), lambda c: np.where((np.abs(c[:, :1]) < 13) & (c[:, 2:] > 0), milk, bars(c, fur)))
    for q in (-1, 1):
        g.solid(ball((q * 27, 17, -4), (15, 18, 24), 10, 6), lambda c: bars(c, fur)); g.solid(pipe([(q * 12, 50, 8), (q * 13, 24, 20), (q * 12.5, 5, 24)], [9.5, 8, 7.6], 8, 2), lambda c: np.where(c[:, 1:2] < 13, milk, fur)); g.solid(ball((q * 12.5, 5, 29), (9, 5.6, 11), 9, 5), milk)
        for x in (-3.5, 0, 3.5):
            g.bar((q * 12.5 + x, 1.2), (q * 12.5 + x * 0.8, 6.5), 1.0, giants.INK, 41.2)
    # head, cheeks, ears
    g.solid(ball((0, 92, 6), (32, 26, 24), 16, 9), lambda c: np.where((np.abs(c[:, :1]) < 7) & (c[:, 1:2] > 98), dark, fur))
    for q in (-1, 1):
        g.solid(ball((q * 9.5, 80.5, 25), (11.5, 8.5, 9), 10, 6), milk); g.solid(cone_((q * 20, 108, 4), (q * 31, 139, 0), 13, 5), fur if q < 0 else dark); g.sheet([(q * 15, 113), (q * 27, 113), (q * 28.5, 130)], pink, 14.5)
        for j in range(3):
            g.bar((q * 15, 81 - 2.4 * j), (q * 50, 88 - 8 * j), 0.95, milk, 35.5, 0.4)
            g.disc(q * (7 + 4 * (j % 2)), 82 - 2.6 * j, 0.8, giants.INK, 35.0, 6)
        for j in range(2):                                                 # stripes on the cheeks
            g.sheet([(q * 31, 92 - 7 * j), (q * 19, 90 - 7 * j), (q * 31, 88 - 7 * j)], dark, 24.5)
    g.sheet([(27, 127), (24, 118), (30.5, 121), (27, 112), (34, 119)], giants.INK, 15.5)                       # a bite out of the ear
    g.solid(ball((0, 86.5, 33.5), (4.4, 3.0, 3), 8, 5), pink); g.bar((0, 84), (0, 79), 1.1, giants.INK, 35.4); mouth = [(-13, 78), (-7, 74.5), (0, 78.4), (7, 74.5), (13, 78), (9, 70.5), (0, 68), (-9, 70.5)]; g.sheet(mouth, "#7a1034", 34.4, 1.3)
    for x in (-8, 8):
        g.sheet([(x - 1.9, 76), (x + 1.9, 76), (x, 69.5)], "#ffffff", 35.2)
    # eyes: slits that never leave the lane
    for q in (-1, 1):
        eye = [(q * 4, 92), (q * 9, 99.5), (q * 18, 102), (q * 25, 98), (q * 19, 90.5), (q * 10, 88.5)]; g.sheet(eye, "#d8ff3a", 31.0, 1.8, lamp=True); g.sheet([(q * 14.5 - 2, 100.8), (q * 14.5 + 0.8, 95), (q * 14.5 - 2, 89.4), (q * 14.5 - 4.4, 95)], giants.INK, 31.9); g.disc(q * 14.5 + 3.4, 98.2, 1.7, "#ffffff", 32.2, 7, lamp=True); g.bar((q * 2, 95.5), (q * 28, 106.5), 4.4, giants.INK, 32.6, 3.0)
    # mohawk, collar, tag, pin
    for j, (z_, h_) in enumerate(((22, 13), (14, 24), (4, 32), (-7, 34), (-18, 30), (-27, 20))):
        g.solid(cone_((0, 110 - 0.012 * (z_ - 4) ** 2, z_), ((-1) ** j * 3, 114 + h_, z_ - 6), 8.5, 5), mint if j % 2 == 0 else pink)
    a = np.arange(14) * 2 * math.pi / 14; ring = np.stack([25 * np.cos(a), 66 - 4 * np.sin(a), 0 + 23 * np.sin(a)], 1); g.solid(pipe(list(ring) + [ring[0]], [4.4], 6, 1), "#2a2060")
    for p in ring:
        if p[2] > -8:
            n = giants.unit((p - [0, 66, 0]) * [1, 0.2, 1]); g.solid(cone_(p + n * 3, p + n * 12, 3.0, 4), milk, 0.9 if LINES else 0)
    g.disc(0, 51, 9.6, YELLOW, 27, 18, line=1.4); g.disc(0, 51, 2.6, giants.INK, 28, 10)
    for j in range(3):
        u = math.radians(90 + 120 * j); g.bar((3.4 * math.cos(u), 51 + 3.4 * math.sin(u)), (7.6 * math.cos(u), 51 + 7.6 * math.sin(u)), 2.6, giants.INK, 28)
    pin = [(-27, 124), (-36, 116), (-39, 107), (-34, 104), (-29, 112)]; g.sheet([(-24, 126), (-38, 112), (-40, 104), (-35, 101), (-31, 106), (-33, 107), (-35.5, 104.5), (-37, 106), (-35, 111), (-22, 124)], "#dfe8ff", 16.5, 1.0); n = g.done(paper, PAINT, GLOW)
    # The tail swings like a metronome.
    p = CAT + g.M @ V(-34, 8, -26) * k; w = [(0, 0, 0), (-26, 4, 6), (-44, 22, 4), (-46, 46, 0), (-34, 62, 0), (-40, 78, 0)]; way = np.array(mf.catmull_rom([V(q) * k for q in w], 3)); m = []
    for j in range(0, len(way) - 1, 2):
        seg = way[j:min(j + 3, len(way))]; m.append((mf.tube(seg, 7.0 * k * (1 - 0.35 * j / len(way)), 7), "#ff8f2e" if (j // 2) % 2 == 0 else "#b8441e"))
    e = math.degrees(math.atan2(g.M[0, 2], g.M[2, 2])); t.mover(t.part([comic(m, (), 1.35 * k, (-0.45, 0.70, 0.62))], "swing", pivot=p, world=True, rot=(0, e, 0), a1=9, period=2)); print("  the cat: %d triangles" % n)


# =============================================================================================== small things with big shadows
def small():
    rng = np.random.default_rng(77); a = np.linspace(0, 2 * math.pi, 45)
    # Rings of coffee like lakes, stickers, coins.
    for x, z, r in ((98, -70, 48), (300, -60, 56), (158, -430, 50)):
        w = r * (0.09 + 0.05 * np.sin(a * 2 + x) + 0.03 * np.sin(a * 5)); printed(PAINT, lay(_ring_var(r - w / 2, r + w / 2, a, 0)).move(x, 0.8, z), tint="#5a1c1e"); printed(PAINT, [lay(disc_(r * 1.3, r * 0.4, r * 0.09, "#5a1c1e", 0, 12)).move(x, 0.8, z), lay(disc_(r * 1.5, r * 0.52, r * 0.045, "#5a1c1e", 0, 9)).move(x, 0.8, z)])
    for name, x, z, r, turn in (("st_star", -66, -44, 24, 20), ("st_skull", 58, -186, 25, -14), ("st_eye", -56, 92, 21, 30), ("st_bolt", 70, 60, 20, 12), ("st_cat", -120, -110, 28, -20), ("st_heart", 142, -352, 26, 10), ("st_ghost", -70, -262, 27, -25), ("st_moon", 60, -30, 20, 24), ("st_bolt", 210, -40, 34, 0), ("st_skull", 250, -190, 36, 25), ("st_star", 420, -120, 38, -18), ("st_eye", 520, -60, 36, 14), ("st_ghost", 330, -330, 36, 8), ("st_heart", 180, 330, 32, 0), ("st_cat", 460, 330, 34, 0)):
        t.add(PIC, moved(lay(pdisc(name, r, 24)), x, 1.0, z, ry=turn))
    for name, x, z, w, turn in (("spooks", -190, -30, 120, 24), ("coil", 180, -250, 130, -18), ("horns", 460, 0, 0, 0), ("heart", -226, -404, 130, 24), ("bolt_eye", 420, -300, 140, 30), ("spider", 240, 60, 120, -35), ("wings", 170, 200, 110, 12)):
        if w:                                                               # covers left lying on the desk
            t.add(where(name), moved(lay(card(name, w, w)), x, 1.6, z, ry=turn)); body(moved(cbox(w, 1.4, w).move(0, 0.75, 0), x, 0, z, ry=turn), INK, 1.6)
    for x, z, r, col, y in ((74, 68, 19, "#ffb648", 3.2), (-150, -170, 24, "#dfe4f4", 0)):
        body(mf.cylinder(r, 3.2, 26).move(x, y, z), col, 0.8); printed(PAINT, [lay(flat(ngon(0, 0, r - 2.4, 26), INK)).move(x, y + 3.35, z), lay(flat(ngon(0, 0, r - 3.4, 26), col)).move(x, y + 3.5, z), lay(flat(_star(r * 0.55, r * 0.24, 5), INK)).move(x, y + 3.7, z)])
    # A plectrum with one eye leans on a pushpin, and more pins.
    tri = []
    for k in range(3):
        c = math.radians(90 + 120 * k); r0, r1 = (15, 6) if k else (17, 3.6); q = [math.radians(math.degrees(c) + u) for u in np.linspace(-58, 58, 6)]; tri += [(math.cos(c) * r0 + math.cos(u) * r1 * 1.4, -(math.sin(c) * r0 + math.sin(u) * r1 * 1.4)) for u in q]
    pk = lambda m: moved(m, -47, 16, -118, rx=-28, ry=-24)  # noqa: E731
    cutout([(pk(solid(mf.extrude_xy(tri, 1.8))), ORANGE)], [pk(m) for m in peeper(0, 4, 6.4, "#22c0b0", -1.0, (0.2, 0), 14) + bite(0, -6.5, 10, 4, -1.0, 4)], 0.8)
    for x, z, col in ((-40, -98, RED), (46, 118, YELLOW), (-36, 128, "#22c0b0"), (130, -250, PINK), (43, -262, "#5a6cf0"), (360, -200, RED), (300, 20, YELLOW)):
        cutout([(mf.lathe([(8, 0), (8.6, 1.6), (4.2, 4), (3.3, 13), (4.2, 15), (7.4, 17), (7.4, 19), (0.1, 19.6)], 12).move(x, 0, z), col)], (), 0.7)
    # A lost earring: a hoop you could fly through, with a star on it.
    e_ = lambda m: m.rotate(0, 38, 0).move(66, 0, -128)  # noqa: E731
    cutout([(e_(moved(tk.ring_pipe(21, 1.6, 26, 6), 0, 22, 0)), "#ffd166"), (e_(solid(mf.extrude_xy(_star(9, 4, 5), 2.0)).move(0, 6, -2)), PINK)], (), 0.7)
    # A pencil that somebody chewed. It bit back.
    r_ = lambda m: moved(m, -88, 5, -276, ry=7)  # noqa: E731
    cutout([(r_(mf.sweep([(5.6 * math.cos(q), 5.6 * math.sin(q)) for q in np.arange(6) * math.pi / 3], [(0, 0, 0), (0, 0, 150)], True, True, smooth=False)), YELLOW), (r_(rod((0, 0, -11), (0, 0, 1), 6.0, 10)), "#dfe4f4"), (r_(rod((0, 0, -22), (0, 0, -11), 5.6, 10)), PINK), (r_(rod((0, 0, 150), (0, 0, 168), 5.4, 6, 1.6)), "#ffd9a0"), (r_(rod((0, 0, 168), (0, 0, 174), 1.7, 6, 0.1)), INK)], (), 0.8)
    # A fly on its back, legs in the air, crosses for eyes.
    b = [(ball((0, 9, 0), (8.5, 7.5, 12), 10, 6), "#5a6cf0"), (ball((0, 9, 15), (7, 6.5, 6.5), 10, 6), "#3f2496")]
    for sx in (-1, 1):
        for k in range(3):
            z = -4 + 6 * k; b += [(rod((sx * 4, 14, z), (sx * 12, 24 + 2 * k, z + 3 * (k - 1)), 0.9, 4), "#3f2496"), (rod((sx * 12, 24 + 2 * k, z + 3 * (k - 1)), (sx * 7, 33, z + 5 * (k - 1)), 0.7, 4), "#3f2496")]
    b += [(ball((sx * 4.6, 10, 18.5), 3.8, 8, 5), RED) for sx in (-1, 1)]; fly = lambda m: moved(m, -58, 0, -214, ry=-50)  # noqa: E731
    cutout([(fly(m), c) for m, c in b], (), 0.6)
    for sx in (-1, 1):
        w_ = ngon(0, 0, 9, 14, 0, 2.2); y_ = 0.8 + 0.9 * (sx > 0); veins = [flat([(-0.5, -17), (0.5, -17), (q + 0.35, 13), (q - 0.35, 13)], INK) for q in (-4.5, 0, 4.5)]
        printed(PAINT, [moved(lay(m).move(0, y_ + 0.25 * k, -8), -58, 0, -214, ry=-50 + sx * 38) for k, m in enumerate([flat(grown(w_, 1.0), INK), flat(w_, "#a9c4ff")] + veins)])
    # The cable from the amplifier to the speaker, and a jack plug.
    c = mf.catmull_rom([(96, 4, -330), (150, 4, -300), (190, 4, -352), (120, 4, -420), (112, 30, -450), (84, 44, -440)], 5); body(mf.tube(c, 4.6, 7), "#22c0b0", 0.9); c = mf.catmull_rom([(-120, 3.6, -300), (-200, 3.6, -240), (-170, 3.6, -120), (-250, 3.6, -40), (-346, 3.6, 40), (-360, -60, 60)], 5); body(mf.tube(c, 4.0, 7), PINK, 0.9)
    # A moth goes round the lamp: two poses that swap on every quarter beat.
    path = [(-8 + 104 * math.sin(q) + 14 * math.sin(3 * q), 122 + 24 * math.sin(2 * q + 1), 40 + 96 * math.cos(q)) for q in np.arange(26) * 2 * math.pi / 26]
    for k, (lift, win) in enumerate(((9, (0, 0.25)), (-6, (0.25, 0.5)))):
        m = [tk.tinted(ball((0, 0, 0), (2.0, 2.0, 5.4), 7, 5), "#7a4ad8")]
        for sx in (-1, 1):
            for top in (0, 1):
                flip = (sx > 0) != bool(top); w_ = mf.Mesh([(0, 0.4, 3.5), (sx * 13, lift, 6), (sx * 11, lift * 0.8, -4), (0, 0.4, -4)], [(0, 1, 2), (0, 2, 3)] if flip else [(0, 2, 1), (0, 3, 2)]); big = mf.Mesh([(0, 0.3, 4.2), (sx * 14.4, lift + 0.2, 7.2), (sx * 12.2, lift * 0.85, -5.2), (0, 0.3, -5)], [(0, 1, 2), (0, 2, 3)] if flip else [(0, 2, 1), (0, 3, 2)]); m += [tk.tinted(w_.move(0, 0.35 if top == 0 else -0.5, 0), "#fff0c0"), tk.tinted(big.move(0, -0.08 * top, 0), INK)]
        t.mover(t.part([(GLOW, mf.concat(m))], "path", path=path, world=True, d1=17, period=0.5, window=win))
    # Dust in the light: it whips past close to the line.
    motes = []; o = ball((0, 0, 0), 0.62, 3, 2)
    for s in np.concatenate([rng.uniform(-300, 150, 150), rng.uniform(150, L - 300, 330)]):
        q_, r__ = rng.uniform(0, 2 * math.pi), rng.uniform(4.5, 17) if rng.random() < 0.6 else rng.uniform(17, 40); p_ = t.off(s % L, math.cos(q_) * r__, abs(math.sin(q_)) * r__ - 6)
        if S("cassette") < s < S("back_in") + 30 or S("port") - 170 < s < S("cone") + 10 or p_[1] < 2:
            continue
        motes.append(tk.tinted(moved(o, *p_, rx=rng.uniform(0, 90), ry=rng.uniform(0, 90), scale=rng.uniform(0.12, 0.30)), "#ffc870" if s < 170 else "#c8d8ff"))
    t.add(GLOW, motes, soft=True, vis=130)


def _ring_var(r0, r1, a, z):
    c = np.stack([np.cos(a), np.sin(a)], 1); P = np.concatenate([c * r0[:, None], c * r1[:, None]]); n = len(a); i = np.arange(n - 1); return _face(mf.Mesh(np.c_[P, np.full(len(P), float(z))], np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]), None, P), (0, 0, -1))


BULB = ["#ffb347", "#ff4f9a", "#ffd76a", "#58e0ff"]


def bulbs(w, at, drop, r, g):
    """Party lights on a wire: every bulb has an ink cap."""
    for u in at:
        x = w[u] - V(0, drop, 0); t.add(GLOW, ball(x, (r, r * 1.25, r), 7, 5), tint=BULB[g % 4], refine=False, soft=True); printed(PAINT, ball(x + V(0, r * 1.25, 0), (r * 0.62, r * 0.55, r * 0.62), 6, 4), tint=INK); g += 1
    return g


def string_lights():
    """Party lights zigzag over the canyon: one bulb whips past every few meters, and they are what lights the covers."""
    a, b = S("canyon") + 26, S("canyon_end") - 6; n = 15; k = np.linspace(a, b, n); pins = [t.off(s, (-19.5 if i % 2 else 19.5), 0) + V(0, 21, 0) for i, s in enumerate(k)]; wire = []; g = 0
    for p, q in zip(pins[:-1], pins[1:]):
        w = [p * (1 - u) + q * u - V(0, 5.0 * 4 * u * (1 - u), 0) for u in np.linspace(0, 1, 7)]; wire.append(mf.tube(w, 0.34, 4, caps=False)); g = bulbs(w, (1, 3, 5), 3.2, 1.7, g); t.lamp(w[3] - V(0, 9, 0), ["#ffb457", "#ff7a9a", "#ffc868"][g // 3 % 3], level=1.25, at=20, reach=115)
    printed(PAINT, wire, tint=INK)


def matches():
    """Matches stuck in the shelf carry the party lights on along the tape. They have been lit before, and they did not like it."""
    k = np.linspace(S("run") + 68, S("bulge_end") + 8, 8); tops, g, so, fl = [], 0, [], []
    for i, s in enumerate(k):
        p = t.off(s, -22, 0); top = p[1] + 24; t.add(PAINT, slab(p[0] - 1.8, p[0] + 1.8, 98, top, p[2] - 1.8, p[2] + 1.8), tint="#ffe0a8"); outline(slab(p[0] - 1.8, p[0] + 1.8, 98, top, p[2] - 1.8, p[2] + 1.8), 0.6); c = V(p[0], top + 3.4, p[2]); so.append((ball(c, (5.4, 6.8, 5.4), 10, 7), (RED, "#ff4f9a")[i % 2])); d = tk.unit(t.at(s - 60) - c); tops.append(V(p[0], top - 5, p[2]))
        fl += facing(peeper(-2.1, 1.0, 1.7, YELLOW, 0, (0, -0.2), 10) + peeper(2.1, 1.0, 1.7, YELLOW, 0, (0, -0.2), 10) + [disc_(0, -3.0, 1.5, INK, -0.2, 9, 1.2)], c + d * 5.5, d)
    cutout(so, fl, 0.7, soft=False)
    for p, q in zip(tops[:-1], tops[1:]):
        w = [p * (1 - u) + q * u - V(0, 22 * u * (1 - u), 0) for u in np.linspace(0, 1, 9)]; printed(PAINT, mf.tube(w, 0.34, 4, caps=False), tint=INK); g = bulbs(w, (1, 3, 5, 7), 2.4, 1.8, g); t.lamp(w[4] - V(0, 7, 0), ("#ffb050", "#ff8a9a")[g // 4 % 2], level=1.0, at=26, reach=130)
    a, b = t.at(S("bulge")), t.at(S("bulge_end")); t.lamp((a * 0.8 + b * 0.2) + V(0, 26, 0), "#ffbe60", level=1.0, at=36, reach=150)


def neon():
    """The sign in the window beside the cat: a record, a needle and a spark. No words."""
    z = WZ + 22; c = V(790, 430, z)
    for m, col in ((moved(tk.ring_pipe(84, 5.0, 40, 6), *c), PINK), (moved(tk.ring_pipe(56, 3.2, 34, 5), *c), PINK), (moved(tk.ring_pipe(24, 4.2, 24, 5), *c), "#ffd23a"), (mf.tube(mf.catmull_rom([c + V(112, 96, 0), c + V(108, 40, 0), c + V(76, -14, 0), c + V(40, -34, 0)], 5), 5.0, 6), "#28e6ff")):
        t.add(GLOW, m, tint=col, refine=False); outline(m, 3.4)
    t.lamp(c + V(-60, -80, 80), "#ff4f9a", level=0.75, at=110, reach=620)


# =============================================================================================== toys, rings, small things
def rings():
    n = 12; teeth = [moved(cbox(3.6, 2.2, 2.0), 17.4 * math.sin(q), 17.4 * math.cos(q), 0, rz=-math.degrees(q)) for q in np.arange(n) * 2 * math.pi / n]; rim = zring([(15.5, -0.9), (16.7, -0.9), (16.7, 0.9), (15.5, 0.9)], 36); glow = [tk.tinted(zring([(15.05, -0.5), (15.5, -0.5), (15.5, 0.5), (15.05, 0.5)], 36), "#22f0ff")]
    if LINES:                                                               # teeth and rim share one ink line
        glow += [ink(m, 0.42) for m in teeth] + [ink(zring([(15.6, -0.9), (16.7, -0.9), (16.7, 0.9), (15.6, 0.9)], 36), 0.42)]
    t.ring_art([(PAINT, mf.concat([rim] + teeth), V(1.3, 1.22, 1.05)), (GLOW, mf.concat(glow))]); t.gate_meshes[0][1].UV[:] = 0
    gold = zring([(7.3, -0.4), (11.2, -0.4), (11.2, 0.4), (7.3, 0.4)], 30); lines = [tk.tinted(zring([(r - 0.25, -0.6), (r + 0.25, -0.6), (r + 0.25, 0.6), (r - 0.25, 0.6)], 30), "#ffd23a") for r in (7.45, 11.15)]; t.gold_art([(GLOW, mf.concat([toon(gold, "#ffb81e", (0, 0.5, -0.9))] + lines + ([ink(zring([(7.2, -0.5), (11.4, -0.5), (11.4, 0.5), (7.2, 0.5)], 30), 0.4)] if LINES else [])))])
    t.gate_colour, t.gold_colour = "22f0ff", "ffc229"


def digger(s, side, k, phase):
    """Someone is flipping through the bins: a gloved hand shoves a sleeve out across the lane."""
    w, h = 44.0, 62.0; name = ("pinkface", "deckbadge")[k % 2]; x = side * w / 2; so = [(cbox(w, h, 2.4), PINK if k % 2 == 0 else YELLOW)]
    g = side * 1.0; so += [(ball((x + g * 5, -3, 1.5), (9, 11, 6.5), 10, 7), "#40e0d0"), (rod((x + g * 11, -4, 1.5), (x + g * 18, -5, 1.5), 8.4, 10), YELLOW), (rod((x + g * 17, -5, 1.5), (x + g * 44, -8, 1.5), 6.0, 10), "#5a35c8")]
    so += [(pipe([(x + g * 5, 5.5 - 5.4 * i, -2), (x - g * 3, 6 - 5.6 * i, -4.2), (x - g * 10, 5.6 - 5.6 * i, -3.2)], [2.7, 2.7, 2.1], 6, 2), "#40e0d0") for i in range(4)]; m = [comic(so, (), 0.7), (LIT, card(name, w - 3, h - 3, -1.5, (0.06, 0.94) if k % 2 == 0 else (0.0, 1.0)))]
    return t.part(m, "shoot", s, side * (w / 2 + 1), 2, slide=(side, 0, 0), d0=22, d1=-2.6, period=4, phase=phase, shapes=[tk.box((0, 0, 0), (w / 2, h / 2, 1.4))])


def toys():
    s = 376; t.hazard("CRATE DIGGER", s, [digger(s - 8, 1, 0, 0), digger(s + 8, -1, 1, 2)], sound="hz_roller", reach=11)
    s = S("canyon_end") - 44; t.hazard("CRATE DIGGER", s, [digger(s, -1, 1, 0)], sound="hz_roller", reach=3)
    t.gold(268, 9, 13); t.gold(S("drop") + 56, -17, 4)
    t.gold(S("spindle") + 58, 17, 4); t.gold(S("port") - 52, -14, 9); t.gold(S("canyon_end") + 62, -13, 9)
    for s in (150, S("canyon_end") + 40, S("tape") + 20, S("spindle") + 78, S("amp") + 450, S("cone") + 118):
        t.pedals(s)
    t.warp(S("cone") + 24, 130)
    t.moment(S("cassette") + 30, "hz_reel", "THREAD THE HUB"); t.moment(S("drop") - 4, "hz_gust", "DROP THE NEEDLE"); t.moment(S("cone") - 30, "hz_gust", "BLOW THE SPEAKER"); t.moment(S("canyon") + 4, "hz_gust", "DIG THE CRATES"); t.moment(S("amp") + 30, "hz_reel", "INTO THE RED")


air(); shop(); posters(); counter(); canyon(); string_lights(); matches(); cassette(); tape(); record(); amp(); speaker(); cat(); neon(); small(); rings(); toys()

MEDALS = dict(bronze=82.0, silver=73.5, gold=65.5, raceGold=221.0)      # seconds, all runs of 22 Dec: gold = strong pilot's best lap - 1 %, silver 1.12 x gold, bronze 1.25 x gold (as on SOUNDHOLE); race: strong pilot + 2 %


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS:
        path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m
        json.dump(d, open(path, "w"), separators=(",", ":"))


def total():
    return sum(i.mesh.nt for i in t.items), sum(m.nt for p in t._parts() for _, m in p.meshes), sum(m.nt for _, m in (t.gate_meshes or []) + (t.gold_meshes or []))


if __name__ == "__main__":
    t.cell = 340.0
    if "--plan" in sys.argv:
        t.plan(); sys.exit()
    if "--count" in sys.argv:
        by = {}
        for i in t.items:
            q = by.setdefault((i.mat.name, "print" if id(i) in {id(q) for q in OUT} else "lit"), [0, 0]); q[0] += i.mesh.nt; q[1] += 1
        for q in sorted(by.items(), key=lambda q: -q[1][0]):
            print("  %-12s %-6s %7d triangles in %d pieces" % (q[0] + tuple(q[1])))
        print("  still %d, moving %d, rings %d" % total()); sys.exit()
    ok, memo = True, os.path.join(os.path.dirname(t.out), "look.json")
    if "--look" in sys.argv:                                                # pictures of the last build: no bake
        q = json.load(open(memo)); t._still, t.gate_ids, t.gold_ids = q["still"], q["gate"], q["gold"]
        for p, c in zip(t._parts(), q["parts"]):
            p.chunks = c
    else:
        moving = sum(total()[1:]); t.build(triangles=143500 - moving); medals(); json.dump(dict(still=t._still, gate=t.gate_ids, gold=t.gold_ids, parts=[p.chunks for p in t._parts()]), open(memo, "w")); ok = t.check()
    stops = [("fly-%02d" % k, k * L / 28) for k in range(28)] if "--fly" in sys.argv else [("s%04d" % float(q), float(q)) for q in sys.argv[sys.argv.index("--shots") + 1].split(",")] if "--shots" in sys.argv else []
    if "--part" in sys.argv or 0 < len(stops) < 4:
        k = int(sys.argv[sys.argv.index("--part") + 1]) if "--part" in sys.argv else 0; n = 4 if "--part" in sys.argv else 1
        for name, q in stops[k::n]:
            t.shot(name, t.off(q, 0, 0.9), t.at(q + 28), 76, q / 46.0, *((720, 480) if tk.FAST else (1080, 720)))
    elif stops:                                                             # four at a time
        import subprocess
        from PIL import Image
        args = [q for q in sys.argv[1:] if q not in ("--install", "--look")]; jobs = [subprocess.Popen([sys.executable, os.path.abspath(__file__)] + args + ["--look", "--part", str(k)], env=dict(os.environ, OMP_NUM_THREADS="3"), stdout=subprocess.DEVNULL) for k in range(4)]; assert not any(j.wait() for j in jobs)
        ims = [Image.open(os.path.join(t.shots, n + ".png")).resize((640, 427)) for n, _ in stops]; sheet = Image.new("RGB", (2560, 427 * ((len(ims) + 3) // 4)))
        for k, im in enumerate(ims):
            sheet.paste(im, (k % 4 * 640, k // 4 * 427))
        sheet.save(os.path.join(t.shots, "sheet.jpg"), quality=90); print("  pictures:", t.shots)
    if "--install" in sys.argv:
        if os.environ.get("NOHULL"):
            sys.exit("NOT INSTALLED: NOHULL is only for pictures")
        t.install(force=False) if ok else print("NOT INSTALLED: the check is not clean")
