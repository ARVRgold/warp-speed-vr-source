"""STARWELL's roofed courts (called from build_starwell.second_coat; pictures: coat_starwell_rooms_art.py). Every court has its own color and its own beast:

  four workshops    green with the worm that ate the moon, orange with the owl astronomer, pink with the three-eyed cat, yellow with the rat on skis;
                    a sweater runs along the foot of the walls, curtains of light hang from the ridge, the end piers are totems
  four galleries    a star chart overhead, a quilt on the screen wall, in the color of the nearest workshop
  twelve vaults     a star chart overhead, totems on the piers that face each other; the kilns and the pier have a sky of their own, too

The snow floor stays. Only drawn faces are lifted and printed anew; every collider stays. The page takes the place of the glass of the prism garden (its panes
are printed from it), so the map has as many materials as before."""
import json
import math
import os

import numpy as np

import coat_relay3 as r3
import coat_starwell_rooms_art as art
from coat_rooms import Print, grid, rep, tint, wall
from coatkit_b import mf

C4 = [dict(hue="#3fe08a", pale="#d9ffe6", deep="#1fa866", hot="#a4ff3d", pic="worm", up=1.30), dict(hue="#ff8a3c", pale="#ffe6cc", deep="#e0601c", hot="#ffb42e", pic="owl", up=1.40), dict(hue="#ff72b4", pale="#ffe0f0", deep="#d84a94", hot="#ffb0d8", pic="cat", up=1.20), dict(hue="#ffc840", pale="#fff2c8", deep="#e09a1c", hot="#ff8a3c", pic="rat", up=1.75)]
SHOPS = [(-63, 154, 8), (62, -153, -20), (-155, 48, 82), (150, -48, 108)]
GALLERIES = [(0, [(-108, 157), (-89, 159), (-74, 157)]), (3, [(158, 108), (160, 88), (163, 67)]), (1, [(74, -157), (88, -159), (104, -154)]), (2, [(-158, -109), (-162, -85), (-161, -60)])]
VAULTS = [(31, 61, 20), (55, 20, 65), (31, -61, -25), (54, -24, -62), (-30, -60, 20), (-55, -23, 73), (-28, 59, -19), (-53, 23, -63), (18, 111, 10), (-18, -112, -12), (114, 34, 62), (-116, -31, 68)]
KEYS = ("stone", "concrete", "bronze", "brick", "wood")


def material():
    return mf.Material("coat_rooms_stone", gen="sw_rooms", params=dict(rev=r3.cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]), tile=1.0, size=1024, normal=0.0, roughness=0.88, metallic=0.0)


