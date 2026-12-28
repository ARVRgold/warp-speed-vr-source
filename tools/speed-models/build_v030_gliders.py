#!/usr/bin/env python3
"""Warp Speed 0.3.0: SWITCHBLADE, SLEDGEHAMMER, BATON, AMP STACK and MIC STAND (DELTA stays code-built).

  RUN=campaign/speed/v030/characters/work/run.sh          (memory cap + bake lock, warp_art env)
  $RUN build_v030_gliders.py --only switchblade [--out dir]
Each must read from directly behind at 40 m: steep V, thick T, thin inverted Y with a ribbon, stepped skyline, open Y with cable.
"""
import argparse, hashlib, os, shutil, sys, time
from glider_kit import *

STAGE = '/home/you/ashfall/campaign/speed/v030/gliders/work/stage'
CRIM = col('#B80F2A'); INK = V3(.045, .042, .055); CHROME = V3(.84, .86, .90); IVORY = V3(.90, .87, .80)


def plate(root_le, root_te, tip_le, tip_te, h, part, tag, bow=0., belly=0., nu=14, nv=16, **kw):
    """thin wing between a root chord and a tip chord; s runs leading -> trailing edge, t root -> tip."""
    a, b, c, d = map(A_, (root_le, root_te, tip_le, tip_te))
    def mid(s, t):
        s = A_(s, float)[..., None]; t = A_(t, float)[..., None]; le = a + (c - a) * t; te = b + (d - b) * t; f = np.sin(PI * np.clip(t, 0, 1))
        return le + (te - le) * s + V3(0, 1, 0) * bow * f + V3(0, 0, 1) * belly * f * (1 - 2 * s)
    data = kw.pop('data', {}); data.setdefault('outward', False); return Sheet(mid, h, part, tag, nu=nu, nv=nv, data=data, **kw)


# ================================================================== SWITCHBLADE
def switchblade():
    S = []; R = []
    cy = lambda t: .040 + .030 * np.sin(PI * A_(t)); spine = lambda t: np.stack([0 * A_(t), cy(t), -.62 + 1.52 * A_(t)], -1)
    S.append(tube(spine, A=interp([0, .1, .9, 1], [.030, .040, .040, .028]), Bp=interp([0, .1, .3, .5, .75, .92, 1], [.060, .088, .078, .096, .080, .072, .050]), ref=(0, 1, 0), ex=3.2, nu=16, nv=26, tag='liner', part='Hub'))
    sc = lambda t: np.stack([.054 + 0 * A_(t), cy(.10 + .74 * A_(t)), -.47 + 1.13 * A_(t)], -1)
    R.append(tube(sc, A=interp([0, .5, 1], [.024, .034, .024]), Bp=interp([0, .12, .3, .5, .75, .92, 1], [.050, .074, .062, .080, .066, .060, .040]), ref=(0, 1, 0), ex=3., nu=14, nv=24, tag='scale', part='Hub'))
    for z in (-.40, -.12, .56): R.append(lathe((.076, cy((z + .62) / 1.52), z), (1, 0, 0), [(0, .017), (.014, .016), (.018, .010), (.018, .001)], 'Hub', 'pin', nu=10))
    S.append(lathe((0, .042, .86), (0, .0, 1), [(-.02, .074), (.05, .078), (.075, .060), (.10, .046), (.20, .001)], 'Hub', 'nose', nu=16, nv=12))
    S.append(lathe((0, .042, -.60), (0, 0, -1), [(-.03, .072), (.03, .080), (.055, .060), (.075, .062), (.095, .040), (.17, .001)], 'Hub', 'nose', nu=16, nv=12, data=dict(k=1)))
    S.append(strap([(0, cy(q) + d, -.62 + 1.52 * q) for q, d in ((.12, .088), (.3, .084), (.5, .098), (.66, .104))], lambda P: 0 * P + [0, 1, 0], .016, .010, 'Hub', 'spring', nv=16, nu=8))
    R.append(lathe((.074, .070, .44), (1, 0, 0), [(0, .026), (.010, .026), (.012, .017), (.026, .015), (.030, .001)], 'Hub', 'button', nu=12))
    R.append(lathe((.105, -.030, .27), (0, 1, 0), [(0, .001), (0, .060), (.012, .094), (.020, .104), (.130, .104), (.138, .094), (.150, .060), (.150, .001)], 'Hub', 'disc', nu=24, nv=18))
    # the blade: single edge leading, clipped spine, serrated heel; tilted so its flat shows from behind
    R0, Tp = V3(.105, .045, .27), V3(1.45, .47, -.60); ax = nrm3(Tp - R0); L = np.linalg.norm(Tp - R0); n = nrm3(V3(0, 1, 0) - ax * ax[1]); d0 = np.cross(n, ax); a = np.radians(27); d = d0 * np.cos(a) - n * np.sin(a); nn = np.cross(ax, d) * -1
    le = lambda t: np.interp(t, [0, .06, .12, .35, .60, .80, .92, 1], [.062, .070, .120, .150, .168, .145, .085, .004])
    te = lambda t: np.interp(t, [0, .06, .12, .58, .64, .74, .86, 1], [.062, .070, .125, .150, .150, .088, .040, .002]) + .020 * np.abs(np.mod(t * 27, 1) - .5) * 2 * ((t > .13) & (t < .39))
    def bl(s, t):
        s = A_(s, float); t = np.clip(A_(t, float), 0, 1); w = -le(t) + (le(t) + te(t)) * s
        return R0 + ax * (L * t)[..., None] + d * w[..., None] + nn * (.055 * np.sin(PI * t))[..., None]
    R.append(Sheet(bl, .0125, 'RWing', 'blade', nu=12, nv=58, pu=1.35, pv=30, cluster=0., data=dict(outward=False, crease=22)))
    R.append(lathe(bl(.42, .17) - nn * .03, nn, [(0, .001), (0, .018), (.008, .024), (.052, .024), (.060, .018), (.060, .001)], 'RWing', 'stud', nu=10))
    R += bar(r=.0145); return S + mirrored(R)


