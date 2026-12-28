#!/usr/bin/env python3
"""Writes the plain base model of every painted gun from our own geometry.

The game draws a gun with one of its painted skins. The base model under it gives the part names and is what a player sees for a
moment while a skin loads. Until 0.3.1 those base models were downloads from other people; this tool replaces each one with the
mesh of the gun's own first skin (hand built by tools/speed-weapons/speedfine) in flat gunmetal, so nothing of the download is left.
Part count, order and names stay the same, because the code and all skins refer to them. The linked belt of the M60 is built here too.

  /home/you/miniconda3/envs/gunskins/bin/python tools/speed-weapons/own_base_art.py --write    replace the files
  /home/you/miniconda3/envs/gunskins/bin/python tools/speed-weapons/own_base_art.py --check    fail if a file is not ours
"""
import json, math, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from speedfine import common as C

# art file -> weapon id. A part our skins do not cover is listed in KEEP (made by the game's own code) or built below (the belt).
ARTS = {
    'mk18': 'mk18', 'akm': 'akm', 'spr': 'spr', 'magnum': 'magnum', 'magnum-cylinder': 'magnum', 'cx4': 'cx4', 'px4': 'px4', 'm1014': 'm1014',
    'm1014-bolt': 'm1014', 'ump': 'ump', 'p90': 'p90', 'mp5': 'mp5', 'mp9': 'mp9', '1911': '1911', 'tec9': 'tec9', 'rfb': 'rfb', 'fal': 'fal',
    's85': 's85', 'smaw': 'smaw', 'dt11': 'dt11', 'dt11-barrels': 'dt11', 'dt11-chambers': 'dt11', 'awp': 'awp', 'awp-chamber': 'awp',
    'm60-main': 'm60', 'm60-donor': 'm60', 'dual-uzis': 'uzis', 'dual-matadors': 'matadors'}
KEEP = {'magnum-cylinder': 'LiveRound'}   # seven cartridges, built from code since the first version
GUNMETAL = dict(color=[.155, .16, .175, 1], metallic=.35, roughness=.55)
POLYMER = dict(color=[.075, .078, .085, 1], metallic=.05, roughness=.7)
STEEL = dict(color=[.40, .41, .43, 1], metallic=.75, roughness=.38)
BRASS = dict(color=[.70, .50, .20, 1], metallic=.70, roughness=.34)
COPPER = dict(color=[.62, .33, .18, 1], metallic=.65, roughness=.38)
SHELL = dict(color=[.50, .07, .05, 1], metallic=.05, roughness=.5)
STEEL_PARTS = ('Bolt', 'Slide', 'Barrels', 'OpenChamberMouth', 'SourceCarrier', 'SourceRetainedSuppressor', 'DrumBody')


def material_of(part):
    if part.startswith(('SpentShellCap', 'SourceRetainedBrassChamber')): return BRASS
    if part.startswith('LiveShellCap'): return SHELL
    if part.startswith('Magazine'): return POLYMER
    return STEEL if part.startswith(STEEL_PARTS) else GUNMETAL


def surface(m):
    return dict(m, doubleSided=False, alphaMode='OPAQUE', baseColor='', normal='', metallicMap='', occlusion='')


def raw_parts(name):
    """[(material index, vertex rows (n,8), indices)] exactly as stored."""
    b = open(C.HW + name + '.meshbin', 'rb').read(); magic, count = struct.unpack_from('<iI', b, 0); assert magic == 0x5232334d
    off = 8; out = []
    for _ in range(count):
        nv, nt, mi = struct.unpack_from('<iii', b, off); off += 12
        v = np.frombuffer(b, '<f4', nv * 8, off).reshape(nv, 8); off += nv * 32
        out.append((mi, v, np.frombuffer(b, '<i4', nt, off))); off += nt * 4
    assert off == len(b), name
    return out


# ------------------------------------------------------------------------------------------------ the M60 belt (millimeters)
STOPS = [(-188.2, 9.3), (-169.8, 15.7), (-153.8, 25.4), (-134.2, 31.9), (-112.6, 37.6), (-92.7, 38.9), (-71.4, 37.8), (-50.9, 33.7)]  # R26M60BeltPresentation.Stops
SIDES = 12