def rooms(s, M):
    from mapforge import texgen as tg
    from mapforge.mesh import rot_y
    tg.GENERATORS.update(sw_rooms=lambda size=1024, rev="", **_: tg.out(art.page(), None, 0.88)); mat = material(); MAT = dict(stone=M["stone_white"], concrete=M["concrete"], bronze=M["bronze"], brick=M["brick"], wood=M["wood"], glass=M["glass"], mural=mat); S = r3.Scene(dict(s=s, MAT=MAT)); p = Print(S, art.uv, True); base = S.t

    def frame(x, z, yaw):
        A = rot_y(yaw)[:3, :3]; o = np.array([x, 0.0, z]); return A, (lambda P: (np.asarray(P, float) - o) @ A)

    def take(L, A, test, least=0.05, keys=KEYS):
        """All faces, whatever they are made of, that pass test(place, normal) in the frame of the room. Yields (material, faces, places)."""
        for key in keys:
            T = p.lift(key, lambda c, fn: test(L(c), fn @ A), least)
            if len(T):
                yield key, T, L(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3, 3)
    n = np.zeros(8, int)
    for i, (x, z, yaw) in enumerate(SHOPS):
        A, L = frame(x, z, yaw); d = 23 + 1.2 * i; y0 = 4.45; R = C4[i]; hue, pale, deep, hot = (tint(R[k]) for k in ("hue", "pale", "deep", "hot"))
        for side in (-1, 1):
            for end in (-1, 1):
                zc, hw = end * d * 0.31, d * 0.185; loud = side * end > 0
                for key, T, q in take(L, A, lambda c, f: (np.abs(c[:, 0] - side * 5.225) < 0.03) & (f[:, 0] * -side > 0.8) & (np.abs(c[:, 2] - zc) < hw + 0.05) & (c[:, 1] > y0 - 0.3) & (c[:, 1] < y0 + 5.9)):      # noqa: B023
                    Q = np.stack([(q[:, :, 2] - zc) * -side, q[:, :, 1] - y0], 2); n[0] += len(T); rows = [("knit", -0.05, 1.0, 8.0, 0.0, pale, False, False)]
                    if loud:
                        rest = p.cells(T, Q, np.linspace(-hw, hw, 5), [1.0, 3.3, 5.62], lambda a, b: (R["pic"], (a / 4, a / 4 + 0.25), (b / 2, b / 2 + 0.5), (1.08, 1.08, 1.08)), True); wall(p, key, rest, None, rows)     # noqa: B023
                    else:
                        wall(p, key, T, Q, rows + [("ice", 5.12, 5.62, 8.0, 0.0, pale, False, False), ("quilt", 1.0, 5.12, 3.2, 0.0, hue * (0.55 + 0.45 * R["up"]), False, False, 2.06)])
                for key, T, q in take(L, A, lambda c, f: (np.abs(np.abs(c[:, 2] - zc) - hw) < 0.03) & (np.abs(f[:, 2]) > 0.8) & (np.abs(c[:, 0] - side * 5.7) < 0.5) & (c[:, 1] > y0 - 0.3) & (c[:, 1] < y0 + 5.9)):       # noqa: B023
                    p.keep(key, p.cells(T, np.stack([q[:, :, 0] * side, q[:, :, 1] - y0], 2), [5.225, 6.175], [-0.05, 2.9, 5.8], rep("edge", hot), True)); n[1] += len(T)
        for key, T, q in take(L, A, lambda c, f: (np.abs(np.abs(c[:, 0]) - 4.98) < 1.24) & (np.abs(np.abs(np.abs(c[:, 2]) - d / 2 + 0.5) - 0.525) < 0.03) & (np.abs(f[:, 2]) > 0.8) & (c[:, 1] > y0 - 0.3) & (c[:, 1] < y0 + 5.95)):       # noqa: B023
            s_, w = np.sign(q[:, :, 0].mean(1)), np.sign(T[:, :, 3:6].mean(1) @ A)[:, 2]; Q = np.stack([(q[:, :, 0] - s_[:, None] * 4.98) * w[:, None], q[:, :, 1] - y0], 2); k = (s_ * np.sign(q[:, :, 2].mean(1))) > 0; n[2] += len(T)
            for t, name in ((k, "totem0"), (~k, "totem1")):
                p.keep(key, p.cells(T[t], Q[t], [-1.225, 1.225], [-0.05, 5.9], rep(name, hot), True))
        for key, T, q in take(L, A, lambda c, f: (np.abs(np.abs(c[:, 0]) - 3.755) < 0.03) & (f[:, 0] * np.sign(c[:, 0]) < -0.8) & (np.abs(np.abs(c[:, 2]) - d / 2 + 0.5) < 0.53) & (c[:, 1] > y0 - 0.3) & (c[:, 1] < y0 + 5.95)):       # noqa: B023
            p.keep(key, p.cells(T, np.stack([q[:, :, 2] - np.sign(q[:, :, 2].mean(1))[:, None] * (d / 2 - 0.5), q[:, :, 1] - y0], 2), [-0.525, 0.525], [-0.05, 2.95, 5.95], rep("edge", hot), True))
        for key, T, q in take(L, A, lambda c, f: (np.abs(c[:, 0]) < 6.6) & (np.abs(c[:, 2]) < d / 2 + 0.6) & (f[:, 1] < -0.5) & (c[:, 1] > y0 + 5.65) & (c[:, 1] < y0 + 12) & (np.abs(f[:, 0]) > 0.2)):       # noqa: B023
            e = float(np.abs(q[:, :, 0]).max()); m = np.sign(q[:, :, 0].mean(1)); n[3] += len(T)
            for t in (m < 0, m > 0):
                Q = np.stack([q[t][:, :, 2], 1 - np.abs(q[t][:, :, 0]) / e], 2); w = (d + 1) / 4; p.keep(key, p.cells(T[t], Q, w * np.arange(-3, 4), [-0.01, 0.5, 1.01], lambda a, b: ("curtain", (0, 1), (b / 2, b / 2 + 0.5), hue * R["up"]), True))      # noqa: B023
    for h, pts in GALLERIES:
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            A, L = frame((ax + bx) / 2, (az + bz) / 2, math.degrees(math.atan2(bx - ax, bz - az))); ln = math.hypot(bx - ax, bz - az); R = C4[h]
            for key, T, q in take(L, A, lambda c, f: (np.abs(c[:, 0]) < 3.12) & (np.abs(c[:, 2]) < ln / 2) & (f[:, 1] < -0.9) & (c[:, 1] > 3) & (c[:, 1] < 22), 2.6 * ln):                        # noqa: B023
                top = float(np.median(q[:, :, 1])); p.keep(key, p.cells(T, q[:, :, [0, 2]], [-3.1, 0, 3.1], grid(-ln / 2, ln / 2, 3.1), rep("chart", tint(R["hue"], 1.45 * R["up"])), True)); n[4] += len(T)
                for k2, T2, q2 in take(L, A, lambda c, f: (np.abs(c[:, 0] - 2.25) < 0.03) & (f[:, 0] < -0.8) & (np.abs(c[:, 2]) < ln * 0.29) & (c[:, 1] < top + 0.3) & (c[:, 1] > top - 16)):          # noqa: B023
                    lo = float(q2[:, :, 1].min()) - top; wall(p, k2, T2, np.stack([-q2[:, :, 2], q2[:, :, 1] - top], 2), [("ice", -0.5, 0.05, 8.0, 0.0, tint(R["pale"]), False, False), ("quilt", -0.5 - 3.2 * math.ceil((-0.5 - lo) / 3.2), -0.5, 3.2, 0.0, tint(R["hue"], 0.55 + 0.45 * R["up"]), False, False, 3.2)]); n[5] += len(T2)
    for i, (x, z, yaw) in enumerate(VAULTS):
        A, L = frame(x, z, yaw); R = C4[(0, 1, 2, 3, 2, 0, 3, 1, 1, 0, 3, 2)[i]]; top = None
        for key, T, q in take(L, A, lambda c, f: (np.abs(c[:, 0]) < 2.27) & (np.abs(c[:, 2]) < 9.45) & (f[:, 1] < -0.9) & (c[:, 1] > 3.5), 20.0, ("concrete",)):                          # noqa: B023
            top = float(q[:, :, 1].min()); p.keep(key, p.cells(T, q[:, :, [0, 2]], [-2.25, 2.25], np.linspace(-9.4, 9.4, 5), rep("chart", tint(R["hue"], 1.45 * R["up"])), True)); n[6] += len(T)
        if top is None:
            print("    no ceiling over the vault at", x, z); continue
        for key, T, q in take(L, A, lambda c, f: (np.abs(c[:, 0]) < 1.22) & (np.abs(np.abs(c[:, 2]) - 3.35) < 0.04) & (f[:, 2] * np.sign(c[:, 2]) < -0.8) & (c[:, 1] < top - 0.3), 0.3, ("stone", "brick")):       # noqa: B023
            w = np.sign(T[:, :, 3:6].mean(1) @ A)[:, 2]; Q = np.stack([q[:, :, 0] * w[:, None], q[:, :, 1] - (top - 0.72)], 2); n[7] += len(T)
            for t, name in ((w > 0, "totem0"), (w < 0, "totem1")):
                p.keep(key, p.cells(T[t], Q[t], [-1.2, 1.2], [-11.6, -5.8, 0.02], rep(name, tint(R["hot"])), True))
    A, L = frame(-114.0, 6.0, 6); k = 0                                      # under the kilns: a sun over the fire
    for kx, kz, r in ((-10.2, -16.2, 5.2), (-13.5, 0.0, 5.7), (-9.4, 16.8, 5.4)):
        for key, T, q in take(L, A, lambda c, f: (np.hypot(c[:, 0] - kx, c[:, 2] - kz) < r) & (f[:, 1] < -0.9) & (np.abs(c[:, 1] - 8.2) < 0.2), 0.3, ("brick",)):                          # noqa: B023
            p.keep(key, p.cells(T, q[:, :, [0, 2]] - [kx, kz], [-r * 1.01, r * 1.01], [-r * 1.01, r * 1.01], rep("chart", tint("#ffa24a", 1.5)), True)); k += len(T)
    A, L = frame(86.0, 86.0, 0)
    for key, T, q in take(L, A, lambda c, f: (np.hypot(c[:, 0], c[:, 2]) < 22) & (f[:, 1] < -0.9) & (c[:, 1] > 0.5) & (c[:, 1] < 6), 2.0, ("wood",)):                                            # the pier from below
        (a, b), (c_, e) = [(float(q[:, :, v].min()), float(q[:, :, v].max())) for v in (0, 2)]; print("    pier: %d faces, %.1f x %.1f m" % (len(T), b - a, e - c_)); p.keep(key, p.cells(T, q[:, :, [0, 2]], grid(a, b, 4.0), grid(c_, e, 4.0), rep("chart", tint("#ffc840", 2.3)), True)); k += len(T)
    o = np.array([127.0, 0, -5.0]); near = lambda c: np.hypot(c[:, 0] - o[0], c[:, 2] - o[2]) < 24; ring = [0, 0]                       # noqa: E731    the prism garden: a sweater on the walls of the upper ring, a sky under its slabs
    T = p.lift("concrete", lambda c, fn: near(c) & (np.abs(fn[:, 1]) < 0.1) & (c[:, 1] > 9) & (c[:, 1] < 12), 5.0)
    for t in T[:, None]:
        nn = t[0, :, 3:6].mean(0); r_ = np.cross([0, 1.0, 0], nn); Q = np.stack([(t[:, :, :3] - o) @ r_, t[:, :, 1]], 2); ring[0] += 1; mid = float((T[np.abs((T[:, :, :3] - t[0, 0, :3]) @ nn).max(1) < 0.02][:, :, :3] - o).dot(r_).min()); y0 = float(t[:, :, 1].min()); p.keep("concrete", p.cells(t, Q - [mid, y0], [0, 9.4], [0, 1.32], lambda a, b: ("knit", (0, 1), (0, 1), tint("#d9ffe6")), True))      # noqa: B023
    T = p.lift("stone", lambda c, fn: near(c) & (fn[:, 1] < -0.9) & (c[:, 1] > 8), 20.0)
    for t in T[:, None]:
        ring[1] += 1; e = t[0, :, :3] - np.roll(t[0, :, :3], 1, 0); e = e[np.argsort(np.linalg.norm(e, axis=1))[1]]; e /= np.linalg.norm(e); f = np.cross(e, [0, 1.0, 0]); m = T[np.abs(T[:, :, 1] - t[0, 0, 1]).max(1) < 9][:, :, :3]; same = np.linalg.norm(m.mean(1) - t[0, :, :3].mean(0), axis=1) < 6; m = m[same].reshape(-1, 3); m = (m.min(0) + m.max(0)) / 2; p.keep("stone", p.cells(t, np.stack([(t[:, :, :3] - m) @ e, (t[:, :, :3] - m) @ f], 2), [-6.1, -2.04, 2.04, 6.1], [-2.1, 2.1], rep("chart", tint("#5fe0a0", 1.9)), True))      # noqa: B023
    T = p.lift("glass", lambda c, fn: np.ones(len(c), bool)); g = 0       # the panes of the prism garden
    N = T[:, :, 3:6].mean(1); flat = np.abs(N[:, 1]) > 0.8; e = np.where(flat[:, None], [1.0, 0, 0], np.cross([0, 1.0, 0], N)); f = np.where(flat[:, None], [0, 0, 1.0], [0, 1.0, 0]); P = T[:, :, :3] - o
    for row in np.unique(np.round(np.concatenate([N, (P[:, 0] * N).sum(1, keepdims=True)], 1), 2), axis=0):
        t = (np.abs(np.concatenate([N, (P[:, 0] * N).sum(1, keepdims=True)], 1) - row) < 0.02).all(1); Q = np.stack([(P[t] * e[t][:, None]).sum(2), (P[t] * f[t][:, None]).sum(2)], 2); a = Q[:, :, 0]; m = float(a.min() + a.max()) / 2; Q[:, :, 0] -= m; Q[:, :, 1] -= Q[:, :, 1].min(); p.keep("mural", p.cells(T[t], Q, np.arange(-5, 6) * 3.8, np.arange(0, 5) * 3.4, rep("chart", tint("#5fe0a0", 1.3)), True)); g += int(t.sum())
    print("  rooms: faces lifted: walls %d, edges %d, totems %d, roofs %d, galleries %d + %d, vaults %d + %d, kilns and pier %d, panes %d, ring %d + %d" % (*n, k, g, *ring)); p.done("the courts")
    for it in s.items:                                                       # the panes are all printed: nothing left to draw, the collider stays
        if it.visible and not it.mesh.nt:
            it.visible = False
    print("  rooms: %+d triangles" % (S.t - base)); return S