def paint_switchblade(c):
    t = c.tag
    if t == 'blade':
        x, y = sheet_uv(c); e = c.s01; v = c.v01; W = c.s.metric_dims[0]; steel = V3(.70, .72, .76); br = c.n(V3(90, 90, 14), 2, 1); c.put(c.ones, steel * (.74 + .34 * br[..., None]), .85, .7); c.neon = 0 * e
        lin = .30 + .030 * np.sin(v * 46) * smooth(.12, .2, v) + .014 * np.sin(v * 131); g = smooth(lin + .012, lin - .012, e); c.put(g, V3(.92, .94, .98), 1, .9); c.height -= g * .0012; c.albedo *= (1 - .45 * np.exp(-((e - lin) / .014) ** 2))[..., None]
        ful = smooth(.035, .028, np.abs(e - .62)) * smooth(.40, .42, v) * smooth(.80, .78, v); solid(c, ful, INK, 0, .4, h=-.004)
        z = smooth(.0, .012, e - lin - .05) * smooth(.43, .44, v + .10 * (e - .5)) * smooth(.735, .725, v + .10 * (e - .5)) * (1 - ful); zone(c, z, 0, .88)
        for q, w in ((.775, .022), (.830, .012)): zone(c, smooth(.0, .012, e - lin - .05) * smooth(w, w - .006, np.abs(v + .10 * (e - .5) - q)), 1, .92)
        root = smooth(.135, .125, v); solid(c, root, GUN, .8, .5); jag = smooth(.395, .385, v) * smooth(.80, .86, e); solid(c, jag, GUN * 1.4, .8, .5)
        slots = (np.abs(np.mod(v * 27, 1) - .5) < .22) * smooth(.60, .62, e) * smooth(.76, .74, e) * (v > .15) * (v < .38); solid(c, slots, V3(.012, .01, .015), 0, .2, h=-.004)
        wear(c, .32, V3(.55, .57, .62), 5, (400, 900)); heat(c, np.exp(-(e / .16) ** 2) * smooth(.10, .3, v) + .75 * np.exp(-((e - .62) / .06) ** 2) * smooth(.40, .46, v) * smooth(.82, .72, v)); dirt(c, .22)
    elif t == 'scale':
        zone(c, c.ones, 0, .86, .7); d1, d2, i = cellular(c.P * V3(16, 16, 9), 3); ck = smooth(.05, .01, d2 - d1); solid(c, ck * .5 * smooth(.4, .6, c.n(7, 3, 2)), INK, 0, .5); w = np.exp(-((np.mod(c.z * 7 + c.y * 5, 1) - .5) / .05) ** 2); zone(c, w * (np.abs(c.z - .24) < .30), 1, .95); c.height += .003 * (1 - w); wear(c, .30, BRASS); dirt(c, .3)
    elif t in ('pin', 'spring', 'stud'): metal(c, BRASS * 1.15, sm=.75, rust=.05); c.metal[:] = .7
    elif t == 'button': solid(c, c.ones, V3(.9, .08, .12), 0, .8); neon(c, smooth(.55, .75, c.v))
    elif t == 'liner': metal(c, STEEL * .8, sm=.6, rust=.15); c.metal[:] = .55; vent = (np.abs(np.mod(c.z * 9, 1) - .5) < .22) * (np.abs(c.x) < .014) * (np.abs(c.z - .2) < .5); solid(c, vent, V3(.02, .015, .02), 0, .2, h=-.004); heat(c, 1. * vent); dirt(c, .4)
    elif t in ('nose', 'disc'):
        metal(c, STEEL * 1.25, sm=.75, rust=.1); c.metal[:] = .8; c.albedo *= (1 - .55 * np.exp(-((np.mod(c.v * 5, 1) - .5) / .06) ** 2))[..., None]
        if t == 'disc': r = np.hypot(c.x - .105, c.z - .27); a = np.arctan2(c.z - .27, c.x - .105); face = np.abs(c.P[..., 1] - .045) > .068; zone(c, face * (np.abs(r - .072) < .012), 1, .92); solid(c, face * (r < .034), BRASS, .7, .7); solid(c, face * (r < .026) * (np.abs(r * np.sin(a - .6)) < .0055), V3(.02, .02, .02), 0, .2, h=-.003); heat(c, .8 * np.exp(-((r - .103) / .010) ** 2) * (np.abs(c.y - .045) < .06))
    else: bar_paint(c, STEEL * 1.2, CRIM)


def bar_paint(c, tube_col, grip_col, chrome=.8):
    if c.tag == 'grip': leather(c, grip_col, sm=.4, wear=.6); w = np.mod(c.vv / .016 + c.u, 1); c.height += .0016 * np.abs(w - .5); c.albedo *= (1 - .5 * np.exp(-((w - .5) / .09) ** 2))[..., None]
    else: metal(c, tube_col, sm=.7, rust=.12); c.metal[:] = chrome; dirt(c, .25)


# ================================================================== SLEDGEHAMMER
def sledgehammer():
    S = []; R = []
    a, b = V3(.14, .075, .04), V3(1.33, .010, -.20); fr = K.axis_frame(b - a, (0, 0, 1))
    R.append(arc(Sweep(line_center(a, b), fr, interp([0, .5, .92, 1], [.47, .43, .385, .36]), interp([0, 1], [.084, .072]), ex=const(7.), cap=(.005, .005), capfrac=(.03, .03), nu=28, nv=12, tag='slab', part='RWing', data=dict(crease=30))))
    R.append(arc(Sweep(line_center(V3(1.315, .010, -.20), V3(1.435, .004, -.224)), fr, const(.44), interp([0, .15, .85, 1], [.118, .130, .130, .116]), ex=const(5.), cap=(.012, .016), capfrac=(.12, .14), nu=26, nv=10, tag='tiphead', part='RWing', data=dict(crease=30))))
    R.append(tube(polyline([(.20, .075, .51), (.62, .052, .42), (1.30, .012, .155)], 2), A=.034, ref=(0, 1, 0), nu=10, nv=12, tag='bumper', part='RWing'))
    for x in (.36, .68, 1.0): R.append(box(V3(x, .075 - .055 * (x - .14), .50 - .245 * (x - .14) / 1.19 * 1.0), (.052, .096, .085), None, 'RWing', 'clamp', ex=5, nu=10, nv=4))
    for x, z in ((.40, .22), (.40, -.22), (1.10, .02), (1.10, -.33)):
        for sg in (-1, 1): R.append(lathe(V3(x, .075 - .055 * (x - .14) + sg * .070, z), (0, sg, 0), [(0, .030), (.018, .030), (.024, .024), (.024, .001)], 'RWing', 'bolt', nu=6, data=dict(k=1 if sg > 0 else 0)))
    # the safe
    S.append(arc(Sweep(line_center(V3(0, .085, -.34), V3(0, .085, .60)), K.axis_frame([0, 0, 1], [1, 0, 0]), const(.215), const(.150), ex=const(8.), cap=(.012, .012), capfrac=(.04, .04), nu=28, nv=10, tag='safe', part='Hub', data=dict(crease=30))))
    S.append(lathe((0, .085, .605), (0, 0, 1), [(0, .134), (.030, .134), (.040, .124), (.040, .105), (.030, .098), (.030, .040), (.060, .036), (.066, .028), (.066, .001)], 'Hub', 'door', nu=28, nv=20, data=dict(ts=1.2)))
    for k in range(3): q = PI / 2 + 2 * PI * k / 3; S.append(tube(line_center(V3(0, .085, .668), V3(.105 * np.cos(q), .085 + .105 * np.sin(q), .690)), A=.0105, ref=(0, 0, 1), nu=8, nv=3, tag='wheel', part='Hub'))
    S.append(tube(lambda t: np.stack([.108 * np.cos(2 * PI * A_(t)), .085 + .108 * np.sin(2 * PI * A_(t)), .690 + 0 * A_(t)], -1), A=.0125, ref=(0, 0, 1), ring=True, nu=8, nv=26, tag='wheel', part='Hub', data=dict(k=1)))
    S.append(lathe((0, -.060, .02), (0, -1, 0), [(0, .112), (.016, .112), (.024, .102), (.024, .060), (.034, .054), (.058, .046), (.062, .038), (.062, .001)], 'Hub', 'dial', nu=30, nv=16, data=dict(ts=1.4)))
    # haft and the hammer head standing on the tail
    S.append(tube(line_center(V3(0, .085, -.32), V3(0, .140, -.70)), A=.056, ref=(0, 1, 0), nu=12, nv=6, tag='haft', part='Hub'))
    S.append(Sweep(line_center(V3(0, -.08, -.80), V3(0, .50, -.86)), K.axis_frame([0, .58, -.06], [1, 0, 0]), interp([0, .5, 1], [.118, .104, .118]), interp([0, .5, 1], [.150, .134, .150]), ex=const(3.6), cap=(.01, .01), capfrac=(.04, .04), nu=24, nv=12, tag='hammer', part='Hub', data=dict(crease=30)))
    for y0, y1, z in ((-.155, -.070, -.795), (.490, .600, -.862)): S.append(Sweep(line_center(V3(0, y0, z), V3(0, y1, z - .006)), K.axis_frame([0, 1, 0], [1, 0, 0]), const(.150), const(.182), ex=const(3.6), cap=(.014, .014), capfrac=(.14, .14), nu=24, nv=8, tag='face', part='Hub', data=dict(k=int(y0 > 0), crease=30)))
    S.append(lathe((0, .150, -.94), (0, 0, -1), [(0, .064), (.020, .064), (.030, .050), (.030, .001)], 'Hub', 'cap', nu=16))
    R += bar(r=.020); return S + mirrored(R)


