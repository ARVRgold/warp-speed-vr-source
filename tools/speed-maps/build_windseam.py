#!/usr/bin/env python3
"""WINDSEAM (forge:windseam), second coat for 0.3.0. Copy of campaign/mapforge/maps/windseam/build.py; the old map is built line by line
as before and windseam_coat.py only adds to it and repaints it.

    coat_run.sh python3 build_windseam.py [--look] [--install]
    COAT_PROOF=<dir> python3 build_windseam.py            # the old map again, for compare_play.py
"""

import argparse
from pathlib import Path
import json
import math
import random
import shutil
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLKIT = Path.home() / 'ashfall' / 'tools' / 'mapforge'
sys.path.insert(0, str(TOOLKIT))
sys.path.insert(0, str(HERE))
import os
import mapforge as mf
PROOF = bool(os.environ.get('COAT_PROOF'))

SLUG = 'windseam'
EDGE = 216
FFA_X = (-181, -109, -37, 37, 109, 181)
FFA_Z = (-150, -50, 50, 150)
TEAM_Z = 169
WARMUP = (2, -85)
HERO_SECTIONS = (
    # y, x, z, x radius, z radius, angle at the first and last lip
    ((-.45, -5, 0, 15, 26, 100, 258), (7.4, -6, 0, 17, 28, 96, 255),
     (15, -7, 2, 17, 30, 92, 254), (24, -10, 6, 20, 32, 83, 250),
     (35, -18, 11, 26, 37, 75, 247), (44, -27, 14, 34, 46, 67, 240),
     (49, -31, 16, 40, 51, 63, 234)),
    ((-.45, 6, 0, 16, 26, -81, 71), (7.9, 7, 0, 17, 29, -83, 67),
     (16, 8, -2, 18, 31, -86, 62), (23, 12, -4, 21, 35, -91, 56),
     (30, 18, -8, 25, 40, -98, 51), (36, 25, -13, 33, 45, -105, 44),
     (40, 28, -17, 38, 50, -108, 38)),
)


def compass(dx, dz):
    return math.degrees(math.atan2(dx, dz)) % 360


def lerp(low, high, weight):
    return low + (high - low) * weight