# what a night map does not show: hollows of stone, wood and brick are painted anyway
DROP = {"brine_stone_floor": ("occlusionMap", "roughnessMap", "normal"), "basalt_stone_ground": ("occlusionMap",), "crater_stone_cliff": ("occlusionMap", "roughnessMap", "normal"), "obs_concrete": ("occlusionMap", "roughnessMap", "normal"), "bronze_metal": ("occlusionMap",), "obs_path_slate": ("occlusionMap", "roughnessMap", "normal"),
        "pier_wood": ("occlusionMap", "roughnessMap", "normal"), "crystal_violet": ("occlusionMap", "roughnessMap"), "kiln_stone_brick": ("occlusionMap", "roughnessMap", "normal"), "furnace_ember_glass": ("occlusionMap", "roughnessMap", "normal"), "pad_jump_glow": ("occlusionMap",),
        "pad_station_glow": ("occlusionMap",), "obs_stone_white": ("occlusionMap", "roughnessMap"), "coat_paint_metal": ("occlusionMap", "roughnessMap", "metallicMap", "normal"), "coat_mural_stone": ("occlusionMap", "roughnessMap"), "coat_snowart_soil": ("occlusionMap", "roughnessMap"),
        "coat_rooms_stone": ("occlusionMap", "roughnessMap"), "conservatory_glass": ("color", "normal", "occlusionMap", "roughnessMap")}                      # the glass is a collider only; the snow keeps its maps


