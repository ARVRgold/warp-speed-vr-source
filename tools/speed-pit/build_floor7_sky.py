"""build_floor7_sky - DEAD ON TOUR: where things stand that several files need, the light of every hour of the night, and what lies far away."""
import math

import numpy as np

import pitkit as pk
from pitkit import mf, rgb, unit, unit_rows  # noqa: F401
from build_floor7_night import dirs
from build_floor5_sky import painted, round_, star4  # noqa: F401

LOOKS = ["grass", "cobble", "boards", "planks", "panel", "damask", "carpet", "coffer", "ice", "checks", "plaster", "tiles", "tin", "sewer", "flesh", "pitch", "shingle", "checker"]
WIN3 = (60.5, 65.25, 70.0, 74.75, 79.5)                                      # 03: the five windows (north along the west wall)
PIPES = (205.0, 209.0, 214.0, 218.0, 223.0, 227.0)                           # 07: side pipes, west and east by turns
SHOPS = ((64.0, 153.0, 270), (64.0, 161.0, 270), (64.0, 175.0, 270), (64.0, 183.0, 270), (34.0, 194.0, 180), (54.0, 194.0, 180), (33.0, 142.0, 0), (55.0, 142.0, 0), (24.0, 154.0, 90), (24.0, 182.0, 90))      # 06: shop windows, yaw into the mall
OPEN1 = [(-5.4, 18.4, 170), (5.0, 20.6, 200), (-7.2, 25.4, 160), (4.4, 28.6, 190), (-5.2, 31.6, 170), (7.4, 33.4, 200), (-8.0, 37.0, 150), (5.6, 38.8, 200)]
HEARSES = ((-5.3, 104.2), (5.5, 122.0), (-5.3, 143.0))
BARRELS = [(5.8, 98.4), (-6.2, 109.4), (3.4, 115.6), (-3.6, 131.4), (6.4, 141.4), (-6.4, 150.4), (2.0, 155.0), (-7.0, 163.6)]
WINDOWS4 = [(-8.95, 5.6, 101.0), (8.95, 5.6, 107.0), (-8.95, 5.6, 119.0), (8.95, 5.6, 126.0), (-8.95, 5.6, 135.0), (8.95, 5.6, 146.0), (-8.95, 5.6, 157.0), (8.95, 5.6, 172.0)]
DRYERS = (12.4, 14.2, 16.0, 17.8)
MIRRORS = (11.9, 14.7, 17.5)
COVER6 = [(36.0, 160.0), (52.0, 160.0), (34.6, 170.0), (53.4, 170.0), (37.0, 180.0), (51.0, 180.0)]
COVER10 = [(25.0, 366.0), (63.0, 366.0), (20.0, 380.0), (68.0, 380.0), (32.0, 399.0), (56.0, 399.0)]
TOWERS = [(9.6, 349.0, 52), (78.4, 349.0, 308), (6.6, 392.0, 114), (81.4, 392.0, 246)]
COVER4 = [(-2.4, 98.8, 8), (3.0, 106.0, -6), (-2.0, 114.4, 0), (2.4, 137.4, 5), (-3.0, 150.4, -8), (2.6, 159.0, 0)]
EAR, EAR3 = (72.0, 443.0, 200), (72.0, 36.0, 443.0)                           # 10: the ear of the biggest fan
DEEP11 = -21.0; ROAD8 = -0.42


def shell11(z):
    """11: how wide the inside of the ear is."""
    return 6.9 - 1.5 * np.exp(-((np.asarray(z, float) - 319) / 5.0) ** 2)


def out3(x):
    """03: how high the hill behind the windows is."""
    x = np.asarray(x, float); return np.where(x > -12.2, -0.9, np.interp(-x, (12.2, 16.5, 19, 23, 28, 36, 46, 60), (-0.06, -0.06, -0.5, -0.9, -0.2, 2.4, 5.6, 7.0)))


def behind(rows, mid, far):
    """Places to duck: on the far side of a cover, seen from the middle; they look at the middle."""
    out = []
    for x, z in rows:
        d = unit(np.array([x - mid[0], 0, z - mid[1]])); out.append((x + d[0] * far, z + d[2] * far, math.degrees(math.atan2(-d[0], -d[2])) % 360))
    return out


