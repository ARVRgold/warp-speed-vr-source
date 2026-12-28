#!/usr/bin/env python3
"""Pictures of THE HULL's third coat as cut shapes, no textures: lists of (corners, color), the later one lies on top. Decks are drawn from above (x east, z north), walls from the front (to the right, up)."""
import math

import numpy as np

INK, BONE, RED, TEAL, NAVY, BLUE, GOLD, PINK, ORANGE, FLAME, NIGHT, MINT, PLUM, SKIN, BLOOD, SLATE = "#0c0a14", "#f0e4c4", "#d42a20", "#0f7672", "#16245c", "#2350b4", "#f2b020", "#ee4a92", "#ee6418", "#ffd23c", "#181226", "#2cbf96", "#35245c", "#f08a5c", "#8a1420", "#8fb0b8"


def arr(p):
    return np.asarray(p, float)


def area(p):
    p = arr(p); q = np.roll(p, -1, 0); return 0.5 * float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum())


def grow(p, w):
    """The same shape w meters bigger all round, long points cut short."""
    p = arr(p); p = p if area(p) > 0 else p[::-1]; a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p; n = lambda d: np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; n0, n1 = n(a), n(b); m = n0 + n1; L = np.linalg.norm(m, axis=1); m = m / np.maximum(L, 1e-9)[:, None]; return p + m * (w / np.maximum((m * n1).sum(1), 0.42))[:, None]  # noqa: E731


def inked(p, col, w=0.42):
    return [(grow(p, w), INK), (arr(p), col)]


def oval(x, y, rx, ry=None, n=12, turn=0.0, a0=0.0):
    a = np.arange(n) * 2 * math.pi / n + a0; ry = rx if ry is None else ry; q = np.stack([rx * np.cos(a), ry * np.sin(a)], 1); c, s = math.cos(turn), math.sin(turn); return q @ np.array([[c, s], [-s, c]]) + [x, y]