def riv(c, x, y, step, r=.010, m=None, colr=None):
    """painted dome rivets on a metric grid"""
    q = np.hypot(np.mod(x, step) - step / 2, y); k = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1)); m = 1. if m is None else m; c.albedo *= (1 - .55 * m * smooth(r * 1.8, r, q) * (q >= r))[..., None]; solid(c, m * (q < r), (STEEL if colr is None else colr) * (.55 + .75 * k[..., None]), .6, .6); c.height += m * k * .004


def paint_sledgehammer(c):
    t = c.tag; x, y, z = c.x, c.y, c.z; iron = V3(.17, .175, .195)
    if t == 'slab':
        metal(c, iron * 1.2, sm=.5, rust=.35); c.metal[:] = .25; u = np.mod(c.u * 4 + .5, 4); top = np.abs(np.abs(np.mod(c.u, 1) - .5) - .25) < .17; zf = .04 - .2017 * (x - .14); q = (z - zf) / np.interp(x, [.14, .735, 1.235, 1.33], [.47, .43, .385, .36])
        flat_ = (np.abs(q) < .86); lead = q > .86; trail = q < -.86
        zone(c, flat_ * smooth(.235, .245, x) * smooth(1.055, 1.045, x), 0, .84); hz = stripes(x + z * .9, .15, .5, .02) * smooth(1.075, 1.085, x); solid(c, flat_ * smooth(1.075, 1.085, x), INK, 0, .4); zone(c, flat_ * hz, 1, .92)
        for s0 in (.24, .52, .80, 1.065): d = np.abs(x - s0); solid(c, flat_ * smooth(.010, .007, d), V3(.03, .028, .03), 0, .3, h=-.004); riv(c, z + .5, np.abs(d - .030), .085, .0105, flat_)
        for e in (-.78, .78): riv(c, x, (q - e) * .40, .07, .0095, flat_)
        dent = smooth(.35, .0, np.hypot(x - .66, z - .10) / .30); c.height -= dent * .010; vent = trail * (np.abs(np.mod(x * 3.4, 1) - .5) < .36) * (np.abs(y - (.075 - .055 * (x - .14))) < .036) * (x > .24) * (x < 1.28); solid(c, vent, V3(.03, .015, .012), 0, .2); heat(c, vent * 1.); heat(c, .55 * flat_ * np.exp(-((np.abs(x - .52) - 0) / .016) ** 2) + .55 * flat_ * np.exp(-((x - .80) / .016) ** 2))
        wear(c, .55, STEEL * .8, 7, (25, 90)); dirt(c, .5)
    elif t in ('tiphead', 'face', 'hammer'):
        metal(c, STEEL * (1.15 if t != 'hammer' else .75), sm=.62, rust=.3, dent=1.); c.metal[:] = .55
        if t == 'hammer': b = np.abs(y - .22) < .085; zone(c, b, 0, .84); [zone(c, np.abs(y - q) < .014, 1, .92) for q in (.115, .325)]; riv(c, c.uu, y - .285, .06, .009); riv(c, c.uu, y - .155, .06, .009); slot = (np.abs(np.mod(y * 22, 1) - .5) < .25) * (np.abs(y - .42) < .055) * (np.abs(x) < .07); solid(c, slot, V3(.03, .015, .012), 0, .2, h=-.004); heat(c, 1. * slot)
        if t == 'face': r = c.v if c.data['k'] == 0 else 1 - c.v; m = c.v > .82 if c.data['k'] else c.v < .18; heat(c, smooth(.30, .05, 1 - c.v if c.data['k'] else c.v)); c.put(m, STEEL * 1.7, .8, .8)
        if t == 'tiphead': heat(c, .9 * smooth(.80, .97, c.v)); zone(c, np.abs(c.v - .30) < .045, 1, .92)
        wear(c, .4, STEEL * 1.5, 9, (20, 80)); dirt(c, .45)
    elif t == 'safe':
        zone(c, c.ones, 0, .78, .5); [solid(c, np.abs(z - q) < .007, V3(.03, .03, .03), 0, .3, h=-.004) for q in (-.16, .22, .50)]; riv(c, c.uu, np.minimum(np.abs(z - .47), np.abs(z + .30)), .062, .0095); solid(c, (z > .52), iron * 1.3, .4, .5); wear(c, .6, STEEL * .8, 3, (25, 90)); dirt(c, .5)
    elif t == 'door': metal(c, STEEL * 1.2, sm=.72, rust=.12); c.metal[:] = .7; a = np.arctan2(y - .085, x); r = np.hypot(y - .085, x); solid(c, (np.abs(np.mod(a / (2 * PI) * 10, 1) - .5) < .11) * (np.abs(r - .115) < .009), INK, 0, .3); heat(c, .9 * np.exp(-((r - .098) / .010) ** 2)); dirt(c, .3)
    elif t == 'dial':
        r = np.hypot(x, z - .02); a = np.arctan2(z - .02, x); solid(c, c.ones, INK, 0, .6); f = c.v > .2; tk = f * (np.abs(r - .086) < .012) * (np.abs(np.mod(a / (2 * PI) * 40, 1) - .5) < .13); solid(c, tk, IVORY, 0, .5); solid(c, f * (np.abs(r - .080) < .018) * (np.abs(np.mod(a / (2 * PI) * 8, 1) - .5) < .045), IVORY, 0, .5); metal(c, STEEL * 1.3, smooth(.058, .055, r), sm=.7); c.albedo *= (1 - .5 * (np.abs(np.mod(a / (2 * PI) * 24, 1) - .5) < .2) * (np.abs(r - .050) < .006))[..., None]; zone(c, (np.abs(r - .107) < .006), 1, .95); zone(c, (r < .036) * (np.abs(r * np.sin(a - .8)) < .006) * (np.cos(a - .8) > 0), 1, .95)
    elif t in ('wheel', 'bumper'): zone(c, c.ones, 1, .90, .6); wear(c, .6, STEEL, 4, (25, 90)); dirt(c, .35)
    elif t == 'haft': solid(c, c.ones, V3(.40, .25, .12), 0, .4); g = c.n(V3(70, 70, 6), 3, 1); c.albedo *= (.6 + .7 * g)[..., None]; dirt(c, .5)
    elif t in ('bolt', 'clamp', 'cap'): metal(c, STEEL * .85, sm=.6, rust=.35); c.metal[:] = .5; dirt(c, .4)
    else: bar_paint(c, STEEL, V3(.16, .10, .05), .5)