def light(k):
    s = lambda key, **kw: k.suns.__setitem__(key, dict(kw))                  # noqa: E731
    s("01", az=306, el=15, e=(3.0, 1.55, 0.62), up=(0.30, 0.22, 0.52), rim=(0.85, 0.42, 0.34), low=(0.10, 0.10, 0.08)); s("04", az=42, el=42, e=(0.70, 1.25, 1.50), up=(0.08, 0.17, 0.33), rim=(0.14, 0.26, 0.36), low=(0.03, 0.05, 0.08))
    s("08", az=330, el=34, e=(0.62, 0.62, 1.25), up=(0.13, 0.12, 0.36), rim=(0.42, 0.16, 0.44), low=(0.05, 0.03, 0.10)); s("09", az=28, el=33, e=(0.75, 0.90, 1.35), up=(0.12, 0.13, 0.33), rim=(0.26, 0.20, 0.42), low=(0.05, 0.04, 0.08)); s("10", az=20, el=52, e=(0.30, 0.34, 0.62), up=(0.11, 0.09, 0.26), rim=(0.24, 0.12, 0.34), low=(0.04, 0.08, 0.05))
    s("11", az=4, el=9, e=(3.2, 2.0, 1.05), up=(0.55, 0.45, 0.62), rim=(1.25, 0.80, 0.55), low=(0.20, 0.20, 0.16)); s("06", az=20, el=52, e=(0.45, 0.85, 1.15), up=(0.10, 0.18, 0.36), rim=(0.14, 0.22, 0.36), low=(0.03, 0.05, 0.08)); s("03", az=275, el=30, e=(0.55, 0.80, 1.90), up=(0.12, 0.16, 0.44), rim=(0.26, 0.24, 0.55), low=(0.05, 0.05, 0.10))
    k.zones.update({"01": (-33, -15, 33, 55.45), "04": (-31, 86.3, 24, 207)})
    h = lambda key, eye, **kw: k.haze.__setitem__(key, dict(eye=eye, **kw))  # noqa: E731
    h("01", (0, 1.7, 20), sun_at=(300, 15), sun=(1.0, 0.62, 0.36), amb=(0.52, 0.40, 0.62), color="#f08a5a", near=25, far=130, most=0.75, fog=0.5); h("03", (-6, 1.7, 70), sun_at=(275, 30), sun=(0.30, 0.42, 0.80), amb=(0.36, 0.40, 0.78), color="#5a68c8", near=10, far=62, most=0.66, fog=0.45, floor=-0.9)
    h("04", (0, 1.7, 130), sun_at=(20, 38), sun=(0.40, 0.75, 0.90), amb=(0.26, 0.38, 0.58), color="#2f6a8c", near=30, far=140, most=0.70); h("06", (44, 1.7, 168), sun_at=(20, 38), sun=(0.40, 0.75, 0.90), amb=(0.26, 0.38, 0.58), color="#2f6a8c", near=30, far=140, most=0.70)
    h("08", (-62, 0.6, 261), sun_at=(330, 34), sun=(0.50, 0.50, 0.95), amb=(0.42, 0.34, 0.66), color="#5a3a98", near=30, far=185, most=0.80, fog=0.45, floor=-1.0); h("09", (44, 1.7, 315), sun_at=(28, 33), sun=(0.55, 0.66, 0.95), amb=(0.40, 0.36, 0.62), color="#4a4090", near=25, far=130, most=0.60)
    for q in ("w1", "w2", "w3", "w4"):                                       # strips of road wander: only what lies beside the road is far
        h(q, (-62, 0.6, 261), sun_at=(330, 34), sun=(0.55, 0.55, 1.0), amb=(0.50, 0.42, 0.74), color="#7a48a8", near=12, far=92, most=0.62, fog=0.35, floor=ROAD8, deep=1.6, side=True)
    h("10", (44, 1.7, 375), sun_at=(20, 52), sun=(0.35, 0.36, 0.60), amb=(0.52, 0.46, 0.72), color="#4a2f86", near=38, far=125, most=0.55); h("11", (137, 3.4, 336), sun_at=(4, 9), sun=(0.75, 0.48, 0.28), amb=(0.62, 0.50, 0.60), color="#ffc890", near=30, far=170, most=0.62)


def dome(k, c, R, bands, sun=None, gold="#ffe6a0", away=None, n=40, spread=1.25, low=8.0, deep=34.0):
    """The sky in bands of torn paper, seen from inside. bands: [(elevation, color), ...]; toward the sun they turn gold."""
    az = np.linspace(0, 360, n, endpoint=False); c = np.asarray(c, float); wob = lambda j, e: np.ones(n) * e if abs(e) > 80 or j == 0 else e + 0.15 * min(12, abs(e) + 4) * (np.sin(np.radians(az * (2 + j % 3) + 57 * j)) + 0.5 * np.sin(np.radians(az * (5 + j % 2) + 131 * j)))                       # noqa: E731
    for j, ((e0, col), (e1, _)) in enumerate(zip(bands[:-1], bands[1:])):
        a, b = c + R * dirs(az, wob(j, e0)), c + R * dirs(az, wob(j + 1, e1)); w = (np.arange(n) + 1) % n; P = np.stack([a, a[w], b[w], b], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); C = np.tile(rgb(col), (n, 1))
        if sun is not None:
            d = np.cos(np.radians(az - sun)); t = np.clip(d * spread + 1 - spread - 0.2, 0, 1)[:, None] * max(0.0, 1 - abs((e0 + e1) / 2 - low) / deep); C = C * (1 - t) + rgb(gold) * t
            if away is not None:
                q = np.clip(-d, 0, 1)[:, None] * 0.35; C = C * (1 - q) + rgb(away) * q
        k.B("glow", painted(P, I, np.stack([C, C[w], C[w], C], 1).reshape(-1, 3), unit_rows(c - P)))