class Mesh:
    def __init__(self): self.v = []; self.t = []

    def add(self, points, normals, tris):
        n = len(self.v); self.v += [tuple(p) + tuple(q) for p, q in zip(points, normals)]; self.t += [(a + n, b + n, c + n) for a, b, c in tris]

    def lathe(self, cx, cy, profile):
        """Turned part around the round's axis (z). profile: [(z, radius)], every step gets its own flat-shaded band ends."""
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            slope = math.atan2(r0 - r1, z1 - z0) if z1 != z0 else math.copysign(math.pi / 2, r0 - r1)
            P, N, T = [], [], []
            for i in range(SIDES + 1):
                a = 2 * math.pi * i / SIDES; c, s = math.cos(a), math.sin(a)
                P += [(cx + r0 * c, cy + r0 * s, z0), (cx + r1 * c, cy + r1 * s, z1)]
                N += [(math.cos(slope) * c, math.cos(slope) * s, math.sin(slope))] * 2
            for i in range(SIDES):
                k = 2 * i
                if r0 > 0: T.append((k, k + 1, k + 2))
                if r1 > 0: T.append((k + 2, k + 1, k + 3))
            self.add(P, N, T)

    def band(self, cx, cy, start, stop, inner, outer, z0, z1, steps):
        """A bent strip of sheet steel around the round from angle start to stop (radians)."""
        ring = []
        for i in range(steps + 1):
            a = start + (stop - start) * i / steps; ring.append((math.cos(a), math.sin(a)))
        def at(r, k, z): return (cx + r * ring[k][0], cy + r * ring[k][1], z)
        for k in range(steps):
            m = ring[k]; n = ring[k + 1]
            self.add([at(outer, k, z0), at(outer, k + 1, z0), at(outer, k + 1, z1), at(outer, k, z1)], [m + (0,), n + (0,), n + (0,), m + (0,)], [(0, 1, 2), (0, 2, 3)])
            self.add([at(inner, k, z0), at(inner, k + 1, z0), at(inner, k + 1, z1), at(inner, k, z1)], [(-m[0], -m[1], 0), (-n[0], -n[1], 0), (-n[0], -n[1], 0), (-m[0], -m[1], 0)], [(0, 2, 1), (0, 3, 2)])
            for z, s in ((z0, -1), (z1, 1)):
                q = [at(inner, k, z), at(outer, k, z), at(outer, k + 1, z), at(inner, k + 1, z)]
                self.add(q, [(0, 0, s)] * 4, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)])
        for k, s in ((0, -1), (steps, 1)):
            t = (-ring[k][1] * s, ring[k][0] * s, 0); q = [at(inner, k, z0), at(outer, k, z0), at(outer, k, z1), at(inner, k, z1)]
            self.add(q, [t] * 4, [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)])

    def rows(self):
        v = np.zeros((len(self.v), 8), '<f4'); a = np.array(self.v); v[:, :3] = a[:, :3] * .001; v[:, 3:6] = a[:, 3:6]
        t = np.array(self.t, '<i4'); p = a[:, :3][t]; n = a[:, 3:6][t].mean(1); keep = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-9
        t = t[keep]; p = p[keep]; n = n[keep]; flip = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * n).sum(1) < 0
        t[flip] = t[flip][:, ::-1]
        return v, t.ravel()


def belt():
    """Eight linked cartridges from the box to the feed tray: links, bullets, primers, cases (one mesh each, parts 7 to 10)."""
    links, bullets, primers, cases = Mesh(), Mesh(), Mesh(), Mesh()
    for i, (x, y) in enumerate(STOPS):
        a = STOPS[max(0, i - 1)]; b = STOPS[min(len(STOPS) - 1, i + 1)]; along = math.atan2(b[1] - a[1], b[0] - a[0])
        cases.lathe(x, y, [(16.8, 0), (16.8, 5.6), (17.3, 6.1), (18.7, 6.1), (19.2, 5.1), (20.4, 5.1), (21.3, 6.15), (61.5, 5.85), (67.5, 4.45), (81.8, 4.4), (81.8, 3.7)])
        bullets.lathe(x, y, [(80.6, 3.95), (87.0, 3.95), (93.5, 3.45), (99.5, 2.45), (104.4, 1.2), (106.6, .45), (107.1, 0)])
        primers.lathe(x, y, [(16.55, 0), (16.55, 2.0), (16.85, 2.55)])
        # Two open rings hold the round. A middle strap runs under the next round's rings, so the belt reads as one chain.
        for z0, z1 in ((24.0, 30.5), (50.5, 57.0)): links.band(x, y, along + math.radians(38), along + math.radians(322), 6.35, 7.0, z0, z1, 11)
        links.band(x, y, along + math.radians(196), along + math.radians(344), 6.35, 7.0, 32.5, 48.5, 6)
        c, s = math.cos(along), math.sin(along)
        def world(u, w, z): return (x + u * c - w * s, y + u * s + w * c, z)
        up = (-s, c, 0); dn = (s, -c, 0)
        for w, n in ((-3.2, up), (-3.9, dn)):
            links.add([world(5.6, w, 32.5), world(13.2, w, 32.5), world(13.2, w, 48.5), world(5.6, w, 48.5)], [n] * 4, [(0, 1, 2), (0, 2, 3)])
        links.add([world(13.2, -3.9, 32.5), world(13.2, -3.2, 32.5), world(13.2, -3.2, 48.5), world(13.2, -3.9, 48.5)], [(c, s, 0)] * 4, [(0, 1, 2), (0, 2, 3)])
    return [(m,) + mesh.rows() for m, mesh in ((STEEL_LINK, links), (COPPER, bullets), (STEEL, primers), (BRASS, cases))]