# ================================================================== BATON
def baton():
    S = []; R = []; o = V3(0, .025, 0); Z = (0, 0, 1)
    S.append(lathe(o, Z, [(-.74, .040), (.40, .034), (1.33, .013), (1.34, .001)], 'Hub', 'rod', nu=14, nv=16))
    S.append(ellipsoid(o + V3(0, 0, 1.365), .026, .044, .026, axis=Z, e1=(1, 0, 0), nu=12, nv=10, tag='gold', part='Hub', data=dict(k=0)))
    S.append(lathe(o, Z, [(-.56, .038), (-.44, .062), (-.10, .076), (.20, .070), (.46, .036)], 'Hub', 'fairing', nu=20, nv=16))
    S.append(lathe(o, (0, 0, -1), [(.62, .040), (.70, .058), (.80, .086), (.90, .088), (1.0, .064), (1.04, .052)], 'Hub', 'handle', nu=20, nv=16))
    S.append(lathe(o, (0, 0, -1), [(1.02, .050), (1.05, .046), (1.17, .092), (1.18, .088), (1.10, .046), (1.08, .001)], 'Hub', 'nozzle', nu=20, nv=16))
    for k, z in enumerate((1.20, .84, .60, .52, -.60)): S.append(lathe(o + V3(0, 0, z), Z, [(-.012, .012), (-.012, .026 + .022 * (z < 1) + .004 * (z < .55)), (.012, .026 + .022 * (z < 1) + .004 * (z < .55)), (.012, .012)], 'Hub', 'gold', nu=12, nv=6, data=dict(k=k + 1)))
    # needle fins: two swept down and out, one up
    R.append(plate((.050, .015, .24), (.050, -.050, -.42), (1.45, -.172, -.82), (1.45, -.190, -.925), .0085, 'RWing', 'fin', bow=.035, belly=-.050, nu=14, nv=22, pu=1.7, pv=26))
    R.append(tube(polyline([(.052, .020, .26), (.70, .045 - .06, -.36), (1.455, -.175, -.815)], 3), A=interp([0, 1], [.016, .008]), ref=(0, 1, 0), nu=8, nv=18, tag='goldedge', part='RWing'))
    R.append(ellipsoid(V3(1.452, -.175, -.87), .014, .080, .014, axis=Z, e1=(1, 0, 0), nu=8, nv=8, tag='gold', part='RWing', data=dict(k=9)))
    up = lambda s, t: np.stack([0 * A_(s) + .0, .060 + .66 * A_(t), (-.20 - .70 * A_(t) ** .9) + (-.44 + .30 * A_(t)) * A_(s)], -1)
    S.append(Sheet(up, .0085, 'Hub', 'finup', nu=14, nv=14, pu=1.7, pv=26, data=dict(outward=False)))
    S.append(tube(polyline([up(A_(0.), A_(q)) for q in np.linspace(0, 1, 6)], 2), A=interp([0, 1], [.015, .008]), ref=(1, 0, 0), nu=8, nv=12, tag='goldedge', part='Hub', data=dict(k=1)))
    R.append(plate((.022, .025, 1.02), (.022, .025, .80), (.30, .075, .70), (.30, .075, .635), .0055, 'Hub', 'canard', nu=10, nv=6, pu=1.8, pv=20))
    # ribbon: tied under the nozzle, streams behind in long waves
    def rb(L, w, ph, y0, amp):
        def mid(s, t):
            t = A_(t, float); s = A_(s, float); env = np.clip(t, 0, 1) ** .7; x = amp * np.sin(2 * PI * 1.35 * t + ph) * env + .34 * t; y = y0 + .10 * np.sin(2 * PI * 1.6 * t + ph * 1.7) * env + .40 * t; tw = .9 * np.sin(2 * PI * .8 * t + ph) + .5
            q = (s - .5) * w * (1 - .25 * t); return np.stack([x + q * np.cos(tw), y + q * np.sin(tw), -1.05 - L * t], -1)
        return mid
    S.append(Sheet(rb(1.55, .125, .4, .020, .13), .0022, 'Hub', 'ribbon', nu=8, nv=46, t1=lambda s: 1 - .10 * (1 - np.abs(2 * s - 1)), data=dict(outward=False, whip=(0, 1, 0, 1), k=0)))
    S.append(Sheet(rb(1.05, .060, 2.4, .030, .12), .0022, 'Hub', 'ribbon', nu=8, nv=34, t1=lambda s: 1 - .06 * (1 - np.abs(2 * s - 1)), data=dict(outward=False, whip=(0, .8, .1, .8), k=1)))
    R += bar(r=.0115); return S + mirrored(R)


def paint_baton(c):
    t = c.tag; gold = V3(.95, .70, .28); white = V3(.93, .92, .88)
    def gild(m=None): m = c.ones if m is None else m; n = c.n(30, 4, 2); solid(c, m, gold * (.72 + .5 * n[..., None]), .75, .8)
    if t == 'rod': solid(c, c.ones, white * (.88 + .16 * c.n(V3(30, 30, 3), 3, 1)[..., None]), 0, .75); [gild(np.abs(c.z - q) < .005) for q in (.30, .28, 1.0, .985)]; dirt(c, .15)
    elif t in ('gold', 'goldedge'):
        gild(); heat(c, (.75 * c.ones if t == 'goldedge' else 1. * (c.data['k'] == 0) * c.ones + .6 * (c.data['k'] == 9)))
    elif t == 'nozzle': gild(); inn = smooth(.60, .66, c.v); solid(c, inn, V3(.16, .07, .03), .2, .4); heat(c, np.maximum(smooth(.55, .75, c.v), .5 * smooth(.25, .5, c.v))); c.height += .003 * ridge(c.u * 18) * (c.v < .5)
    elif t == 'handle': solid(c, c.ones, V3(.30, .025, .05) * (.7 + .7 * c.n(V3(26, 26, 5), 4, 1)[..., None]), 0, .85); gild((np.abs(np.mod(c.u * 8, 1) - .5) < .045) * smooth(.25, .35, c.v) * smooth(.85, .75, c.v)); gild(np.abs(c.v - .18) < .03); dirt(c, .15)
    elif t == 'fairing': zone(c, c.ones, 0, .90, .7); [gild(np.abs(c.z - q) < .007) for q in (-.42, .30)]; a = np.mod(c.u * 3 + c.z * .9, 1); zone(c, (np.abs(a - .5) < .10) * (np.abs(c.z + .06) < .30), 1, .92); gild(np.abs(np.abs(a - .5) - .115) < .012 * (np.abs(c.z + .06) < .30)); wear(c, .2, white, 4); dirt(c, .2)
    elif t in ('fin', 'finup', 'canard'):
        s, v = c.S, c.T; solid(c, c.ones, white * (.90 + .13 * c.n(V3(9, 9, 9), 4, 1)[..., None]), 0, .65)
        if t != 'canard':
            z0 = smooth(.50, .51, v + .12 * s); zone(c, z0, 0, .90, .6); zone(c, smooth(.030, .024, np.abs(v + .12 * s - .47)), 1, .92); gild(smooth(.008, .005, np.abs(np.abs(v + .12 * s - .47) - .038)))
            wave = s + .05 * np.sin(v * 13); st = np.zeros_like(s)        # five staff lines and note heads that run out along the fin
            for k in range(5): st = np.maximum(st, smooth(.011, .006, np.abs(wave - (.34 + .085 * k))))
            solid(c, st * smooth(.06, .09, v) * smooth(.94, .90, v), V3(.70, .47, .14), .6, .7)
            for q, k, fl in ((.13, 1, 1), (.20, 3, 0), (.27, 2, 1), (.345, 4, 1), (.57, 1, 1), (.65, 3, 0), (.73, 2, 1)):
                sc = c.s.metric_dims; dx, dy = (v - q) * sc[1], (wave - (.34 + .085 * k)) * sc[0]; hd = smooth(1.05, .9, np.hypot((dx + .3 * dy) / .026, dy / .017)); stem = (np.abs(dx - .022) < .0035) * (dy < 0) * (dy > -.105); flag = fl * (np.abs(dx - .030 - .25 * (dy + .105)) < .008) * (dy < -.055) * (dy > -.105); solid(c, np.clip(hd + stem + flag, 0, 1), INK if q < .47 else IVORY, 0, .5)
            heat(c, .8 * np.exp(-(s / .10) ** 2) + .5 * st * smooth(.05, .1, v))
        else: gild(smooth(.72, .75, v)); gild(smooth(.10, .07, s))
        dirt(c, .18)
    elif t == 'ribbon': d = np.minimum(c.s01, 1 - c.s01); n = c.n(V3(50, 50, 7), 3, 1); zone(c, c.ones, 1 if c.data['k'] == 0 else 0, .90); c.albedo *= (.70 + .5 * n)[..., None]; gild(smooth(.11, .09, d)) if c.data['k'] == 0 else None; heat(c, .55 * (1 - c.v01))
    else: bar_paint(c, gold, V3(.30, .025, .05), .75)