def slim(out):
    """Makes room for the page: maps nobody sees go (their mean stays), the glow of the brine halves."""
    from PIL import Image
    import forge_install
    p = os.path.join(out, "map.json"); man = json.load(open(p)); drop = set(); keys = ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")
    for r in man["materials"]:
        for k in DROP.get(r["name"], ()):
            if r.get(k):
                if k in ("roughnessMap", "metallicMap"):
                    f = "roughness" if k == "roughnessMap" else "metallic"; ch = int(r.get(f + "Channel") or 0); a = np.asarray(Image.open(os.path.join(out, r[k])).convert("RGB"), float) / 255; v = float(a[..., ch].mean()); print("    %s %s: %.2f x %.2f" % (r["name"], f, r[f], v)); r[f] = round(float(r[f]) * v, 3)
                drop.add(r[k]); r[k] = ""
        if r["name"] == "brine_stone_floor" and r.get("emissionMap"):
            q = os.path.join(out, r["emissionMap"]); im = Image.open(q); im.resize((256, 256), Image.LANCZOS).save(q, **({"quality": 90} if q.endswith(".jpg") else {}))
    json.dump(man, open(p, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in keys}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    mb = sum(np.prod(Image.open(os.path.join(d, f)).size) * 16 / 3 for d, _, q in os.walk(out) for f in q if f.endswith((".png", ".jpg")) and f != "preview.jpg") / 2 ** 20      # the sky lies in a folder of its own
    print("  rooms: textures %.2f MB with the sky, %d materials" % (mb, len(man["materials"]))); return forge_install.validate(out)[0]