def ground(k, c, r0, r1, y, cols, n=40, wob=0.06, hole=None):
    """What lies round a yard: rings of land from r0 outward. y(x, z) or a height."""
    az = np.linspace(0, 360, n, endpoint=False); R = np.geomspace(max(r0, 0.5), r1, len(cols) + 1); H = y if callable(y) else lambda x, z: np.full(np.shape(x), float(y)); w = (np.arange(n) + 1) % n
    for j, col in enumerate(cols):
        q = [R[i] * (1 + (0 if i in (0, len(cols)) else wob) * np.sin(np.radians(az * (3 + i % 3) + 71 * i))) for i in (j, j + 1)]; E = [np.stack([c[0] + v * np.sin(np.radians(az)), np.zeros(n), c[1] + v * np.cos(np.radians(az))], 1) for v in q]
        for e in E:
            e[:, 1] = H(e[:, 0], e[:, 2])
        A, B = E; P = np.stack([A, B, B[w], A[w]], 1).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); m = painted(P, I, np.ones((len(P), 3))); k.far(m, col)


def build(k):
    # 01: dusk
    k.into("01"); dome(k, (0, 1, 20), 118, [(-14, "#7a3a5a"), (0, "#ff9a4a"), (4, "#ff7f4e"), (9, "#f0607a"), (16, "#c04a8a"), (26, "#8a3f92"), (40, "#5f3590"), (58, "#46307f"), (90, "#3a2a70")], 320, "#ffd76a"); ground(k, (0, 20), 10, 118, -0.2, ["#8a8a4a", "#7a6a4a", "#6a4a5a"])
    # 03: the hill behind the windows, blue hour
    k.into("03"); dome(k, (-12, -4, 70), 45, [(-40, "#26305a"), (2, "#8a7ad8"), (8, "#6a74d8"), (16, "#4a60c8"), (28, "#3a4cb0"), (45, "#2f3e98"), (90, "#263280")]); X, Z = np.array([-12.2, -14.4, -16.5, -19, -21, -23, -25.5, -28, -32, -36, -41, -46, -52, -58.0]), np.arange(44, 99.1, 3.4); G = np.array([(x, float(out3(x)) + (0.5 * math.sin(x * 0.4 + z * 0.23) * min(1, max(0, (-x - 17) / 8))), z) for x in X for z in Z]); n = len(Z); I = np.array([q for i in range(len(X) - 1) for j in range(n - 1) for a in [i * n + j] for q in ((a, a + n + 1, a + 1), (a, a + n, a + n + 1))]); T = G[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[1] > 0 else I[:, ::-1]; k.far(mf.from_triangles(G, I, smooth=False), "#4a8a70")
    # 04 and 06 share their sky
    for key in ("04", "06"):
        k.into(key); dome(k, (22, 1, 145), 124, [(-14, "#0f3a4a"), (0, "#3f8a9a"), (5, "#2f7288"), (12, "#245a78"), (22, "#1c4668"), (36, "#17365a"), (55, "#142a4c"), (90, "#122340")])
    k.into("04"); ground(k, (22, 145), 1.0, 124, -0.35, ["#2f5a60", "#2a5060", "#244658"])
    # 08
    k.into("08"); dome(k, (-62, 0, 260), 192, [(-6, "#2a1a5a"), (0, "#d05ab0"), (2.6, "#9a4ab0"), (6, "#6a3fa8"), (12, "#4a3898"), (22, "#362f80"), (38, "#2a286a"), (60, "#22215a"), (90, "#1c1c4c")], 0, "#ff7ac0", spread=2.2, low=2, deep=16); ground(k, (-62, 260), 1.0, 191, -2.2, ["#4a3f88", "#443a84", "#4a3a8c", "#5a3f98"])
    # 09 and 10 share their sky
    for key in ("09", "10"):
        k.into(key); dome(k, (44, 1, 350), 124, [(-14, "#2a1f50"), (0, "#7a4aa0"), (6, "#5f4098"), (13, "#4a388c"), (24, "#3a2f7a"), (38, "#2e2868"), (56, "#262258"), (90, "#201e4c")])
    k.into("09"); ground(k, (44, 317), 1.0, 90, -0.3, ["#5a4a88", "#4a3f80", "#3f3874"])
    k.into("10"); ground(k, C10_, 38.5, 118, 0.0, ["#4a7a5a", "#4a3f7a", "#3f3874"])
    # 11: the morning
    k.into("11"); dome(k, (137, 0, 336), 160, [(-60, "#8a6a7a"), (0, "#ffe09a"), (4, "#ffcf7a"), (9, "#ffb070"), (17, "#ff9a88"), (28, "#e08ab0"), (44, "#a888cc"), (62, "#8a8ad8"), (90, "#7a88dc")], 4, "#fff2b8"); ground(k, (137, 400), 1.0, 105, DEEP11, ["#8ab05a", "#9a8a6a", "#a8809a"])


C10_ = (44.0, 375.5)