# ================================================================== AMP STACK
CAB = [(.445, .37, .47, .32, .13), (.830, .35, .36, .29, .01), (1.200, .34, .25, .26, -.11)]        # x centre, width, height, depth, z centre
CB = -.105                                                                                          # cabinet floor


def amp_stack():
    S = []; R = []
    for k, (x, w, h, dp, z) in enumerate(CAB):
        yaw = rot((0, 1, 0), 9 * (k * .5 + .5)); o = V3(x, CB + h / 2 + .012 * k, z); fr = K.axis_frame(yaw[:, 0], yaw[:, 2]); X, Y, Zz = yaw[:, 0], V3(0, 1, 0), yaw[:, 2]
        R.append(arc(Sweep(line_center(o - X * (w / 2 - .008), o + X * (w / 2 - .008)), fr, const(dp / 2), const(h / 2), ex=const(12.), cap=(.008, .008), capfrac=(.05, .05), nu=16, nv=2, tag='cab', part='RWing', data=dict(k=k, crease=30, o=o, yaw=yaw, dim=(w, h, dp)))))
        q = lambda t, o=o, X=X, Zz=Zz, w=w, h=h, dp=dp: o + Zz * (dp / 2 + .006) + (X * 1.)[None] * 0
        c4 = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]; pts = [o + Zz * (dp / 2 - .002) + X * (a * (w / 2 - .012)) + Y * (b * (h / 2 - .012)) for a, b in c4]
        for i in range(4): R.append(tube(line_center(pts[i], pts[i + 1]), A=.0115, ref=Zz, nu=5, nv=2, tag='piping', part='RWing', data=dict(k=k)))
        cones = [((0, .0), min(w, h) * .43)] if k < 2 else [((-.080, -.0), .076), ((.082, .0), .076)]
        if k == 0: cones = [((0, -.055), .165), ((.0, .160), .046)]
        if k == 1: cones = [((0, 0), .150)]
        for j, ((a, b), r) in enumerate(cones):
            R.append(lathe(o + Zz * (dp / 2 - .006) + X * a + Y * b, Zz, [(0, r), (.020, r), (.030, r * .96), (.034, r * .90), (.026, r * .82), (.012, r * .42), (.014, r * .36), (.030, r * .22), (.034, .001)], 'RWing', 'cone', nu=18 if r > .1 else 12,
                           data=dict(k=k * 2 + j, ts=1.2, pump=lambda U, V: smooth(.40, .62, V))))
        # rear: jack plate and a handle on top
        R.append(box(o - Zz * (dp / 2 + .004) - Y * h * .16, (w * .52, h * .30, .020), yaw, 'RWing', 'jack', ex=8, nu=8, nv=4, data=dict(k=k, o=o)))
        R.append(tube(polyline([o + Y * (h / 2 - .004) - X * .075, o + Y * (h / 2 + .034) - X * .060, o + Y * (h / 2 + .034) + X * .060, o + Y * (h / 2 - .004) + X * .075], 2), A=.0085, Bp=.012, ref=(0, 0, 1), nu=5, nv=7, tag='handle', part='RWing', data=dict(k=k)))
    for i, (p0, p1, dip) in enumerate((((.16, .04, -.16), (.42, .02, -.06), -.16), ((.52, .02, -.06), (.80, .00, -.16), -.19), ((.90, .00, -.16), (1.18, -.02, -.27), -.17))):
        a, b = V3(*p0), V3(*p1); R.append(tube(polyline([a, a + V3(.01, -.01, -.07), (a + b) / 2 + V3(0, dip, -.12), b + V3(-.01, -.01, -.07), b], 3), A=.0088, ref=(0, 0, 1), nu=5, nv=11, tag='cable', part='RWing', data=dict(k=i, whip=(.0, .0, 0, 0))))
    R.append(tube(line_center(V3(.10, -.075, .02), V3(1.34, -.080, -.20)), A=.022, ref=(0, 1, 0), nu=8, nv=4, tag='spar', part='RWing'))
    R.append(lathe(V3(1.355, .025, -.165), (1, 0, -.16), [(0, .030), (.012, .055), (.050, .048), (.060, .070), (.085, .078), (.092, .070), (.066, .036), (.060, .001)], 'RWing', 'horn', nu=14, data=dict(k=1)))
    # amp head, valves in the back window, horn at the nose
    ho = V3(0, .065, .13); S.append(arc(Sweep(line_center(ho - V3(.238, 0, 0), ho + V3(.238, 0, 0)), K.axis_frame([1, 0, 0], [0, 0, 1]), const(.215), const(.130), ex=const(10.), cap=(.01, .01), capfrac=(.05, .05), nu=16, nv=2, tag='head', part='Hub', data=dict(crease=30, ts=1.3))))
    for a, b in (((-.225, -.045), (.225, -.045)), ((-.225, .175), (.225, .175)), ((-.225, -.045), (-.225, .175)), ((.225, -.045), (.225, .175))): S.append(tube(line_center(V3(a[0], a[1], .345), V3(b[0], b[1], .345)), A=.0115, ref=(0, 0, 1), nu=5, nv=2, tag='piping', part='Hub', data=dict(k=5)))
    for k in range(6): S.append(lathe(V3(-.165 + .066 * k, .128, .345), (0, 0, 1), [(0, .022), (.010, .022), (.012, .017), (.030, .015), (.032, .001)], 'Hub', 'knob', nu=8, data=dict(k=k)))
    for k in range(4):
        p = V3(-.135 + .09 * k, .000, -.125); S.append(lathe(p, (0, 1, 0), [(0, .024), (.02, .026), (.026, .030), (.085, .033), (.115, .024), (.130, .008), (.140, .001)], 'Hub', 'valve', nu=9, data=dict(k=k, ts=1.2)))
    S.append(box(V3(0, -.008, -.125), (.40, .022, .105), None, 'Hub', 'shelf', ex=8, nu=12, nv=4))
    for sd in (-1, 1): S.append(tube(polyline([(sd * .195, -.005, -.170), (sd * .195, .150, -.170), (0, .162, -.170)], 1), A=.007, ref=(0, 0, 1), nu=5, nv=6, tag='guard', part='Hub'))
    S.append(lathe((0, .055, .33), (0, 0, 1), [(0, .060), (.05, .052), (.18, .054), (.36, .082), (.54, .135), (.64, .188), (.655, .188), (.640, .176), (.53, .120), (.36, .066), (.25, .040), (.25, .001)], 'Hub', 'horn', nu=20, data=dict(k=0, ts=1.1)))
    S.append(tube(polyline([(-.15, .190, .10), (-.12, .250, .10), (.12, .250, .10), (.15, .190, .10)], 2), A=.013, Bp=.018, ref=(0, 0, 1), nu=6, nv=7, tag='handle', part='Hub', data=dict(k=9)))
    R += bar(r=.018); return S + mirrored(R)