class Windseam:
    def __init__(self, blockout):
        self.blockout = blockout
        self.scene = mf.Scene(SLUG, title='Windseam', creator='Sol', env='golden_hour')
        self.scene.bounds(-EDGE, -EDGE, EDGE, EDGE)
        self.scene.kill_floor(-12)
        self.scene.camera_far(990)
        self.scene.team_launch(pods=False)
        self.scene.host_preset('WINDSEAM REVIVE', mode='revive', teams=2, max_players=16,
                               walk=2.4, fling=2.7, damage=2.3, vehicles=False,
                               zone_enabled=True)
        self.env()
        self.materials()
        self.rects = []
        self.fixtures = []
        self.inlays = []
        self.shots = []
        self.baffles = []
        self.showpiece_ribs = {}
        self.yard_targets = {}
        self.joint_examples = set()
        self.tag = {k: [] for k in ('roof', 'booth', 'relay', 'support', 'shell', 'slab', 'rail', 'land', 'deck')}
        self.t = self.landform()

    def env(self):
        e = self.scene.env
        e.sun(azimuth=119, elevation=29, color='#ffddb3', intensity=1.08, shadowStrength=.58)
        e.sky(zenith='#5d829d', horizon='#d5b2a4', nadir='#886759', sunGlow=.62,
              sunRadius=.78, clouds=.26, horizonHaze=.72, hazeColor='#d5b2a4')
        e.ambient(sky='#9caec6', equator='#8b8796', ground='#766862', intensity=.94)
        e.fog(density=.0024, color='#d5b2a4').reflections(.73)
        e.data['reflections']['probe'] = [1, 10, -33]

    def materials(self):
        self.sand = mf.mat.sand('ochre-sand', size=256, tile=11, color='#bd926e', dark='#8f5948',
                                ripples=.045, normal=0)
        self.rock = mf.mat.cliff_strata('ironstone', size=256, tile=27, bands=8, normal=0,
                                        colors=('#7a4e42', '#a97058', '#854d41', '#b98364', '#985f4a'))
        concrete = mf.mat.concrete('concrete-stock', size=256, tile=7, color='#c9b69b', dirt='#6e6158',
                                   pores=.18, stains=.31, cracks=.06, bump=.26, normal=.22)
        self.ash = concrete.variant('ash-concrete', tint=(.74, .71, .70))
        self.clay = concrete.variant('fired-concrete', tint=(.92, .58, .49))
        self.ceramic = concrete.variant('bone-ceramic-concrete', tint=(.995, .985, .94), roughness=.61)
        paint = mf.mat.painted_metal('paint-stock', size=256, tile=5, color='#c2bdac', wear=.18,
                                     panels=1, rivets=False, roughness=.63, normal=.25, bump=.26)
        self.iron = paint.variant('graphite-metal', tint=(.41, .48, .53))
        self.teal = paint.variant('teal-metal', tint=(.34, .69, .69), roughness=.64)
        self.amber = paint.variant('amber-metal', tint=(.98, .62, .32), roughness=.68)
        self.cue = mf.mat.neon('#f7b055', energy=.62, name='amber-indicator')
        self.med = mf.mat.neon('#7bdec1', energy=.56, name='green-indicator')
        if self.blockout:
            shades = {'sand': '#a8a096', 'rock': '#8b8279', 'ash': '#938d88', 'clay': '#8b7972',
                      'ceramic': '#b8b3a7', 'iron': '#626c71', 'teal': '#667c7a', 'amber': '#b6a37a'}
            for attr, color in shades.items():
                setattr(self, attr, mf.mat.flat(color, name=getattr(self, attr).name))

    def solid(self, parent, mesh, material, *, collide='mesh', shadows=True, **kwargs):
        return parent.add(mesh, material, collide=collide, shadows=shadows, **kwargs)

    def box(self, parent, at, size, material, *, bevel=0, yaw=0, collide='box', **kwargs):
        mesh = mf.box(*size, bevel=bevel).rotate(y=yaw).move(*at)
        return self.solid(parent, mesh, material, collide=collide, **kwargs)

    def reserve(self, x, z, rx, rz):
        self.rects.append((x, z, rx, rz))

    def clear(self, x, z, rx, rz):
        return all(abs(x - a) >= rx + w or abs(z - b) >= rz + d for a, b, w, d in self.rects)

    def landform(self):
        t = mf.Terrain(size=672, res=4)
        x, z = t.X, t.Z
        absx, absz = np.abs(x), np.abs(z)
        edge = np.maximum(absx, absz)
        along = np.where(absx > absz, z, x)
        phase = np.where(absx > absz, np.sign(x) * .87, 1.9 - np.sign(z) * .6)
        # Pale wind lanes wind around broad, shallow deposits on the floor.
        t.fbm(amp=.94, scale=102, octaves=3, seed=72)
        t.h += .66 * np.sin(x / 34 + .52 * np.sin(z / 37)) + .40 * np.sin(z / 29 + x / 67)
        t.h -= .63 * np.exp(-((x + 20 * np.sin(z / 44)) / 27) ** 2)
        self.reserve(0, 0, 43, 44)
        t.flatten_rect(-42, -38, 42, 38, height=-.22, falloff=9)
        for team_sign in (-1, 1):
            center_z = team_sign * TEAM_Z
            t.flatten_rect(-31, center_z - 39, 31, center_z + 39, height=0, falloff=7)
            self.reserve(0, center_z - team_sign * 4, 34, 37)
        t.flatten_rect(WARMUP[0] - 7, WARMUP[1] - 7, WARMUP[0] + 7, WARMUP[1] + 7, height=-.05)
        self.reserve(*WARMUP, 10, 11)
        for zz in FFA_Z:
            for xx in FFA_X:
                t.flatten((xx, zz), 4, height=0, falloff=5)
                self.reserve(xx, zz, 4.6, 5.4)
        # The talus is walkable. The rising face has no exposed rim on the play side.
        scallop = 1.4 + 1.3 * np.sin(along / 12 + phase) + .8 * np.sin(along / 5.3)
        rim = np.clip((edge - EDGE - scallop) / 17, 0, 1)
        crest = 89 + 9 * np.sin(along / 28 + phase) + 7 * np.sin(along / 11 + 2 * phase)
        crest += 14 * np.cos(along / 59 - phase * .77) + 4.8 * np.sin(along / 4.9 + phase)
        behind = np.maximum(0, edge - 234)
        rock_height = np.maximum(0, crest - behind * .74 + 15 * np.sin(behind / 16 + along / 62) * np.clip(behind / 18, 0, 1))
        t.h += rock_height * rim ** .87
        t.h += np.exp(-((edge - 216) / 7.5) ** 2) * (1.0 + .9 * np.sin(along / 6.4 + phase))
        # Paint parallel streaks through the sand, then cut dark drainage beds toward the court.
        lane = .5 + .5 * np.sin(x * .112 + 1.17 * np.sin(z * .045) + .48 * np.cos(x * .034 - z * .029))
        wash = np.exp(-((x - 12 * np.sin(z / 48)) / 9) ** 2) * (.45 + .55 * np.cos(z / 33) ** 2)
        playa = .92 + .11 * lane - .16 * wash + .07 * np.sin(x / 57 - z / 43)
        t.paint *= np.stack((playa, playa * (.967 + .043 * lane), playa * (.92 + .067 * lane)), axis=-1)
        inner = (-234, -234, 234, 234)
        sand, cliff = t.meshes(cliff_deg=37, inner=inner, outer_lod=4)
        self.tag['land'] = [self.solid(self.scene, sand, self.sand, collide=None, shadows=False),
                            self.solid(self.scene, cliff, self.rock, collide=None)]
        # World collision follows the inside of the visible face. The top and
        # far side are scenery. Player-only blockers are buried in the face.
        self.solid(self.scene, t.mesh(ao=False, region=(-228, -228, 228, 228)), self.sand, visible=False)
        for side in (-1, 1):
            self.scene.box_collider((side * 226.0, 63, 0), (2, 146, 452), layer='player', name='buried cliff boundary')
            self.scene.box_collider((0, 63, side * 226.0), (448, 146, 2), layer='player', name='buried cliff boundary')
        # A crossing above the rim drops out of the world. Graze the visual face first.
        self.scene.map_bounds = ([-226, -14, -226], [226, 137, 226])
        return t

    def land_y(self, x, z):
        # Match the actual mesh triangles instead of using bilinear heights.
        t = self.t
        xx = (x - t.x[0]) / t.res
        zz = (z - t.z[0]) / t.res
        ix, iz = int(xx), int(zz)
        u, v = xx - ix, zz - iz
        y00, y10 = t.h[iz, ix:ix + 2]
        y01, y11 = t.h[iz + 1, ix:ix + 2]
        if u >= v:
            return y00 + (y10 - y00) * u + (y11 - y10) * v
        return y00 + (y11 - y01) * u + (y01 - y00) * v

    def shot(self, name, position, target=None, yaw=None, fov=60, **kwargs):
        row = {'name': name, 'position': [round(float(value), 3) for value in position], 'fov': fov, **kwargs}
        if target is not None:
            row['lookAt'] = [float(value) for value in target]
        elif yaw is not None:
            row['yaw'] = float(yaw)
        self.shots.append(row)

    def collector_rings(self, sections, theta=np.linspace(0, 1, 17), extra=0):
        layers = []
        for k, (y, x, z, rx, rz, a0, a1) in enumerate(sections):
            arc = np.deg2rad(lerp(a0, a1, theta))
            outer = 1.8 + (1 - k / (len(sections) - 1)) * 1.3
            wave = (k / (len(sections) - 1)) ** 1.7 * np.sin(theta * np.pi * 1.5 - .35) * 5
            ring = np.stack((x + (rx + extra) * np.cos(arc), y + wave,
                             z + (rz + extra) * np.sin(arc)), axis=1)
            inside = np.stack((x + (rx - outer) * np.cos(arc), y + wave,
                               z + (rz - outer) * np.sin(arc)), axis=1)
            layers.append((ring, inside))
        return np.array(layers)

    def collector_shell(self, sections, index):
        layers = self.collector_rings(sections)
        # Loft closed courses. Only the exterior of the entire collector has caps.
        for k, (low, high) in enumerate(zip(layers, layers[1:])):
            patches = []
            for face in (0, 1):
                for j in range(len(low[face]) - 1):
                    q = [low[face, j], low[face, j + 1], high[face, j + 1], high[face, j]]
                    patches.append(q if face == 0 else q[::-1])
            patches += [[low[0, 0], high[0, 0], high[1, 0], low[1, 0]],
                        [low[1, -1], high[1, -1], high[0, -1], low[0, -1]]]
            if k == 0:
                patches += [[low[1, j], low[1, j + 1], low[0, j + 1], low[0, j]]
                            for j in range(len(low[0]) - 1)]
            if k == len(layers) - 2:
                patches += [[high[0, j], high[0, j + 1], high[1, j + 1], high[1, j]]
                            for j in range(len(low[0]) - 1)]
            # Angles progress towards +Z. Reverse the strip normals so the outer
            # face points away from the winding axis and the cap faces +Y.
            p = np.asarray(patches)[:, ::-1, :].reshape(-1, 3)
            q = 4 * np.arange(len(patches))[:, None]
            tris = np.concatenate((q + [0, 1, 2], q + [0, 2, 3]), axis=0)
            m = mf.from_triangles(p, tris).box_uv()
            m.color(lerp(.80, 1.01, k / 5), lerp(.78, .99, k / 5), lerp(.77, .96, k / 5))
            material = self.ceramic if k >= 3 else (self.clay if k == 0 else self.ash)
            self.tag['shell'].append((self.solid(self.scene, m, material), sections, k))
        # Stout segmented flanges trace the curve. The projection is wide enough
        # to hold along the lower three courses.
        for k in (1, 2, 3, 5, 6):
            outer = layers[k, 0]
            inner = layers[k, 1]
            width = 1.08 if k < 4 else .48
            for face, ring in enumerate((outer, inner)):
                for j, (p, q) in enumerate(zip(ring, ring[1:])):
                    other = layers[k, 1 - face, j:j + 2].mean(0)
                    normal = (p + q) / 2 - other
                    normal[1] = 0
                    normal /= np.linalg.norm(normal)
                    offset = normal * (width * .20) + [0, .08, 0]
                    a = p + offset
                    b = q + offset
                    # Segment ends lap along the path by two centimetres.
                    fwd = (b - a) / np.linalg.norm(b - a) * .022
                    flange = mf.beam(a - fwd, b + fwd, width, .44 if k < 4 else .27)
                    self.solid(self.scene, flange, self.iron if k < 4 else self.ceramic, collide='box')
            if k in (1, 3, 6) and not self.blockout:
                at = outer[7]
                diff = outer[7] - inner[7]
                diff[1] = 0
                diff /= np.linalg.norm(diff)
                cam = at + diff * 2.4 + [0, .5, 0]
                self.shot(f'joint-scroll-{index}-{k}', cam, at, fov=66)
        if self.blockout:
            return
        for j in (0, 3, 7, 11, 15, 16):
            for face in (0, 1):
                ring = layers[:, face, j]
                opposite = layers[:, 1 - face, j]
                for k, (p, q) in enumerate(zip(ring, ring[1:])):
                    outward = (ring[k:k + 2] - opposite[k:k + 2]).mean(0)
                    outward /= np.linalg.norm(outward)
                    shift = outward * .05
                    delta = (q - p) / np.linalg.norm(q - p) * .07
                    rib = mf.beam(p + shift - delta, q + shift + delta, .40 if j in (0, 16) else .26, .37)
                    self.solid(self.scene, rib, self.iron, collide='box')

    def build_hero(self):
        for index, sections in enumerate(HERO_SECTIONS, 1):
            self.collector_shell(sections, index)
        for x, z, height, yaw in ((-30, -18, 6.4, 21), (-35, 21, 9.3, -18),
                                  (31, 16, 6.4, -29), (33, -20, 8.2, 26)):
            y = self.land_y(x, z) - .16
            g = self.scene.group((x, y, z), yaw=yaw)
            self.box(g, (0, 0, 0), (6.4, height, 8.4), self.clay, bevel=.12)
            self.box(g, (0, height - .13, 0), (7.9, .48, 10.1), self.ceramic, bevel=.06)
            self.box(g, (-2.4, height + .34, 1.9), (1.1, 1.27, 5.1), self.iron, bevel=.06)
            self.box(g, (0, 1.4, -4.12), (4.3, .48, .93), self.ceramic, bevel=.06)
            if x == -30:
                self.scene.scoreboard(g.point((0, 3.51, -4.49)), g.yaw(180), 5.7,
                                      height=2.25, mat=self.iron, trim='#f7b055')
        for x, z, yaw in ((-10, -31, 26), (13, -27, -10), (-11, 24, -17), (12, 31, 33),
                          (-9, -3, 55), (9, 6, 25), (-4, -40, 50), (3, 44, 52)):
            self.box(self.scene, (x, self.land_y(x, z) - .07, z), (5.6, 1.38, 1.25), self.ash, bevel=.065, yaw=yaw)
        self.scene.route((0, -.22, -22), (0, -.22, 22), width=5)
        self.scene.route((-8, -.22, -18), (8, -.22, -18), width=3.2)
        self.scene.route((-8, -.22, 18), (8, -.22, 22), width=3.2)
        for x, z in ((0, -17), (-1, 16), (1.2, 0)):
            self.cache(x, z)
        self.station(-35, -4)
        self.station(36, 0)
        if not self.blockout:
            # Pressure grooves and conducting inserts follow the direction of flow.
            for idx, z in enumerate(np.arange(-39, 42, 6)):
                x = 4.0 * math.sin(z / 12)
                if abs(z) < 31:
                    for side in (-1, 1):
                        self.inlay(x + side * (5 + idx % 3), z, 1.0, 3.2, 7 * side, self.ceramic if idx % 3 == 0 else self.clay)
            for x, z, yaw in [(-20, -28, 55), (18, 26, 70), (-24, 12, -5), (25, -13, -7)]:
                self.inlay(x, z, 3.0, 9.0, yaw, self.ash)
            for direction in (-1, 1):
                for index, z in enumerate((39, 45, 51, 57, 63, 69, 75)):
                    x = direction * (3.2 + .45 * index)
                    self.inlay(x, direction * z, 4.2, 5.55, 5, self.ash)
                    self.inlay(x + direction * 2.55, direction * z, .47, 5.55, 5, self.ceramic)
            for index, z in enumerate(range(-30, 31, 5)):
                self.inlay(2.4 * math.sin(z / 14), z, 2.2, 4.5, 6 * math.cos(z / 14),
                           self.ash if index % 3 else self.clay)

    def inlay(self, x, z, width, length, yaw, material):
        """Visible, floor-conforming inlay. Edges sit 3 cm over the terrain."""
        cos, sin = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
        rx = (width * cos + length * sin) / 2
        rz = (width * sin + length * cos) / 2
        if any(abs(x - a) < rx + w and abs(z - b) < rz + d for a, b, w, d in self.inlays):
            return
        self.inlays.append((x, z, rx, rz))
        p = mf.plane(width, length, segs=max(2, math.ceil(length / 2))).rotate(y=yaw).move(x, 0, z)
        p.P[:, 1] = [self.land_y(a, b) + .033 for a, _, b in p.P]
        p.recompute_normals(True)
        self.solid(self.scene, p, material, collide=None, shadows=False)

    def team_deck(self, team, inward):
        z = -inward * TEAM_Z
        g = self.scene.group((0, 0, z), yaw=0 if inward == 1 else 180)
        floor = .20
        north = team == 2
        accent = self.teal if north else self.amber
        base = self.ash if north else self.clay
        self.box(g, (0, -.32, 8), (50, .52, 63), base, bevel=.035)
        self.box(g, (0, 5.35, -2), (45.8, .63, 28), self.iron, bevel=.15)
        for x in (-22.4, 22.4):
            self.box(g, (x, floor - .04, -2.1), (1.25, 5.23, 26.6), base, bevel=.09)
        self.box(g, (0, floor - .04, -14.5), (43.7, 5.25, 1.1), base, bevel=.09)
        self.box(g, (0, floor - .08, 16.7), (30, 6.6, 1.18), base, bevel=.11)
        self.box(g, (0, 6.64, 16.7), (30.6, .32, 1.69), accent, bevel=.07)
        # The wide first view ends at the gate. Side exits turn behind a second
        # screen, so distant elevated positions cannot shoot into the berth.
        self.box(g, (0, floor - .09, 11.8), (32.0, 5.32, 1.30), base, bevel=.07)
        self.scene.scoreboard(g.point((0, 3.12, 10.81)), g.yaw(180), 14,
                              height=3.2, mat=accent, trim='#f7b055')
        for sign in (-1, 1):
            x = sign * 18.65
            self.box(g, (sign * 21.75, floor - .09, 11.8), (2.0, 5.32, 1.30), base, bevel=.07)
            self.box(g, (sign * 24.4, floor - .09, 21.4), (17.8, 11.9, 1.05), base, bevel=.07)
            self.box(g, (sign * 23.1, floor - .09, 16.45), (1.35, 11.03, 9.89), base, bevel=.08)
            g.route((x, floor, 5), (x, floor, 19), width=3.7)
            g.route((x, floor, 19), (sign * 13.0, floor, 19), width=3.4)
            g.route((sign * 13.0, floor, 19), (sign * 13.0, floor, 26), width=3.4)
            self.box(g, (x, floor - .015, 31.9), (3.4, .035, 7.6), self.iron, shadows=False, collide=None)
        for dz in (-8.5, -4.5, -.5, 3.5):
            for dx in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
                exit_x = math.copysign(18.65, dx)
                yaw = compass(exit_x - dx, 11.8 - dz)
                g.team_spawn(team, (dx, floor + .035, dz), yaw)
        for x in (-12, 0, 12):
            self.pad(g, x, 32, floor, accent)
        for x, local_z in ((-21, 25.2), (21, 25.2), (-16.8, -10.2), (16.8, -10.2)):
            cache_x, cache_y, cache_z = g.point((x, floor + .05, local_z))
            self.cache(cache_x, cache_z, y=cache_y)
        if self.blockout:
            return
        # The two shelters share protected dimensions. Their construction differs.
        if north:
            for x in (-19, -11.4, -3.8, 3.8, 11.4, 19):
                high = 1.27 if round(x / 3.8) % 4 == 1 else 3.26
                g.add(mf.extrude_xy([(-3.65, -.15), (-3.3, high * .92), (1.2, high), (3.68, -.15)],
                                     24.1).move(x, 5.89, -2), self.ceramic)
                self.box(g, (x, 5.95, -2), (6.6, .34, 25.6), accent, bevel=.09)
            for x in (-22.4, 22.4):
                for zz in (-11, -3, 5):
                    p = (x, floor - .08, zz)
                    q = (x * .93, 5.49, zz + 2.0)
                    self.solid(g, mf.beam(p, q, 1.53, 1.34), self.iron, collide='box')
        else:
            for x, h in ((-18, 1.9), (-10.8, 2.8), (-3.6, 3.1), (3.6, 2.83), (10.8, 2.12), (18, 1.47)):
                self.box(g, (x, 5.9, -2.4), (6.98, h, 24.1), self.clay, bevel=.19)
                self.box(g, (x, 5.95 + h, -2.4), (6.75, .28, 24.0), self.ceramic, bevel=.05)
            for x in (-22.4, 22.4):
                self.box(g, (x, floor - .08, 9.5), (3.8, 5.28, 4.1), self.iron, bevel=.13)
        for x in (-18, -9, 0, 9, 18):
            self.box(g, (x, 5.25, 7.8), (5.4, .13, .66), accent, bevel=.04)
            self.box(g, (x, 5.22, 7.8), (4.8, .039, .43), self.med if north else self.cue,
                     shadows=False, bevel=.012)
        for x in (-20, 20):
            self.box(g, (x, floor, 4.2), (.52, .031, 9.0), accent, shadows=False, collide=None)
        for x in (-11, 0, 11):
            self.box(g, (x, floor - .01, 9.8), (.28, .024, 14.8), accent, shadows=False, collide=None)
        for x in (-10, -5, 0, 5, 10):
            self.box(g, (x, 2.45, 16.09), (2.14, .90, .095), accent, bevel=.031)
        for x in (-22.4, 22.4):
            position = g.point((x * .87, 1.49, -11))
            self.shot(f'joint-team-{team}-pier-{int(x)}', position, g.point((x, .32, -11)), fov=73)
        self.shot(f'deck-{team}-exit', g.point((18, 1.9, 9)), g.point((0, 7.5, 130)), fov=69)
        self.shot(f'deck-{team}-approach', g.point((25, 2, 42)), g.point((0, 4, 6)), fov=63)

    def pad(self, g, x, z, floor, accent):
        r = 3.15
        top = floor + .19
        self.solid(g, mf.cylinder(r + .52, .28, 24).move(x, floor - .09, z), self.iron, shadows=False)
        g.jump_pad((x, top + .02, z), speed=40, radius=r, model=False)
        if not self.blockout:
            rings = mf.ring(r, r - .37, 32) + mf.ring(r * .70, r * .59, 32)
            self.solid(g, rings.move(x, top + .03, z), self.cue, collide=None, shadows=False)
            self.solid(g, mf.ring(r - .4, r * .71, 32).move(x, top + .025, z), accent, collide=None, shadows=False)
            self.solid(g, mf.disc(.49, 12).move(x, top + .031, z), self.ceramic, collide=None, shadows=False)
        world = g.point((x, top, z))
        self.fixtures.append((float(world[0]), float(world[2]), r + 1.25))

    def station(self, x, z):
        self.reserve(x, z, 3.8, 3.8)
        floor = float(self.t.height_at(x, z))
        rim_heights = [self.land_y(x + dx, z + dz) for dx, dz in ((-1.5, 0), (1.5, 0), (0, -1.5), (0, 1.5))]
        top = max(rim_heights + [floor]) + .17
        bottom = min(rim_heights + [floor]) - .18
        self.solid(self.scene, mf.cylinder(1.56, top - bottom, 16).move(x, bottom, z), self.iron, shadows=False)
        self.scene.health_station((x, top + .02, z), radius=1.13, model=False)
        if not self.blockout:
            self.solid(self.scene, mf.ring(1.28, 1.04, 20).move(x, top + .026, z), self.med, collide=None, shadows=False)
            self.solid(self.scene, mf.disc(.5, 10).move(x, top + .028, z), self.ceramic, collide=None, shadows=False)
        self.fixtures.append((x, z, 2.65))

    def cache(self, x, z, y=None):
        if y is None:
            local = [self.land_y(x + 2.2 * math.cos(a), z + 2.2 * math.sin(a))
                     for a in np.arange(8) * math.tau / 8]
            y = max(local + [self.land_y(x, z)]) + .10
        self.scene.loot((x, y, z))
        self.fixtures.append((x, z, 2.25))
        if not self.blockout and abs(y - self.land_y(x, z)) <= .36:
            self.inlay(x, z, 1.65, 1.65, 45, self.ceramic)

    def ffa_spawns(self):
        for i, z in enumerate(FFA_Z):
            for j, x in enumerate(FFA_X):
                sign = 1 if (i + j) % 2 == 0 else -1
                g = self.scene.group((x, -.16, z), yaw=0 if sign == 1 else 180)
                self.tag['slab'].append((self.box(g, (0, 0, .6), (7.8, .33, 8.8), self.ash, bevel=.032), 0 if sign == 1 else 180, (x, z)))
                self.tag['booth'].append(self.box(g, (0, .18, -2.84), (7.2, 3.65, 1.22), self.ash, bevel=.09))
                self.box(g, (0, 3.64, -2.84), (7.55, .26, 1.52), self.ceramic, bevel=.04)
                self.box(g, (-3.35, .13, -1.0), (1.2, 2.45, 4.3), self.clay, bevel=.08)
                self.box(g, (3.35, .13, -1.0), (1.2, 1.24, 4.3), self.clay, bevel=.08)
                g.spawn((0, .36, .5), 0)
                if not self.blockout:
                    self.box(g, (0, 1.08, -2.20), (3.08, .35, .48), self.iron, bevel=.07)
                    self.box(g, (0, .17, 2.10), (1.1, .036, 2.4), self.teal if x < 0 else self.amber, shadows=False, collide=None)

    def baffle(self, x, z, w, length, h, yaw, district, seed):
        rng = random.Random(seed)
        base = min(self.land_y(x + dx, z + dz) for dx in (-w * .49, 0, w * .49)
                   for dz in (-length * .52, 0, length * .52)) - .28
        g = self.scene.group((x, base, z), yaw=yaw)
        muted = self.clay if district in ('kiln', 'cinder') else self.ash
        cap = self.ceramic if district in ('kiln', 'sieve') else muted
        trim = self.amber if district in ('kiln', 'cinder') else self.teal
        ridge_x = rng.choice((-1, 1))
        # Load-bearing wings leave a wide shaded opening between them.
        thick = min(w * .81, 10.4)
        for sign in (-1, 1):
            dz = sign * (length * .334)
            foot = -ridge_x * (w * .064) if sign == -1 else ridge_x * (w * .064)
            profile = [(-thick * .62, 0), (thick * .60, 0), (thick * .48, h + .10),
                       (-thick * .42, h + .10), (-thick * .54, h * .49)]
            support = mf.extrude_xy(profile, length * .305).box_uv().move(foot, 0, dz)
            support.color(rng.uniform(.89, 1.07), rng.uniform(.90, 1.05), .98)
            self.tag['support'].append((self.solid(g, support, muted), district, yaw))
        roof = mf.box(w, .62, length).move(0, h, 0)
        self.tag['roof'].append((self.solid(g, roof, cap, collide='box', hung=True), district, yaw, w, length, (x, z), h))
        rail_x = ridge_x * (w * .19)
        rail = mf.box(1.18, 2.28, length * .91).move(rail_x, h + .59, 0)
        self.tag['rail'].append((self.solid(g, rail, muted, collide='box'), district, yaw))
        # A ground-level duff wall and graspable lip continue the line through the opening.
        middle = rng.uniform(-.86, .86)
        self.box(g, (rail_x, -.07, middle), (1.82, 2.72, length * .48), muted)
        step_x = rail_x - ridge_x * 1.17
        self.solid(g, mf.box(1.12, 1.30, length * .62).move(step_x, h + .58, length * .02), cap)
        self.box(g, (rail_x - ridge_x * .35, 1.30, middle), (2.25, .20, length * .37), cap, collide='mesh' )
        if self.blockout:
            return
        if district not in self.joint_examples and abs(x) < 153 and abs(z) < 153:
            self.joint_examples.add(district)
            dz = -length * .334
            foot = -ridge_x * w * .064
            xx = foot - thick * .60
            spot = g.point((xx, 0, dz + .61))
            floor = self.land_y(spot[0], spot[2])
            eye = g.point((xx - 2.15, 1.42, dz + 1.08))
            self.shot(f'joint-foot-{district}', eye, (spot[0], floor + .11, spot[2]), fov=65)
            xx = foot - thick * .42
            self.shot(f'joint-eave-{district}', g.point((xx - 2.35, h - .92, dz + .95)),
                      g.point((xx, h + .01, dz)), fov=64)
        if seed in self.showpiece_ribs:
            self.yard_machine(g, w, length, h, ridge_x, district, self.showpiece_ribs[seed])
        # One assembly type per yard. Colour follows the long bands seen from the air.
        if district == 'sieve':
            for dz in (-length * .32, -length * .14, length * .12, length * .38):
                self.box(g, (-ridge_x * .81, h + .57, dz), (w * .82, .32, .57), self.iron, collide='mesh')
            for dz in (-length * .36, length * .36):
                self.box(g, (-ridge_x * (w * .47), h - .29, dz), (1.04, .46, length * .23), trim, collide='mesh' )
        elif district == 'kiln':
            for dx, height in ((-w * .18, 2.2), (w * .14, 3.1)):
                self.box(g, (dx, h + .56, length * .24), (2.45, height, length * .36), self.clay, collide='mesh' )
                self.box(g, (dx, h + .58 + height, length * .24), (2.65, .19, length * .37), cap, collide='mesh' )
            self.box(g, (rail_x, h + 2.85, 0), (.92, .13, length * .72), trim, collide='mesh' )
        else:
            self.box(g, (0, h + .52, -length * .365), (w * .84, .30, .95), trim, collide='mesh' )
            self.box(g, (rail_x, h + 2.85, 0), (.99, .15, length * .69), cap, collide='mesh' )
        if seed % 3 == 0:
            a = g.point((-ridge_x * (w / 2 + 1.5), 0, length * .34))
            self.inlay(a[0], a[2], 1.26, length * .21, yaw, self.clay)

    def yard_machine(self, g, w, length, h, ridge, district, index):
        top = h + .62
        if district == 'sieve':
            # Three quench manifolds give the west yard a porous silhouette.
            points = ((-w * .38, top - .13, 1), (-w * .27, top + 5.7, -.4),
                      (w * .17, top + 10.7 + index * .65, -2.8),
                      (w * .41, top + 8.8 + index * .65, -5.7))
            self.yard_targets[index] = g.point(points[2])
            for dz in (-2.7, 2.7):
                path = [(x, y, z + dz) for x, y, z in points]
                self.solid(g, mf.tube(path, 1.2, seg=10).box_uv(), self.teal)
                self.box(g, (points[0][0], top - .12, points[0][2] + dz), (3.1, .49, 3.1), self.iron, bevel=.09)
            for i in (1, 2):
                x, y, z = points[i]
                self.solid(g, mf.beam((x, y - .1, z - 2.95), (x, y - .1, z + 2.95), .61, .8),
                           self.iron, collide='mesh', hung=True)
            self.shot(f'joint-manifold-{index}', g.point((-w * .44, top + 1.3, 3.7)),
                      g.point((points[0][0], top + .2, 3.7)), fov=68)
        else:
            # The hot side has capped refractory stacks of different heights.
            stack_h = (9.5, 13.6, 7.7)[index % 3]
            x = -ridge * w * .255
            z = -length * .16
            self.yard_targets[index] = g.point((x, top + stack_h * .75, z))
            foot = mf.cylinder(3.13, .82, 12, r_top=2.91).move(x, top - .09, z)
            self.solid(g, foot, self.iron)
            shaft = mf.cylinder(2.9, stack_h, 12, r_top=1.91).box_uv().move(x, top + .65, z)
            self.solid(g, shaft, self.clay)
            for k in (0, 1, 2):
                dy = stack_h * (.26 + .29 * k)
                radius = lerp(2.9, 1.91, dy / stack_h)
                self.solid(g, mf.cylinder(radius + .13, .39, 12).move(x, top + .62 + dy, z), self.ceramic)
            self.solid(g, mf.cylinder(2.18, .50, 12).move(x, top + .62 + stack_h, z), self.iron)
            self.solid(g, mf.cylinder(1.92, .28, 12, r_top=1.47).move(x, top + 1.08 + stack_h, z), self.amber)
            self.shot(f'joint-stack-{index}', g.point((x - ridge * 3.4, top + 1.6, z + 2.5)),
                      g.point((x - ridge * 2.1, top + .44, z + 1.2)), fov=64)

    def build_baffles(self):
        rng = random.Random(2401)
        offsets = (-6, 2, 4, -6, 2, 4, -5, 2, -2, -5, 2, 6, -5, 4, -2, 3, -1)
        for col, x0 in enumerate(range(-200, 201, 25)):
            for row in range(13):
                zz = -197 + row * 32 + 4.7 * math.sin(col * .73 + row * .55) + offsets[col]
                xx = x0 + 3 * math.sin(row * .82 + col * .66) + rng.uniform(-1.3, 1.3)
                d = rng.uniform(20.5, 26.3)
                w = rng.uniform(10.5, 13.5)
                taper = math.sin(row * .94 - col * .56)
                yaw = rng.uniform(-9, 9) + 9 * taper
                if not self.clear(xx, zz, w * .48 + d * abs(math.sin(math.radians(yaw))) * .52 + .5, d * .52 + .5):
                    continue
                if abs(zz) + d * .54 > EDGE - 2 or abs(xx) + w * .56 > EDGE - 2:
                    continue
                if xx < -57 and -92 < zz < 92:
                    district = 'sieve'
                elif xx > 49 and -84 < zz < 104:
                    district = 'kiln'
                elif zz < -80:
                    district = 'cinder'
                else:
                    district = 'needle'
                h = rng.uniform(4.7, 9.6) + (1.9 if district in ('sieve', 'kiln') else 0)
                self.baffles.append((xx, zz, w, d, h, yaw, district, col * 71 + row))
        for index, (x, z) in enumerate(((-101, -28), (-102, 10), (-132, 19),
                                              (105, -23), (104, 26), (130, 40))):
            district = 'sieve' if index < 3 else 'kiln'
            available = [row for row in self.baffles if row[6] == district and row[7] not in self.showpiece_ribs]
            near = min(available, key=lambda row: (row[0] - x) ** 2 + (row[1] - z) ** 2)
            self.showpiece_ribs[near[7]] = index
        self.add_caches()
        occupied = self.rects.copy()
        for x, z, w, d, h, yaw, district, seed in self.baffles:
            self.baffle(x, z, w, d, h, yaw, district, seed)
            self.reserve(x, z, w * .48 + d * abs(math.sin(math.radians(yaw))) * .52, d * .55)
        if not self.blockout:
            self.surface_detail(occupied)

    def add_caches(self):
        # Alternate off-axis relay sites among the ribs. Keep the lane to each
        # cache clear of later fixtures and outside the support wings.
        for x0 in range(-195, 196, 38):
            for z0 in range(-193, 194, 36):
                candidates = [(x0 + dx, z0 + dz) for dx, dz in
                              ((0, 0), (4, 0), (-5, -3), (0, 6), (0, -7), (6, 5), (-7, 5), (-9, 0), (10, 0))]
                for x, z in candidates:
                    if not self.clear(x, z, 2.5, 2.5):
                        continue
                    if any(math.hypot(x - a, z - b) < r + 2.6 for a, b, r in self.fixtures):
                        continue
                    if any(abs(x - a) < w * .53 + d * abs(math.sin(math.radians(yaw))) * .57 + 2.9 and
                           abs(z - b) < d * .55 + 2.9 for a, b, w, d, _, yaw, _, _ in self.baffles):
                        continue
                    self.cache(x, z)
                    break

    def surface_detail(self, protected):
        rng = random.Random(931)
        for i, (x, z, w, d, h, yaw, district, seed) in enumerate(self.baffles):
            if district not in ('kiln', 'sieve') and i % 3 != 0:
                continue
            for side in (-1, 1):
                if (i + side) % 3 == 0:
                    continue
                a = x + (w * .54 + rng.uniform(1.1, 1.7)) * side
                b = z + rng.uniform(-d * .29, d * .29)
                if any(abs(a - f) < rx + 1.5 and abs(b - e) < rz + 1.5 for f, e, rx, rz in protected):
                    continue
                if any(math.hypot(a - f, b - e) < r + 1.5 for f, e, r in self.fixtures):
                    continue
                self.inlay(a, b, .5 + (i % 4) * .34, 3.2 + rng.uniform(0, 2.2), yaw,
                           self.ash if side == 1 else self.clay)

    def relay_cover(self):
        # The secondary cross ribs sit between the main runs. Their gaps shift
        # in each row so the lanes offer a continuous route with no straight shots.
        for row, z0 in enumerate(range(-200, 201, 25)):
            for col, x0 in enumerate(range(-188, 189, 25)):
                if (row * 2 + col) % 11 == 0:
                    continue
                x = x0 + 2.5 * math.sin(.73 * row + 1.31 * col)
                z = z0 + 4.2 * math.sin(1.33 * row + .77 * col)
                if not self.clear(x, z, 4.4, 2.0):
                    continue
                if any(math.hypot(x - a, z - b) < r + 4.45 for a, b, r in self.fixtures):
                    continue
                h = 2.86 if (row + 2 * col) % 4 < 2 else 1.40
                y = min(self.land_y(x + dx, z + dz) for dx in (-3.6, 0, 3.6)
                        for dz in (-1.2, 0, 1.2)) - .13
                m = self.clay if x > 0 else self.ash
                g = self.scene.group((x, y, z), yaw=11 * math.sin(row + col))
                self.tag['relay'].append((self.box(g, (0, 0, 0), (7.2, h, 1.62), m), 11 * math.sin(row + col), h, (x, z)))
                self.box(g, (0, h - .12, 0), (7.46, .27, 1.81), self.ceramic, collide='mesh' )
                if h > 2:
                    self.box(g, (0, 1.13, -.86), (6.1, .27, .61), self.iron, collide='mesh' )
                self.reserve(x, z, 4.1, 1.9)

    def outer_spurs(self):
        # Short stone ridges interrupt the long outside lanes where the array
        # runs out. Their width cuts the straight shot while leaving a path on
        # both sides of the basalt buttress.
        for lane, x0 in enumerate((-190, -161, -137, 137, 161, 189)):
            for row, z0 in enumerate((-176, -132, -84, -33, 13, 61, 109, 157, 198)):
                if (lane + 2 * row) % 5 == 0:
                    continue
                z0 += 7 * math.sin(lane * 1.08 + row * .9)
                for dx, dz in ((0, 0), (0, 5), (0, -5), (0, 9), (0, -9), (2, 0), (-2, 0)):
                    x, z = x0 + dx, z0 + dz
                    if not self.clear(x, z, 4.75, 2.7):
                        continue
                    if any(math.hypot(x - a, z - b) < r + 4.75 for a, b, r in self.fixtures):
                        continue
                    yaw = 18 * math.sin(lane * 2 + row)
                    bottom = min(self.land_y(x + off_x, z + off_z) for off_x in (-4.7, 0, 4.7)
                                 for off_z in (-2.3, 0, 2.3)) - .2
                    h = 2.77 + .62 * abs(math.sin(row + lane * .63))
                    profile = [(-4.51, 0), (4.33, 0), (4.20, h * .80), (1.12, h),
                               (-.56, h - .40), (-3.89, h * .94)]
                    mesh = mf.extrude_xy(profile, 2.42).rotate(y=yaw).move(x, bottom, z)
                    mesh.color(1.0, .92 + .06 * (row % 3) / 2, .93)
                    self.solid(self.scene, mesh, self.rock)
                    self.reserve(x, z, 4.75, 2.7)
                    break

    def warmup(self):
        x, z = WARMUP
        self.box(self.scene, (x, -.34, z), (17.6, .47, 20.0), self.ash, bevel=.045)
        self.scene.warmup((x, .17, z), yaw=0)
        if not self.blockout:
            for dx in (-8.15, 8.15):
                self.box(self.scene, (x + dx, .11, z - 2.0), (.84, 1.27, 12.8), self.clay, bevel=.055)
                self.box(self.scene, (x + dx, 1.34, z - 2.0), (1.02, .16, 12.5), self.ceramic, bevel=.035)
                self.box(self.scene, (x + dx * .85, .12, z - 2.0), (.31, .035, 12.5), self.teal, shadows=False)
        self.scene.route((x, .13, z - 6), (x, .13, z + 8), width=8)
        if not self.blockout:
            self.shot('joint-warmup-slab', (x + 6.8, 1.54, z + 9.9), (x + 7.8, .22, z + 8.1), fov=66)

    def capture_manifest(self, folder, *, mode):
        from mapforge.mapdata import MapData

        md = MapData(str(folder))
        cb = md.collision_bvh()
        rb = md.render_bvh()

        def supported(position):
            origin = np.asarray(position, dtype=float) + [0, 1.8, 0]
            hit, tri, _, _ = cb.intersect([origin], [[0, -1, 0]], 4.3)
            if tri[0] < 0 or cb.fn[tri[0], 1] < .7:
                return None
            floor = origin[1] - hit[0]
            if floor > position[1] + .42:
                return None
            return np.array([origin[0], floor + 1.7, origin[2]])

        def eye(name, x, z, target, fov=64):
            floor = self.land_y(x, z)
            self.shot(name, (x, floor + 1.7, z), target, fov=fov)

        def yard_view(name, indices, azimuth):
            alternatives = []
            for i in indices:
                target = np.asarray(self.yard_targets[i])
                for radius in (22, 29, 36):
                    for shift in range(-72, 73, 12):
                        a = math.radians(azimuth + shift)
                        x, _, z = target + [radius * math.sin(a), 0, radius * math.cos(a)]
                        p = np.array([x, self.land_y(x, z) + 1.7, z])
                        scenic = target - [0, 3.4, 0]
                        deltas = np.array([scenic, target + [3.1, 0, 0], target + [-2.7, 0, 0]]) - p
                        dist = np.linalg.norm(deltas, axis=1)
                        hit, tri, _, _ = rb.intersect(np.tile(p, (3, 1)), deltas / dist[:, None], dist - 2.9)
                        score = 16 * (tri < 0).sum() + min(12, hit[0] if tri[0] >= 0 else 12) - abs(shift) / 24
                        alternatives.append((score, p, scenic))
            _, p, target = max(alternatives, key=lambda entry: entry[0])
            self.shot(name, p, target, fov=65)

        def around(name, position, distance, fov):
            p = np.asarray(position, dtype=float)
            target = p + [0, .14, 0]
            for radius in (distance, distance * .81, distance * .67):
                base = math.atan2(-p[0], -p[2])
                for turn in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6):
                    a = base + turn * math.tau / 12
                    pos = p + [radius * math.sin(a), 0, radius * math.cos(a)]
                    camera = supported(pos)
                    if camera is None:
                        continue
                    d = camera - target
                    dist = np.linalg.norm(d)
                    _, obstruction, _, _ = rb.intersect([target], [d / dist], dist - .12)
                    if obstruction[0] < 0:
                        self.shot(name, camera, target, fov=fov)
                        return
            self.shot(name, p + [0, 2.1, 0], target, fov=75)

        if mode == 'joints':
            shots = [row for row in self.shots if row['name'].startswith(('joint-foot-', 'joint-eave-'))]
            self.shots = shots
            for label, rows in (('pad', self.scene.pads), ('station', self.scene.stations)):
                for index, mark in enumerate(rows):
                    p = np.asarray(mark['position'])
                    rim = mark['radius'] + (.52 if label == 'pad' else .43)
                    a = math.atan2(-p[0], -p[2])
                    for turn in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6):
                        b = a + turn * math.tau / 12
                        direction = np.array([math.sin(b), 0, math.cos(b)])
                        camera = supported(p + direction * (rim + 1.38))
                        target = p + direction * rim - [0, .12, 0]
                        if camera is None:
                            continue
                        delta = camera - target
                        distance = np.linalg.norm(delta)
                        _, ids, _, _ = rb.intersect([target], [delta / distance], distance - .1)
                        if ids[0] < 0:
                            self.shot(f'rim-{label}-{index:02d}', camera, target, fov=74)
                            break
                    else:
                        around(f'rim-{label}-{index:02d}', p, rim + 1.38, 74)
            self.shot('sun-bearing-119', (-8, 50, 49), yaw=119, pitch=-12, fov=72)
            return {'version': 1, 'width': 1600, 'height': 900, 'shots': self.shots}
        self.shots = [row for row in self.shots if not row['name'].startswith(('joint-foot-', 'joint-eave-'))]
        eye('preview', *WARMUP, (0, 22, 0), 57)
        eye('scrolls-at-the-mouth', 0, -15, (0, 19, 19), 90)
        eye('scrolls-across-the-course', -16, -113, (0, 22, 0), 57)
        eye('scrolls-from-the-north', 9, 54, (0, 18, 0), 69)
        self.shot('courtyard-overlook', (112, 103, -141), (0, 10, 0), fov=64)
        self.shot('sunward-glide', (-9, 53, 51), (76, 35, -2), fov=75)
        self.shot('inbound-glide', (-18, 55, -103), (12, 14, 7), fov=68)
        self.shot('west-lip-perch', (-64, 45.0, 19), (-110, 3, -14), fov=65)
        yard_view('sieve-yard', (0, 1, 2), 135)
        yard_view('kiln-steps', (3, 4, 5), 125)
        eye('warmup-hero', *WARMUP, (0, 21, 0), 61)
        if mode == 'sample':
            names = {'preview', 'scrolls-at-the-mouth', 'courtyard-overlook', 'sieve-yard', 'kiln-steps',
                     'warmup-hero', 'joint-scroll-1-1', 'joint-manifold-0', 'deck-1-exit', 'deck-2-approach'}
            return {'version': 1, 'width': 1600, 'height': 900,
                    'shots': [row for row in self.shots if row['name'] in names]}

        for index, p in enumerate(self.scene.ffa):
            self.shot(f'ffa-{index:02d}', np.asarray(p['position']) + [0, 1.67, 0], yaw=p['yaw'], fov=83, pitch=3)
        for team, points in self.scene.teams.items():
            for index, p in enumerate(points):
                self.shot(f'team-{team}-{index:02d}', np.asarray(p['position']) + [0, 1.67, 0],
                          yaw=p['yaw'], fov=83, pitch=3)
        for index, point in enumerate(self.scene.caches):
            around(f'cache-{index:03d}', point['position'], 3.8, 68)
        for name, rows, distance in (('pad', self.scene.pads, 5.2), ('station', self.scene.stations, 3.7)):
            for index, point in enumerate(rows):
                p = np.asarray(point['position'])
                around(f'{name}-{index:02d}', p, distance, 72)
                around(f'joint-{name}-{index:02d}', p, 2.45, 78)
        for axis, sign, along, name in ((0, -1, 42, 'west'), (0, 1, -89, 'east'),
                                       (2, -1, 74, 'south'), (2, 1, -74, 'north')):
            p = [along, 0, along]
            p[axis] = sign * 211
            floor = self.land_y(p[0], p[2])
            p[1] = floor + 1.7
            self.shot(f'edge-{name}', p, yaw=(90 if sign > 0 else 270) if axis == 0 else (0 if sign > 0 else 180),
                      fov=75)
        return {'version': 1, 'width': 1600, 'height': 900, 'auto': True, 'shots': self.shots}

    def build(self):
        self.team_deck(1, 1)
        self.team_deck(2, -1)
        self.ffa_spawns()
        self.warmup()
        self.build_hero()
        for x, z in ((-100, -1), (99, 0), (-63, -77), (62, 84), (-62, 81), (60, -80)):
            self.station(x, z)
        self.build_baffles()
        self.relay_cover()
        self.outer_spurs()
        if PROOF:
            self.scene.bake_ao(rays=8, radius=3.2, strength=.58, floor=.52)
        return self.scene


def blockout_shots():
    return [
        {'name': 'top', 'position': [0, 240, 0], 'pitch': 90, 'yaw': 0, 'ortho': True,
         'orthoSize': 222, 'width': 960, 'height': 960},
        {'name': 'south-route', 'position': [-16, 1.9, -119], 'lookAt': [0, 16, 0], 'fov': 66},
        {'name': 'narrowing', 'position': [4, 1.9, -54], 'lookAt': [0, 10, 1], 'fov': 71},
        {'name': 'pressure-court', 'position': [0, 1.5, -15], 'lookAt': [3, 10, 18], 'fov': 77},
        {'name': 'east-flank', 'position': [108, 1.8, 38], 'lookAt': [66, 6, -25], 'fov': 70},
        {'name': 'north-route', 'position': [17, 1.9, 124], 'lookAt': [1, 16, 0], 'fov': 66},
    ]


def main():
    author = Windseam(False)
    scene = author.build()
    if PROOF:
        scene.build(out_dir=os.environ['COAT_PROOF'], cell=146)
        return
    import windseam_coat as art
    art.finish(author, '--look' in sys.argv, '--install' in sys.argv)


if __name__ == '__main__':
    main()