STEEL_LINK = dict(color=[.20, .205, .215, 1], metallic=.7, roughness=.42)


# ------------------------------------------------------------------------------------------------ build
def first_skin(profile, index):
    row = index[profile]; skin = row['skins'][0]
    return skin['id'], C.read_skinbin(C.DEST + (skin.get('file') or row['file']))


def build(art, index):
    """(json bytes, meshbin bytes, where each part came from)"""
    names = json.load(open(C.HW + art + '.json'))['parts']; old = raw_parts(art); mats = json.load(open(C.HW + art + '.json'))['materials']
    skin, meshes = first_skin(ARTS[art], index); own = belt() if art == 'm60-donor' else []
    materials, parts, origin = [], [], []
    def use(m):
        m = surface(m)
        if m not in materials: materials.append(m)
        return materials.index(m)
    centre = next(d['P'].mean(0) for (a, i), d in sorted(meshes.items()) if a == art and len(d['T']))
    for i, name in enumerate(names):
        if name.startswith('Belt'):
            m, v, t = own[i - names.index('Belt')]; parts.append((use(m), v, t)); origin.append('belt')
        elif art in KEEP and name.startswith(KEEP[art]):
            m = {k: mats[old[i][0]][k] for k in ('color', 'metallic', 'roughness')}; parts.append((use(m), old[i][1], old[i][2])); origin.append('code')
        else:
            d = meshes[(art, i)]
            if len(d['T']): v = np.hstack([d['P'], d['N'], d['UV']]).astype('<f4'); t = d['T'].astype('<i4').ravel(); origin.append(skin)
            else:  # this part of the old model has no counterpart: one point, so bounds and names keep working
                v = np.zeros((3, 8), '<f4'); v[:, :3] = centre; v[:, 4] = 1; t = np.array([0, 1, 2], '<i4'); origin.append('empty')
            parts.append((use(material_of(name)), v, t))
    blob = bytearray(struct.pack('<iI', 0x5232334d, len(parts)))
    for mi, v, t in parts: blob += struct.pack('<iii', len(v), len(t), mi) + v.astype('<f4').tobytes() + t.astype('<i4').tobytes()
    return json.dumps(dict(materials=materials, parts=names), separators=(',', ':')).encode(), bytes(blob), origin


def main():
    write = '--write' in sys.argv; assert write or '--check' in sys.argv, __doc__
    index = {r['id']: r for r in json.load(open(C.DEST + 'index.json'))['profiles']}; bad = []
    for art in ARTS:
        text, blob, origin = build(art, index); paths = C.HW + art + '.json', C.HW + art + '.meshbin'
        if write:
            for path, data in zip(paths, (text, blob)):
                with open(path + '.tmp', 'wb') as f: f.write(data)
                os.replace(path + '.tmp', path)
        elif open(paths[1], 'rb').read() != blob or open(paths[0], 'rb').read() != text: bad.append(art)
        print('%-16s %8d bytes  %s' % (art, len(blob), ' '.join('%s:%d' % (o, origin.count(o)) for o in dict.fromkeys(origin))))
    if bad: sys.exit('Not our own base model: ' + ', '.join(bad))
    print('OK: %d base models are our own geometry' % len(ARTS))


if __name__ == '__main__': main()