def paint_amp(c):
    t, k = c.tag, c.data.get('k', 0); tol = c.n(330, 2, 3); chrome = V3(.80, .81, .84)
    def tolex(m, which=0, value=.74): zone(c, m, which, value, .35); c.albedo *= (.80 + .4 * tol)[..., None]; c.height += .0012 * (tol - .5) * m
    def grille(m, x, y): w = .5 + .5 * np.sin((x + y) * 520) * np.sin((x - y) * 520); solid(c, m, V3(.060, .056, .064) * (.55 + 1.5 * w[..., None]), 0, .2); c.height += m * w * .0012
    if t in ('cab', 'head'):
        if t == 'cab': o, yaw, (w, h, dp) = c.data['o'], c.data['yaw'], c.data['dim']; L = (c.P - o) @ yaw
        else: w, h, dp = .496, .26, .43; L = c.P - V3(0, .065, .13)
        x, y, z = L[..., 0], L[..., 1], L[..., 2]; front = z > dp / 2 - .010; back = z < -dp / 2 + .010; ex, ey = w / 2 - np.abs(x), h / 2 - np.abs(y); d = np.minimum(ex, ey)
        tolex(c.ones); corner = (np.maximum(np.maximum(w / 2 - .046 - np.abs(x), h / 2 - .046 - np.abs(y)) * 0 + (np.abs(x) < w / 2 - .046) + (np.abs(y) < h / 2 - .046), (np.abs(z) < dp / 2 - .046)) == 0)
        solid(c, corner, chrome, .8, .75, h=.003); band = (~front) * (~back) * (np.abs(z - dp * .10) < .012); zone(c, band, 1, .92); stripe = (~front) * (~back) * (np.abs(z + dp * .16) < .030); zone(c, stripe * (t == 'cab'), 1, .88)
        grille(front * (d > .018), x, y)
        if t == 'cab':
            port = back * (np.abs(x) < w * .30) * (np.abs(y - h * .26) < h * .12); solid(c, port, V3(.03, .012, .012), 0, .2, h=-.006); rows = np.abs(np.mod(y * 42, 1) - .5) < .30; heat(c, port * rows * 1.); heat(c, front * (d > .018) * .45 * np.exp(-(d / .06) ** 2))
        else:
            pan = front * (y > .025) * (d > .020); solid(c, pan, V3(.72, .53, .22) * (.8 + .4 * c.n(V3(200, 6, 6), 2, 1)[..., None]), .6, .7); vu = front * (np.abs(np.abs(x) - .105) < .062) * (np.abs(y + .045) < .040); solid(c, vu, V3(1, .80, .42), 0, .6); a = np.hypot(np.abs(x) - .105, y + .110); solid(c, vu * (np.abs(a - .080) < .0035), INK); solid(c, vu * (np.abs((np.abs(x) - .105) * .8 - (y + .110) * .45) < .0022) * (a < .086), V3(.8, .05, .05)); neon(c, vu * .9)
            win = back * (np.abs(x) < .20) * (np.abs(y) < .085); solid(c, win, V3(.03, .02, .02)); heat(c, win * .7 * np.exp(-((np.mod(x + .045, .09) - .045) / .030) ** 2)); under = (y < -h / 2 + .012); slot = under * (np.abs(np.mod(z * 18, 1) - .5) < .25) * (np.abs(x) < .15); solid(c, slot, V3(.02, .015, .015), h=-.004); heat(c, slot * .9)
        wear(c, .22, V3(.10, .09, .10), 6, (40, 160)); dirt(c, .35)
    elif t == 'piping': zone(c, c.ones, 1, .94, .6); dirt(c, .2)
    elif t == 'cone':
        v = c.v; solid(c, c.ones, V3(.075, .072, .082) * (.8 + .5 * c.n(90, 3, 1)[..., None]), 0, .3); rim = v < .20; solid(c, rim, chrome, .85, .8); solid(c, rim * (np.abs(np.mod(c.u * 8, 1) - .5) < .06) * (v > .13), INK); sur = (v > .22) * (v < .40); zone(c, sur, 1, .86); c.height += .003 * sur * ridge((v - .22) / .09); cn = (v >= .40) * (v < .70); c.height += .0015 * cn * ridge(c.v * 40); cap = v > .74; solid(c, cap, V3(.72, .54, .25), .7, .8); heat(c, cn * smooth(.38, .70, v) * .95 + .55 * cap); dirt(c, .2)
    elif t == 'horn': v = c.v; metal(c, V3(.70, .50, .20) * 1.1, sm=.8, rust=.05); c.metal[:] = .75; inn = v > .56; solid(c, inn, V3(.10, .07, .06), 0, .4); heat(c, inn * smooth(.58, .95, v)); zone(c, (np.abs(v - .505) < .035), 1, .92); dirt(c, .25)
    elif t == 'valve': v = c.v; solid(c, c.ones, V3(.95, .55, .22), 0, .9); solid(c, v < .25, INK, 0, .5); gl = smooth(.27, .34, v) * smooth(1., .82, v); neon(c, gl * .75); heat(c, gl * (.8 + .4 * np.abs(np.sin(c.u * 4 * PI)))); solid(c, v > .90, chrome * .7, .7, .8)
    elif t == 'knob': solid(c, c.ones, INK, 0, .6); solid(c, (c.v > .7) * (np.abs(c.x - (-.165 + .066 * k)) < .003) * (c.y > .128), IVORY); solid(c, (c.v > .30) * (c.v < .42), chrome, .8, .8)
    elif t == 'jack': solid(c, c.ones, V3(.10, .10, .115), .3, .5); L = c.P - c.data['o']; r = np.hypot(np.mod(L[..., 0] + .03, .06) - .03, np.mod(L[..., 1], .06) - .03); solid(c, np.abs(r - .013) < .005, chrome, .8, .8); solid(c, r < .008, V3(.01, .01, .01)); wear(c, .3)
    elif t in ('handle', 'cable'): solid(c, c.ones, INK * 1.3, 0, .5); (zone(c, np.abs(np.mod(c.vv, .09) - .045) < .012, 1, .9) if t == 'cable' else None); c.height += .001 * ridge(c.vv / .008)
    elif t in ('guard', 'spar', 'shelf'): metal(c, STEEL * 1.2, sm=.7, rust=.12); c.metal[:] = .75
    else: bar_paint(c, STEEL * 1.1, V3(.10, .09, .10), .8)