def box(x0, x1, y0, y1):
    return arr([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def mirror(shapes, axis=1, about=0.0):
    out = []
    for p, c in shapes:
        q = arr(p).copy(); q[:, axis] = 2 * about - q[:, axis]; out.append((q, c))
    return out


def move(shapes, dx=0.0, dy=0.0, k=1.0):
    return [(arr(p) * k + [dx, dy], c) for p, c in shapes]


# ================================================================================================= the deck, bow to stern
HEAD = [(-149.4, 0), (-148.4, -6.4), (-146.0, -11.8), (-141.2, -14.2), (-133.0, -14.6), (-124.0, -16.6), (-114.0, -16.4), (-107.2, -13.6), (-107.2, 13.6), (-114.0, 16.4), (-124.0, 16.6), (-133.0, 14.6), (-141.2, 14.2), (-146.0, 11.8), (-148.4, 6.4)]


def snout():
    """The raised foredeck (y 21, x -148.6 to -136.2) carries the front of the shark's head; the two capstans at (-143.4, +-8.9) are its pupils."""
    out = [(box(-160, -130, -30, 30), TEAL)] + inked(HEAD, SLATE, 0.7)
    for q in (-1, 1):
        out += [(oval(-143.0, q * 9.0, 4.7, 3.5, 14, -0.25 * q), INK), (oval(-143.0, q * 9.0, 4.1, 2.9, 14, -0.25 * q), FLAME), (arr([(-148.0, q * 7.6), (-146.4, q * 5.0), (-137.2, q * 4.6), (-137.0, q * 5.8), (-141.0, q * 6.4), (-145.0, q * 7.0)]), INK)]
        out += [(arr([(-147.4, q * 1.5), (-145.4, q * 2.9), (-144.6, q * 2.3), (-146.4, q * 1.2)]), INK)] + [(arr([(x, q * 0.3), (x + 1.0, q * 3.4), (x + 1.7, q * 3.2), (x + 0.9, q * 0.3)]), "#5c7c88") for x in (-142.6, -140.4, -138.2)]
        out.append((arr([(-147.4, q * 19.4), (-144.8, q * 20.6), (-142.2, q * 19.8), (-139.4, q * 21.0), (-136.8, q * 19.8), (-139.6, q * 20.1), (-142.2, q * 18.8), (-145.0, q * 19.8)]), BONE))
    return out


def shark():
    """Bow, x -150 to -106: the hatch (x -130 to -116, z -8 to 8) is a shark's open mouth."""
    out = [(box(-160, -106, -30, 30), TEAL)]
    for k, (x, z, L) in enumerate(((-146, 19.5, 9), (-128, 21.2, 12), (-111, 18.5, 7), (-147, -18.5, 8), (-126, -21.4, 13), (-111, -18.0, 7))):      # cut waves
        out.append((arr([(x - L / 2, z), (x - L / 4, z + 1.0), (x, z + 0.2), (x + L / 4, z + 1.1), (x + L / 2, z + 0.1), (x + L / 4, z + 0.3), (x, z - 0.7), (x - L / 4, z + 0.2)]), BONE))
    head = HEAD
    out += inked(head, SLATE, 0.7) + [(arr([(-107.2, -9), (-113.5, -13.4), (-124, -13.8), (-131.6, -11.6), (-135.4, -6), (-136.0, 0), (-135.4, 6), (-131.6, 11.6), (-124, 13.8), (-113.5, 13.4), (-107.2, 9)]), INK)]
    out.append((arr([(-111.0, -9.0), (-114.0, -12.2), (-124, -12.8), (-131.0, -10.8), (-134.4, -5.6), (-135.0, 0), (-134.4, 5.6), (-131.0, 10.8), (-124, 12.8), (-114.0, 12.2), (-111.0, 9.0)]), BLOOD))
    teeth = [((x, -8.7), (x + 2.8, -8.7), (x + 1.4, -12.0)) for x in np.arange(-130.2, -116.5, 2.8)]; teeth += [((-130.7, z), (-130.7, z + 2.9), (-134.2, z + 1.45)) for z in np.arange(-8.7, 8.4, 2.9)]; teeth += [((-115.3, z), (-115.3, z + 2.9), (-112.0, z + 1.45)) for z in np.arange(-8.7, 8.4, 2.9)]
    for a, b, c in teeth + [(tuple(q * (1, -1)) for q in map(arr, t)) for t in teeth if abs(t[0][1] + 8.7) < 0.01 and t[1][1] == t[0][1]]:
        out.append((arr([a, b, c]), BONE))
    for q in (-1, 1):
        out += [(oval(-139.6, q * 5.6, 2.3, 1.7, 9, 0.5 * q), INK), (oval(-139.6, q * 5.6, 1.7, 1.15, 9, 0.5 * q), FLAME), (oval(-139.4, q * 5.5, 0.7, 0.7, 6), INK), (arr([(-142.6, q * 6.2), (-137.0, q * 8.8), (-136.6, q * 7.7), (-142.0, q * 5.2)]), INK), (arr([(-147.0, q * 1.2), (-145.6, q * 1.9), (-145.4, q * 1.2)]), INK)]
    return out


def ring():
    """Round the stage, x -106 to -58: dark and calm, so that whoever stands up there reads. Only the ropes of a boxing ring."""
    out = [(box(-106, -58, -30, 30), PLUM)]
    for w, c in ((19.6, INK), (19.0, RED), (18.2, INK), (17.8, PLUM)):
        out.append((box(-104.4 - (w - 17.8) * 0.8, -59.6 + (w - 17.8) * 0.8, -w, w), c))
    return out


def star():
    """x -58 to -5: a sailor's star round the hatch where the moon falls in (x -34 to -14, z -10 to 10)."""
    cx, out = -24.0, [(box(-58, -5, -30, 30), BLUE)]; out += [(oval(cx, 0, 20.6, 20.6, 24, 0, math.pi / 24), INK), (oval(cx, 0, 19.8, 19.8, 24, 0, math.pi / 24), GOLD), (oval(cx, 0, 18.2, 18.2, 24, 0, math.pi / 24), INK), (oval(cx, 0, 17.6, 17.6, 24, 0, math.pi / 24), NAVY)]
    for k in range(16):
        if k % 2:
            continue
        a = k * math.pi / 8; R = {0: 32.0, 4: 22.6, 8: 33.0, 12: 22.6}.get(k, 25.0); r = 12.5; tip = arr([math.cos(a), math.sin(a)]) * R; s0, s1 = (arr([math.cos(a + e), math.sin(a + e)]) * r for e in (-math.pi / 8, math.pi / 8)); body = arr([(0, 0), s0, tip, s1]) + [cx, 0]
        out += [(grow(body, 0.55), INK), (arr([(0, 0), s0, tip]) + [cx, 0], BONE), (arr([(0, 0), tip, s1]) + [cx, 0], RED)]
    for (x, z) in ((-52, 18.6), (-52, -18.6), (-9.0, 19.8), (-9.0, -19.8)):
        a = np.arange(10) * math.pi / 5 + math.pi / 10; r = np.where(np.arange(10) % 2, 0.95, 2.5); out.append((np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1), GOLD))
    return out


def heart():
    """x -5 to 31: a heart with a dagger through it. The squat's hatch (x 2 to 22, z -10 to 10) is the hole in it."""
    out = [(box(-5, 31, -30, 30), PINK)]
    for k in range(14):                                                      # rays behind it
        a = (k + 0.5) * 2 * math.pi / 14; out.append((arr([(12, 0), (12 + 40 * math.cos(a - 0.07), 40 * math.sin(a - 0.07)), (12 + 40 * math.cos(a + 0.07), 40 * math.sin(a + 0.07))]), BONE))
    half = [(28.6, 0), (22.4, 6.4), (16.0, 12.0), (9.0, 15.8), (3.2, 16.6), (-1.0, 14.4), (-3.2, 10.0), (-2.8, 5.0), (0.8, 0)]; H = arr(half + [(x, -z) for x, z in half[-2:0:-1]]); out += inked(H, RED, 0.75)
    out += [(arr([(-0.6, 10.4), (0.0, 12.6), (2.4, 14.2), (6.0, 14.4), (6.0, 13.2), (2.8, 12.8), (1.2, 11.6), (0.8, 10.0)]), BONE), (arr([(26.6, 0.0), (22.0, 1.4), (22.0, -1.4)]), BLOOD)]
    blade = arr([(23.0, 14.6), (25.6, 14.6), (25.2, 9.6), (22.6, 9.8)]); out += inked(blade, SLATE, 0.35) + inked([(21.2, 14.6), (27.6, 14.6), (27.6, 16.0), (21.2, 16.0)], GOLD, 0.35) + inked([(23.4, 16.2), (25.4, 16.2), (25.8, 21.6), (23.0, 21.6)], NAVY, 0.35)      # the dagger comes in from the north rail
    out += inked([(22.8, -12.0), (25.0, -11.4), (24.6, -17.0), (23.6, -21.8), (22.4, -17.0)], SLATE, 0.35)      # and out toward the south one
    for (x, z) in ((20.4, -18.4), (26.8, -15.0), (19.0, -21.4)):
        out.append((arr([(x, z + 1.6), (x + 0.8, z), (x, z - 0.9), (x - 0.8, z)]), RED))
    return out


def tongues(X0, z0, z1, tips, back):
    """A front of flames: rooted at x = X0, licking west. tips: (x of the point, z)."""
    P = [(X0, z1)]; T = sorted(tips, key=lambda q: -q[1]); 
    for k, (x, z) in enumerate(T):
        if k:
            m = (T[k - 1][1] + z) / 2; P += [(back[k - 1] + 2.4, m + 0.9), (back[k - 1], m), (back[k - 1] + 2.2, m - 0.9)]
        up = 1 if k % 2 else -1; P += [((X0 + 2 * x) / 3 if k == 0 else (back[k - 1] * 0.45 + x * 0.55), z + 1.7), (x, z + 0.6 * up), ((back[min(k, len(back) - 1)] * 0.45 + x * 0.55), z - 1.5)]
    return arr(P + [(X0, z0)])


def flames():
    """x 31 to 78: the tower's mouth breathes fire down the deck, round the two furnace hatches (x 40 to 56 and 68 to 76, z -8 to 8)."""
    out = [(box(31, 78, -30, 30), NIGHT)]
    A = tongues(78.2, -21.0, 21.0, [(46, 19.6), (35.5, 14.0), (42, 9.4), (32.4, 4.6), (34.5, -1.6), (32.2, -6.4), (43, -10.6), (35.0, -15.4), (50, -20.0)], [52, 45, 41, 37.5, 37.5, 41, 47, 53]); out += inked(A, RED, 0.7)
    B = tongues(78.2, -17.0, 17.0, [(56, 16.0), (43.5, 12.4), (37.4, 5.6), (38.6, -3.4), (45.0, -11.0), (55, -16.0)], [58, 47.5, 42.5, 44.5, 57]); out.append((B, ORANGE))
    C = tongues(78.2, -12.0, 12.0, [(60.5, 11.2), (57.8, 3.0), (58.6, -4.6), (62.0, -11.4)], [65.5, 63.5, 65.0]); out.append((C, FLAME)); return out


def stern():
    """x 108 to 165: a dart board round the helipad (146, 0), mint and black."""
    cx, out = 146.0, [(box(108, 170, -30, 30), NIGHT)]; n = 20
    for k in range(0, n, 2):
        a0, a1 = (k - 0.5) * 2 * math.pi / n, (k + 0.5) * 2 * math.pi / n; out.append((arr([(cx, 0), (cx + 60 * math.cos(a0), 60 * math.sin(a0)), (cx + 60 * math.cos(a1), 60 * math.sin(a1))]), MINT))
    for r0, r1 in ((26.0, 28.4), (15.8, 18.2)):
        for k in range(n):
            a0, a1 = (k - 0.5) * 2 * math.pi / n, (k + 0.5) * 2 * math.pi / n; out.append((arr([(cx + r * math.cos(a), r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]), RED if k % 2 == 0 else BONE))
    return out


DECK = ((-150.0, -106.0, shark), (-106.0, -58.0, ring), (-58.0, -5.0, star), (-5.0, 31.0, heart), (31.0, 78.0, flames), (78.0, 108.0, None), (108.0, 166.0, stern))


# ================================================================================================= the floors of the holds
def tongue():
    """The porch: the bow's stairs lead on over a tongue between two rows of teeth."""
    out = [(box(-150.5, -114, -23, 23), BLOOD)]; T = arr([(-150.5, 8.5), (-128, 9.5), (-121, 7.6), (-117.4, 3.4), (-116.8, 0), (-117.4, -3.4), (-121, -7.6), (-128, -9.5), (-150.5, -8.5)]); out += inked(T, RED, 0.6) + [(arr([(-150.5, 0.6), (-122.0, 0.25), (-121.0, 0), (-122.0, -0.25), (-150.5, -0.6)]), BLOOD)]
    for q in (-1, 1):
        for k in range(6):
            x = -149.6 + 5.9 * k; out += [(arr([(x, q * 23), (x + 5.3, q * 23), (x + 4.2, q * 17.2), (x + 2.6, q * 15.8), (x + 1.0, q * 17.2)]), BONE)]
    return out


def keys():
    """The organ's hold: the floor is its keyboard."""
    out = [(box(-114, -78, -23, 23), "#3a1c10"), (box(-112.6, -79.4, -5.2, 12.9), INK)]
    for k in range(12):
        x = -112.0 + 2.72 * k; out.append((box(x, x + 2.44, -4.6, 12.3), BONE))
    for k in range(11):
        if k % 7 not in (2, 6):
            x = -112.0 + 2.72 * (k + 1) - 0.14; out.append((box(x - 0.8, x + 0.8, 2.4, 12.6), INK))
    return out


def petals():
    """Under the star: its light has fallen through the hatch and lies round the shaft (x -30 to -18, z -7 to 7)."""
    cx, out = -24.0, [(box(-42, -6, -23, 23), NAVY)]
    for k in range(8):
        a = (k + 0.5) * math.pi / 4; R = 21.0 if k in (1, 2, 5, 6) else 17.0; s0, s1 = (arr([math.cos(a + e), math.sin(a + e)]) * 10.5 for e in (-0.30, 0.30)); tip = arr([math.cos(a), math.sin(a)]) * R; out += [(arr([(0, 0), s0, tip]) + [cx, 0], BONE), (arr([(0, 0), tip, s1]) + [cx, 0], BLUE)]
    return out


def dance():
    """The squat's dance floor."""
    out = [(box(-6, 30, -23, 23), PINK)]
    for i in range(8):
        for j in range(6):
            if (i + j) % 2 == 0:
                out.append((box(-6 + 4.5 * i, -1.5 + 4.5 * i, -12.7 + 5.0 * j, -7.7 + 5.0 * j), NIGHT))
    return out


def ember():
    """In front of the furnace door (48, 13.9)."""
    out = [(box(30, 66, -23, 23), NIGHT)]; f = lambda s, d: [(48 - 5.2 * s, 14.5), (48 - 9.5 * s, 7 - d), (48 - 7.0 * s, 2 - d), (48 - 9.0 * s, -5 - d), (48 - 4.6 * s, -1 - d), (48 - 3.4 * s, -9 - d), (48 + 0.2 * s, -2.5 - d), (48 + 3.0 * s, -12 - d), (48 + 4.6 * s, -1.5 - d), (48 + 9.4 * s, -6 - d), (48 + 7.4 * s, 2 - d), (48 + 9.8 * s, 6 - d), (48 + 5.2 * s, 14.5)]  # noqa: E731
    out += inked(f(1.5, 3.0), RED, 0.6) + [(arr(f(1.05, -1.0)), ORANGE), (arr(f(0.62, -5.0)), FLAME)]; return out


def cog():
    """The engine room: the wheel that drives it."""
    out = [(box(66, 114, -23, 23), "#12463c")]; P = []
    for k in range(12):
        a = k * math.pi / 6; P += [(92 + r * math.cos(a + e), r * math.sin(a + e)) for r, e in ((7.0, -0.17), (9.4, -0.11), (9.4, 0.11), (7.0, 0.17))]
    out += inked(P, GOLD, 0.45) + [(oval(92, 0, 3.6, 3.6, 12), INK), (oval(92, 0, 2.9, 2.9, 12), "#12463c")]
    return out


HOLD = ((-150.0, -114.0, tongue), (-114.0, -78.0, keys), (-42.0, -6.0, petals), (-6.0, 30.0, dance), (30.0, 66.0, ember), (66.0, 114.0, cog))


# ================================================================================================= the bridge tower: THE BOSUN
def face():
    """The front of the tower, 40 m wide, y 18 to 42: the arch (7.5 half wide, straight to 22.5, top 29.4) is the mouth, the portholes at 14 are the pupils."""
    out = [(box(-21, 21, 17, 43), SKIN)]
    beard = [(-21, 17), (-21, 29.0), (-18.6, 27.4), (-17.4, 29.6), (-15.6, 26.6), (-14.2, 28.8), (-12.4, 25.6), (-10.8, 27.0), (-9.0, 17)]; out += [(arr(beard), NAVY)] + mirror([(arr(beard), NAVY)], 0)
    arch = lambda r, y0=17.0: arr([(-7.5 - r, y0), (-7.5 - r, 22.5)] + [((-7.5 - r) * math.cos(t), 22.5 + (6.9 + r) * math.sin(t)) for t in np.linspace(0, math.pi, 13)[1:-1]] + [(7.5 + r, 22.5), (7.5 + r, y0)])  # noqa: E731
    out += [(arch(4.4), INK), (arch(3.8), BLOOD)]
    rim, ed = arch(0.2), arch(3.0)
    for k in range(len(rim) - 1):                                            # teeth all the way round, one of them gold, one of them gone
        a, b, c, d = rim[k], rim[k + 1], ed[k + 1], ed[k]
        parts = 2 if k in (0, len(rim) - 2) else 1
        for j in range(parts):
            f = lambda p, q, t: p + (q - p) * t; t0, t1 = (j + 0.06) / parts, (j + 0.94) / parts  # noqa: E731
            if k == 4:
                continue
            out.append((arr([f(a, b, t0), f(a, b, t1), f(d, c, t1 - 0.06), f(d, c, t0 + 0.06)]), GOLD if k == 9 else BONE))
    out += [(oval(0, 33.1, 6.9, 4.5, 18), INK), (oval(0, 33.1, 6.3, 3.9, 18), RED), (arr([(-4.9, 34.0), (-4.2, 35.6), (-2.4, 36.3), (-2.2, 35.7), (-3.7, 35.0), (-4.3, 33.8)]), BONE)]      # nose: the open window (z +-4, y 31 to 34.6) is its nostril
    for q in (-1, 1):
        out += [(oval(q * 14, 33.2, 5.0, 3.0, 14), INK), (oval(q * 14, 33.2, 4.4, 2.4, 14), BONE), (oval(q * 14, 33.3, 2.0, 2.0, 12), RED if q > 0 else GOLD), (oval(q * 14, 33.3, 1.5, 1.5, 10), INK)]
        out.append((arr([(q * 8.0, 34.2), (q * 8.6, 32.9), (q * 13.0, 35.0), (q * 19.8, 36.0), (q * 19.8, 37.4), (q * 12.4, 37.0)]), INK))      # brows
    scarf = [(-21, 43), (-21, 36.6), (-14, 36.9), (-7, 36.5), (0, 36.9), (7, 36.5), (14, 36.9), (21, 36.6), (21, 43)]; out += [(arr(scarf) - [0, 0.45], INK), (arr(scarf), RED)]
    for k in range(9):
        out.append((oval(-18.4 + 4.6 * k, 41.0, 0.62, 0.62, 7), BONE))
    return out


def side(front):
    """The long sides, x 78 to 108: cheek and ear toward the bow, then hair, a scarf over it, a striped shirt below. front: +1 when the bow is on the right."""
    out = [(box(-16, 16, 17, 43), NAVY)]
    for k in range(3):
        out.append((box(-16, 16, 18.0 + 4.0 * k, 20.0 + 4.0 * k), BONE))
    out.append((arr([(-16, 29.8), (-16, 43), (16, 43), (16, 27.0), (13.0, 28.6), (9.0, 27.6), (5.0, 29.6), (1.0, 28.2), (-4.0, 30.2), (-9.0, 28.8)]), INK))
    out.append((arr([(15.9, 17), (15.9, 43), (7.6, 43), (8.6, 33.0), (7.0, 30.0), (9.4, 26.4), (8.2, 23.0), (10.8, 17)]), SKIN)); out.append((arr([(16, 17), (16, 28.8), (13.8, 26.6), (12.6, 28.0), (10.4, 24.0), (10.8, 17)]), NAVY))
    out += inked([(3.6, 29.9), (6.6, 30.4), (7.4, 33.0), (6.0, 35.2), (3.0, 35.0), (1.8, 32.4)], SKIN, 0.4) + [(oval(3.4, 28.6, 1.3, 1.5, 9), GOLD), (oval(3.4, 28.6, 0.75, 0.95, 7), INK)]
    scarf = [(-16, 43), (-16, 35.6), (-9, 36.4), (-2, 36.2), (6, 36.8), (16, 36.6), (16, 43)]; out += [(arr(scarf) - [0, 0.45], INK), (arr(scarf), RED)]
    for k in range(7):
        out.append((oval(-13.6 + 4.5 * k, 41.0, 0.62, 0.62, 7), BONE))
    return out if front > 0 else mirror(out, 0)


def back():
    """The back, toward the helipad: the shirt, the hair, the knot of the scarf."""
    out = [(box(-21, 21, 17, 43), NAVY)]
    for k in range(3):
        out.append((box(-21, 21, 18.0 + 4.0 * k, 20.0 + 4.0 * k), BONE))
    out.append((arr([(-21, 43), (-21, 29.6), (-15, 28.0), (-10, 30.0), (-9.4, 30.8), (0, 32.4), (9.4, 30.8), (10, 30.0), (15, 28.0), (21, 29.6), (21, 43)]), INK)); out.append((arr([(-21, 43), (-21, 35.6), (-8, 36.6), (0, 35.2), (8, 36.6), (21, 35.6), (21, 43)]), RED))
    for q in (-1, 1):
        out += inked([(q * 0.8, 36.6), (q * 6.4, 33.2), (q * 8.6, 30.6), (q * 4.4, 31.4), (q * 0.6, 34.6)], RED, 0.4)
    out += inked(oval(0, 36.0, 1.9, 1.6, 8), RED, 0.4)
    for k in range(9):
        out.append((oval(-18.4 + 4.6 * k, 41.0, 0.62, 0.62, 7), BONE))
    return out


def roof():
    """The tower's roof, x 78 to 108: the scarf from above, dots and the folds that run to its knot at the back."""
    out = [(box(70, 115, -25, 25), INK), (box(79.0, 107.0, -19.0, 19.0), RED)]
    for z0, z1 in ((-19.0, -14.4), (-9.0, -6.2), (6.2, 9.0), (14.4, 19.0)):
        out.append((arr([(79.0, z0), (79.0, z1), (107.0, (z0 + z1) * 0.06 + 0.5), (107.0, (z0 + z1) * 0.06 - 0.5)]), BLOOD))
    for i, x in enumerate((82.6, 88.2, 93.8, 99.4)):
        for z in np.arange(-15.0 + 3.0 * (i % 2), 16.0, 6.0):
            out.append((oval(x, z, 1.35, 1.35, 8, 0, 0.39), BONE))
    return out


def cones(xs):
    """The speaker stacks beside the stage: one cone in every box."""
    out = [(box(-110, -50, 17, 27), "#2a2040")]
    for x in xs:
        for y in (19.25, 21.75, 24.25):
            out += [(oval(x, y, 1.08, 1.08, 10), PINK), (oval(x, y, 0.92, 0.92, 10), INK), (oval(x, y, 0.36, 0.36, 6), FLAME)]
    return out


def jaw(y0, y1, up, col):
    """The casings of the engine, x 71 to 105: teeth, from the top edge down or from the bottom edge up."""
    out = [(box(60, 115, y0 - 1, y1 + 1), col)]; n = 12; w = 34.0 / n; h = 1.7; e, f = (y0, 1.0) if up else (y1, -1.0); out.append((arr([(60, e), (115, e), (115, e + 0.35 * f), (60, e + 0.35 * f)]), INK))
    for k in range(n):
        x = 71.0 + w * k; out += [(arr([(x, e + 0.3 * f), (x + w, e + 0.3 * f), (x + w / 2, e + (h + 0.55) * f)]), INK), (arr([(x + 0.24, e + 0.3 * f), (x + w - 0.24, e + 0.3 * f), (x + w / 2, e + h * f)]), BONE)]
    return out


# ================================================================================================= boxes with faces
def crate_face(L, k):
    """A container's long side, L x 2.6 m, centered: three beasts."""
    base, gum, eye = ((PINK, INK, FLAME), (MINT, INK, BONE), (GOLD, INK, RED))[k]; h = L / 2; out = [(box(-h, h, 0, 2.7), base)]; n = 7
    jaw = [(-h * 0.8, 1.35), (h * 0.8, 1.35), (h * 0.7, 0.35), (-h * 0.7, 0.35)]; out.append((arr(jaw), gum))
    for j in range(n):
        x = -h * 0.76 + (h * 1.52) * j / n; w = h * 1.52 / n; out += [(arr([(x, 1.35), (x + w, 1.35), (x + w / 2, 0.78)]), BONE), (arr([(x + w * 0.1, 0.35), (x + w * 0.9, 0.35), (x + w * 0.5, 0.85)]), BONE)]
    for q in (-1, 1):
        out += [(oval(q * h * 0.42, 1.95, 0.56, 0.42, 8), INK), (oval(q * h * 0.42, 1.95, 0.42, 0.29, 8), eye), (oval(q * h * 0.40, 1.93, 0.16, 0.2, 5), INK), (arr([(q * h * 0.16, 2.02), (q * h * 0.16, 2.24), (q * h * 0.70, 2.62), (q * h * 0.70, 2.38)]), INK)]
    return out