# ================================================================== MIC STAND
def mic_stand():
    S = []; R = []; o = V3(0, .035, 0); Z = (0, 0, 1)
    S.append(lathe(o, Z, [(.10, .0215), (.96, .0205)], 'Hub', 'chrome', nu=12, nv=4)); S.append(lathe(o, Z, [(-.60, .034), (.16, .032)], 'Hub', 'chrome', nu=12, nv=4, data=dict(k=1)))
    S.append(lathe(o, Z, [(.12, .036), (.13, .050), (.27, .050), (.28, .040), (.32, .030)], 'Hub', 'clutch', nu=18, nv=10))
    S.append(lathe(o, Z, [(-.66, .030), (-.65, .070), (-.60, .086), (-.48, .086), (-.44, .062), (-.40, .040)], 'Hub', 'casting', nu=20, nv=14))
    S.append(lathe(o, Z, [(-.22, .034), (-.21, .052), (-.14, .052), (-.13, .036)], 'Hub', 'casting', nu=16, nv=8, data=dict(k=1)))
    # microphone at the nose, tipped up a little on its clip
    mz = nrm3(V3(0, .16, 1)); mo = V3(0, .055, .90); fr = lambda q: mo + mz * q
    S.append(lathe(fr(0), mz, [(-.06, .030), (-.05, .040), (.09, .042), (.10, .034)], 'Hub', 'clip', nu=14, nv=8))
    S.append(lathe(fr(0), mz, [(-.11, .001), (-.11, .026), (.02, .031), (.24, .052), (.27, .066)], 'Hub', 'micbody', nu=20, nv=12)); S.append(lathe(fr(.262), mz, [(0, .060), (.004, .080), (.030, .083), (.036, .070)], 'Hub', 'ring', nu=22, nv=8))
    S.append(Sweep(line_center(fr(.375), fr(.375)), K.axis_frame(mz, [1, 0, 0]), const(.106), const(.106), cap=(.094, .108), capfrac=(.46, .54), nu=26, nv=20, tag='grille', part='Hub', data=dict(ts=1.5)))
    # tripod: two legs make the wings, the third is the tail fin
    foot = V3(1.41, .335, -.93); root = V3(.060, .045, -.53)
    def leg(p, q, part, brace_from, side):
        ax = nrm3(q - p); L = [tube(line_center(p, p + (q - p) * .55), A=.0215, ref=(0, 0, 1), nu=10, nv=4, tag='leg', part=part, data=dict(k=0)), tube(line_center(p + (q - p) * .52, q), A=.0150, ref=(0, 0, 1), nu=10, nv=4, tag='leg', part=part, data=dict(k=1)),
             lathe(p + (q - p) * .52, ax, [(-.03, .022), (-.028, .031), (.028, .031), (.03, .016)], part, 'clutch', nu=12, nv=6, data=dict(k=2)), lathe(q, ax, [(-.075, .017), (-.06, .034), (.0, .046), (.030, .040), (.042, .001)], part, 'foot', nu=14, nv=10),
             tube(line_center(brace_from, p + (q - p) * .36), A=.0085, Bp=.013, ref=(0, 1, 0), nu=6, nv=3, tag='brace', part=part)]; return L
    R += leg(root, foot, 'RWing', V3(.045, .038, -.175), 1)
    S += leg(V3(0, .115, -.53), V3(0, .93, -1.02), 'Fin', V3(0, .088, -.175), 0)
    # torn pennant sail from the stand to the leg
    a, b, tip = V3(.028, .035, .62), V3(.075, .046, -.50), root + (foot - root) * .80
    def sail(s, t):
        s = A_(s, float)[..., None]; t = A_(t, float)[..., None]; le = a + (tip + V3(0, 0, .05) - a) * t; te = b + (tip - b) * t; return le + (te - le) * s + V3(0, 1, 0) * (.055 * np.sin(PI * s) * np.sin(PI * np.clip(t, 0, 1)) - .02 * np.sin(PI * t))
    tear = ragged(23, .16, 4, .10); R.append(Sheet(lambda s, t: sail(s, np.maximum(t, 0)), .0032, 'RWing', 'sail', s1=lambda v: 1 - .30 * (1 - tear(v)) * 3 * np.sin(PI * np.clip(v, 0, 1)) ** .5, nu=18, nv=26, pu=16, pv=24, data=dict(outward=False), relief=lambda s, t: .010 * (pleat(t, s * .5, 5, 3) - .5) * np.sin(PI * np.clip(s, 0, 1))))
    # nerves: cable coiled round the stand, looped from the legs, and a loose end that whips behind
    n = 5.5; coil = lambda t: np.stack([.043 * np.cos(2 * PI * n * A_(t)), .035 + .043 * np.sin(2 * PI * n * A_(t)), .80 - 1.18 * A_(t)], -1)
    S.append(tube(coil, A=.0088, ref=(0, 0, 1), nu=5, nv=88, tag='cable', part='Hub', data=dict(k=0)))
    R.append(tube(polyline([V3(.055, .02, -.60), V3(.22, -.16, -.70), V3(.56, -.17, -.80), V3(.92, .06, -.90), root + (foot - root) * .86], 3), A=.0092, ref=(0, 0, 1), nu=6, nv=30, tag='cable', part='RWing', data=dict(k=1)))
    R.append(ellipsoid(root + (foot - root) * .86, .026, .018, .026, axis=(foot - root), e1=(0, 0, 1), nu=8, nv=6, tag='tape', part='RWing'))
    def tail(t): t = A_(t, float); e = np.clip(t, 0, 1) ** .8; return np.stack([.17 * np.sin(2 * PI * 1.25 * t) * e, .035 - .16 * np.sin(PI * 1.5 * t) * e, -.62 - 1.55 * t], -1)
    S.append(tube(tail, A=.0108, ref=(0, 1, 0), nu=6, nv=48, tag='cable', part='Hub', capfrac=(.004, .004), data=dict(k=2, whip=(0, .92, 0, .92))))
    e1 = tail(1.); et = nrm3(tail(1.) - tail(.985)); S.append(lathe(e1, et, [(-.01, .012), (.0, .024), (.075, .026), (.080, .016), (.082, .0125), (.150, .0115), (.158, .015), (.176, .001)], 'Hub', 'plug', nu=12, nv=16, data=dict(whip=(.92, .92, .92, .92), ts=1.3)))
    R += bar(r=.0135); return S + mirrored(R)


def paint_mic(c):
    t, k = c.tag, c.data.get('k', 0)
    def chrome(m=None, b=1.): m = c.ones if m is None else m; n = c.n(V3(12, 12, 12), 3, 2); solid(c, m, CHROME * b * (.84 + .22 * n[..., None]), 1, .92)
    if t == 'chrome': chrome(); p = smooth(.62, .70, c.n(16, 5, 4, 1.)); solid(c, p * .6, V3(.28, .20, .15), .3, .3); dirt(c, .15); [zone(c, np.abs(c.z - q) < .035, 1, .92) for q in ((.50,) if k == 0 else (-.02, -.32))]
    elif t == 'clutch': solid(c, c.ones, INK, 0, .5); kn = ridge(c.u * 22); c.height += .003 * kn; c.albedo *= (.6 + .7 * kn)[..., None]; zone(c, (c.v > .14) * (c.v < .24), 1, .92); chrome((c.v < .10)); wear(c, .3)
    elif t == 'casting': zone(c, c.ones, 0, .80, .5); c.height += .002 * c.n(120, 3, 2); chrome(c.v < .16); wear(c, .55, STEEL, 5, (25, 90)); dirt(c, .4); heat(c, .8 * np.exp(-((c.v - .60) / .05) ** 2))
    elif t == 'clip': solid(c, c.ones, V3(.06, .06, .07), 0, .4); dirt(c, .3)
    elif t == 'micbody': solid(c, c.ones, V3(.065, .062, .075) * (.8 + .4 * c.n(150, 2, 1)[..., None]), 0, .45); zone(c, np.abs(c.v - .70) < .040, 1, .92); r = np.hypot(c.x, (c.z - 1.02) * 1.); sw = (c.y > .08) * (r < .020); solid(c, sw, CHROME * .8, .8, .8); neon(c, (c.y > .08) * (np.hypot(c.x, c.z - 1.06) < .007) * 1., V3(1, .2, .15)); wear(c, .25, STEEL)
    elif t == 'ring': chrome(); c.height += .0015 * ridge(c.u * 40)
    elif t == 'grille':
        a = c.u * 2 * PI; lat = c.v * 26; per = np.maximum(8, np.round(52 * np.sin(np.clip(c.v, .06, .94) * PI))); w1 = np.abs(np.mod(lat, 1) - .5) * 2; w2 = np.abs(np.mod(c.u * per + .5 * np.floor(lat), 1) - .5) * 2; wire = np.maximum(smooth(.55, .85, w1), smooth(.55, .85, w2)); solid(c, c.ones, V3(.035, .03, .04), 0, .2); chrome(wire); c.height += .004 * wire; chrome(np.abs(c.v - .47) < .035, 1.05); dent = np.exp(-(np.linalg.norm(c.P - V3(.08, .16, 1.33), axis=-1) / .04) ** 2); c.height -= .01 * dent; heat(c, (1 - wire) * .95 + .25)
    elif t in ('leg', 'brace'): chrome(b=1. if t == 'leg' else .75); [zone(c, np.abs(c.v - q) < .06, 1, .92) for q in ((.55,) if (t, k) == ('leg', 0) else ())]; p = smooth(.64, .70, c.n(14, 5, 8, 1.)); solid(c, p * .5, V3(.28, .20, .15), .3, .3); dirt(c, .15); heat(c, (.5 * smooth(.3, 1, c.v)) if (t, k) == ('leg', 1) else 0 * c.v)
    elif t == 'foot': solid(c, c.ones, V3(.05, .048, .055), 0, .3); c.height += .003 * ridge(c.v * 7); zone(c, (c.v > .16) * (c.v < .26), 1, .9); heat(c, .9 * smooth(.55, .95, c.v))
    elif t == 'sail':
        s, v = c.S, c.T; x, y = sheet_uv(c); cloth(c, V3(.075, .068, .085), sm=.2, stain=.4); q = v; dz = s - .5                                   # sound wave stencil in the player's colour
        zone(c, smooth(.0, .02, s - .06) * smooth(.20, .18, s - .06), 0, .86); amp = (.05 + .20 * np.abs(np.sin(np.floor(v * 26) * 1.7) * np.cos(np.floor(v * 26) * .63))) * np.sin(PI * np.clip(v * 1.05, 0, 1)); bars = (np.abs(np.mod(v * 26, 1) - .5) < .30) * smooth(.008, .0, np.abs(s - .56) - amp); fl = smooth(.30, .36, c.n(34, 4, 5)); zone(c, bars * fl, 0, .90)
        zone(c, smooth(.012, .008, np.abs(s - .285)), 1, .92); d = border(c); seam(c, d - .014, stitch=(.75, .72, .66)); fray(c, .4); dirt(c, .35); heat(c, .65 * bars * np.exp(-(np.abs(s - .56) / .10) ** 2))
    elif t == 'cable': solid(c, c.ones, INK * 1.2, 0, .55); w = np.mod(c.vv / .035 + c.u, 1); zone(c, np.abs(w - .5) < .17, 1, .88); c.height += .001 * ridge(c.vv / .009 + c.u); heat(c, .55 * (np.abs(w - .5) < .17))
    elif t == 'plug': solid(c, c.ones, V3(.95, .70, .28), .75, .85); solid(c, c.v < .42, INK, 0, .5); solid(c, np.abs(c.v - .76) < .018, INK); heat(c, smooth(.5, .7, c.v))
    elif t == 'tape': cloth(c, V3(.78, .76, .70), sm=.2)
    else: bar_paint(c, CHROME, V3(.05, .048, .055), 1.)


DESIGNS = {'switchblade': (switchblade, paint_switchblade), 'sledgehammer': (sledgehammer, paint_sledgehammer), 'baton': (baton, paint_baton), 'amp_stack': (amp_stack, paint_amp), 'mic_stand': (mic_stand, paint_mic)}

INSTALL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'Ashfall', 'Integration', 'Playable', 'Speed', 'Resources', 'SpeedGliders'))
META_TEXT = 'TextScriptImporter:\n  externalObjects: {}\n'
META_DIR = 'folderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
META_CS = 'MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
META_SHADER = 'ShaderImporter:\n  externalObjects: {}\n  defaultTextures: []\n  nonModifiableTextures: []\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'


def tex_meta(srgb, size):       # ultralight-albedo.png.meta with mips and ASTC 6x6 on the headset
    side = lambda target, fmt, comp, extra='': f'  - serializedVersion: 4\n    buildTarget: {target}\n    maxTextureSize: {size}\n    textureFormat: {fmt}\n    textureCompression: {comp}\n    compressionQuality: 100\n{extra}'
    return ('TextureImporter:\n  externalObjects: {}\n  serializedVersion: 13\n  mipmaps:\n    enableMipMap: 1\n' + f'    sRGBTexture: {srgb}\n  isReadable: 0\n  maxTextureSize: {size}\n'
            '  textureSettings:\n    serializedVersion: 2\n    filterMode: 2\n    aniso: 4\n    wrapU: 1\n    wrapV: 1\n    wrapW: 1\n  nPOTScale: 0\n  alphaUsage: 1\n  alphaIsTransparency: 0\n  textureType: 0\n  textureShape: 1\n  platformSettings:\n'
            + side('DefaultTexturePlatform', -1, 0) + side('Android', 50, 2, '    overridden: 1\n'))


def write_meta(path, body):
    if not os.path.exists(path + '.meta'): open(path + '.meta', 'w').write('fileFormatVersion: 2\nguid: ' + hashlib.md5(('warp-v030-glider:' + os.path.basename(path)).encode()).hexdigest() + '\n' + body)


def install(ids):
    os.makedirs(INSTALL, exist_ok=True); speed = os.path.dirname(os.path.dirname(INSTALL)); write_meta(os.path.dirname(INSTALL), META_DIR); write_meta(INSTALL, META_DIR)
    write_meta(os.path.join(INSTALL, 'SpeedGlider.shader'), META_SHADER); write_meta(os.path.join(speed, 'SpeedGliderModels.cs'), META_CS)
    for g in ids:
        for f, m in ((f'{g}.bytes', META_TEXT), (f'{g}-albedo.png', tex_meta(1, 2048)), (f'{g}-mask.png', tex_meta(0, 1024))): shutil.copyfile(os.path.join(STAGE, f), os.path.join(INSTALL, f)); write_meta(os.path.join(INSTALL, f), m)
    print('installed', ids, INSTALL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--out', default=STAGE); ap.add_argument('--install', action='store_true'); a = ap.parse_args()
    if a.install: install([g for g in DESIGNS if not a.only or g in a.only.split(',')]); sys.exit()
    for g, (geo, pnt) in DESIGNS.items():
        if not a.only or g in a.only.split(','): t0 = time.time(); build(g, geo(), pnt, a.out); print(f'  {time.time() - t0:.1f}s', flush=True)
