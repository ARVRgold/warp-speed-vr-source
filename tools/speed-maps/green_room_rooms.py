"""Light, walls and the front of THE GREEN ROOM: every room is a little theater (curtains, bulbs, pelmet) toward the well; two colors of light far
apart in each; pictures on the walls. Called by build_green_room.py. Coordinates inside `with k.here(0, 0)`: map x and z, y from the floor."""
import math

import numpy as np

import green_room_art as art
import green_room_giants as giants
from roomkit import mf, rgb, unit, rod, octa

W = 0.27                                                                     # how far a wall's face stands from its grid line
# room -> main lamps (x, z, power), hanging height; the other color and where it burns (x, z, y, power, reach)
LIGHT = {
    "traps": [((-13.2, 7.4, 16), (-5.4, 8.6, 15)), "#3ad0ff", ((-16.6, 11.6, 2.2, 9, 9), (-2.0, 11.6, 2.0, 8, 8))],
    "boiler": [((4.6, 7.6, 24), (13.6, 7.4, 24)), "#ffc23a", ((8.0, 11.9, 3.2, 12, 9), (16.8, 6.0, 2.2, 8, 7), (8.4, 6.6, 1.6, 9, 7))],
    "graves": [((-13.6, -7.2, 19), (-6.0, -7.4, 19)), "#ff7a3a", ((-16.8, -9.4, 1.6, 9, 9), (-0.4, -9.4, 1.6, 9, 9))],
    "prompt": [((6.8, -6.8, 11), (13.6, -7.2, 13)), "#ff5ab0", ((3.0, -9.4, 2.0, 9, 9), (16.8, -9.2, 2.2, 8, 8))],
    "mail": [((-14.2, 7.6, 12), (-9.4, 9.4, 12)), "#5ac8ff", ((-8.2, 11.8, 2.6, 9, 9), (-16.8, 6.2, 2.0, 7, 8))],
    "green": [((-4.4, 8.4, 11), (4.6, 8.4, 11), (0.0, 11.4, 12)), "#ff4ad0", ((-6.9, 13.8, 2.2, 10, 10), (6.9, 10.4, 2.4, 9, 9))],
    "hair": [((10.4, 7.0, 12), (14.6, 8.0, 11)), "#ff5aa0", ((16.9, 11.8, 2.8, 9, 9), (8.2, 11.8, 2.4, 9, 9))],
    "food": [((-14.0, -7.2, 12), (-6.4, -7.0, 12), (-11.6, -10.6, 9)), "#4ad8c8", ((-16.9, -11.8, 2.2, 9, 9), (-0.8, -10.6, 2.6, 9, 9))],
    "rain": [((4.2, -6.8, 11), (12.4, -6.4, 11)), "#ffb03a", ((1.0, -11.9, 2.6, 9, 9), (16.6, -11.6, 2.6, 10, 10))],
    "robes": [((-14.6, 7.2, 12), (-9.6, 10.2, 12)), "#ffd05a", ((-16.9, 11.8, 2.6, 9, 9), (-8.2, 6.4, 2.2, 8, 8))],
    "mirror": [((-4.6, 9.6, 9), (2.2, 7.2, 9)), "#ff4a9a", ((-6.9, 11.8, 2.8, 9, 9), (6.8, 6.4, 2.8, 9, 9))],
    "faces": [((9.4, 6.8, 11), (14.2, 8.2, 12)), "#3ae0b0", ((16.9, 11.8, 2.4, 9, 9), (8.2, 9.4, 2.2, 8, 8))],
    "props": [((-13.4, -6.8, 13), (-5.6, -7.6, 13), (-10.6, -11.0, 10)), "#ffa83a", ((-16.9, -7.4, 2.2, 9, 9), (-0.6, -11.8, 2.2, 10, 10))],
    "walk": [((15.0, -8.6, 13), (4.6, -6.3, 9)), "#ffb03a", ((3.0, -6.0, 2.4, 7, 8), (9.8, -6.4, 2.2, 8, 8))],
    "diva": [((-14.8, 7.0, 12), (-7.6, 9.6, 12)), "#5ae0ff", ((-16.9, 11.8, 2.6, 9, 9), (-5.6, 6.2, 2.6, 8, 8))],
    "quick": [((-3.4, 7.0, 10), (3.0, 9.6, 11)), "#ffe05a", ((4.6, 13.8, 2.6, 10, 10), (-4.6, 13.8, 2.4, 8, 8))],
    "under": [((14.2, 8.8, 9),), "#ff9a5a", ((16.8, 6.2, 2.4, 9, 9), (6.0, 11.8, 2.4, 9, 9))],
    "paintshop": [((-13.6, -7.4, 10), (-6.6, -7.4, 10)), "#ff5ac8", ((-16.9, -9.4, 2.0, 9, 9), (-2.9, -6.0, 2.4, 9, 9))],
    "thunder": [((3.0, -9.6, 13), (10.4, -7.0, 13), (14.6, -10.8, 11)), "#a8ff5a", ((1.0, -11.9, 2.4, 10, 10), (16.9, -8.6, 2.4, 9, 9))],
    "star": [((-9.4, 10.6, 9), (-15.4, 6.6, 8)), "#7a7aff", ((-16.9, 11.8, 3.0, 10, 10), (-3.2, 6.4, 2.6, 9, 9))],
    "pulleys": [((3.2, 7.0, 12), (12.6, 7.4, 12)), "#ff9a3a", ((16.9, 11.8, 2.6, 10, 10), (-1.6, 11.8, 2.4, 9, 9))],
    "planets": [((-13.0, -6.8, 13), (-5.6, -6.6, 13)), "#ffb85a", ((-16.9, -9.4, 2.2, 9, 9), (1.6, -9.2, 2.4, 10, 10))],
    "pigeons": [((4.8, -6.6, 11), (12.8, -6.8, 11)), "#5ab8ff", ((3.0, -9.4, 2.4, 9, 9), (16.9, -9.2, 2.6, 9, 9))],
    "crawl": [((-8.8, 13.8, 6), (0.0, 13.8, 6), (8.8, 13.8, 6)), "#5aa8ff", ((-11.8, 13.8, 2.4, 5, 7), (11.8, 13.8, 2.4, 5, 7))],
}
SHADES = ("red", "moss", "sea", "mustard", "plum", "pink")
# pictures on walls: room -> rows (cell, wall, along, y middle, w, h[, tint]); wall: n s e w of the room, or a coordinate ("z", 7.5, side)
PICTURES = {
    "mail": [("gr_letters", "w", 8.6, 1.5, 2.2, 2.2), ("gr_bill:0", "n", -10.6, 2.0, 1.0, 2.0), ("gr_letters", "e", 6.35, 3.6, 1.4, 1.3)],
    "green": [("gr_faces", "n", 0.0, 3.2, 4.4, 2.0), ("gr_bill:1", "w", 9.6, 2.2, 1.1, 2.2), ("gr_bill:3", "e", 11.4, 2.2, 1.1, 2.2), ("gr_bill:2", "n", -4.6, 2.2, 1.0, 2.0), ("gr_bill:0", "n", 4.6, 2.2, 1.0, 2.0)],
    "hair": [("gr_mirror", "n", 10.6, 2.0, 1.8, 1.8), ("gr_mirror", "n", 13.4, 3.4, 1.4, 1.4), ("gr_mirror", "e", 8.0, 2.1, 1.7, 1.7)],
    "food": [("gr_bill:1", "w", -9.6, 2.2, 1.1, 2.2), ("gr_faces", "n1", -11.6, 3.0, 2.6, 1.3), ("shelfstuff:0", "s", -12.6, 2.6, 3.0, 1.5, (1.3, 1.2, 1.1)), ("gr_fridge", "s", -5.4, 1.2, 1.1, 2.3), ("shelfstuff:0", "s", -3.2, 2.9, 2.2, 1.1, (1.3, 1.2, 1.1))],
    "rain": [("gr_backdrop", "s", 11.4, 2.6, 5.4, 3.0), ("gr_bill:3", "e", -9.6, 1.9, 1.1, 2.2)],
    "traps": [("gr_bill:2", "n", -8.6, 2.0, 1.2, 2.4), ("gr_ear", "w", 8.6, 2.4, 1.6, 1.6), ("grille", "n", -4.0, 2.8, 1.0, 1.0)],
    "boiler": [("gr_bill:1", "n", 5.4, 2.2, 1.1, 2.2), ("gr_boiler", "e", 8.8, 2.4, 1.6, 1.6), ("grille", "n", 8.4, 3.0, 1.2, 1.0)],
    "graves": [("gr_bill:3", "s", -8.0, 2.2, 1.2, 2.4), ("gr_mirror", "s", -4.8, 2.4, 1.5, 1.5), ("gr_faces", "s", -11.6, 2.8, 3.0, 1.5)],
    "prompt": [("gr_ear", "s", 9.0, 2.3, 2.6, 2.6), ("gr_ear", "e", -7.4, 2.2, 1.6, 1.6), ("gr_bill:0", "s", 5.4, 2.1, 1.1, 2.2)],
    "robes": [("gr_coats", "w", 8.8, 2.2, 3.4, 1.8), ("gr_bill:0", "n", -9.0, 2.2, 1.1, 2.2), ("gr_mirror", "e", 6.4, 2.2, 1.5, 1.7)],
    "mirror": [("gr_mirror", "n", -6.2, 2.1, 1.6, 2.0), ("gr_mirror", "n", -1.2, 2.1, 1.8, 2.2), ("gr_mirror", "n", 5.2, 2.1, 1.8, 2.2), ("gr_bill:0", "e", 6.4, 2.2, 1.0, 2.0), ("gr_mirror", "w", 6.4, 2.2, 1.6, 2.0)],
    "faces": [("gr_faces", "e", 9.0, 2.2, 4.6, 2.4), ("gr_faces", "n", 14.6, 2.6, 3.2, 1.7), ("gr_mirror", "w", 6.4, 2.2, 1.6, 1.8)],
    "props": [("shelfstuff:0", "w", -8.6, 2.0, 3.6, 2.4, (1.2, 1.2, 1.4)), ("gr_shark", "s", -9.4, 2.9, 3.4, 1.7), ("gr_faces", "s", -3.4, 2.7, 3.2, 1.6), ("gr_bill:2", "e", -9.8, 2.1, 1.1, 2.2), ("shelfstuff:0", "s", -14.6, 3.0, 2.6, 1.2, (1.2, 1.2, 1.4))],
    "diva": [("gr_mirror", "w", 9.8, 2.4, 2.2, 2.2), ("gr_bill:0", "n", -14.6, 2.6, 1.3, 2.4), ("gr_bill:0", "n", -11.0, 2.2, 1.2, 2.4), ("gr_bill:0", "n", -7.6, 2.2, 1.2, 2.4)],
    "quick": [("gr_coats", "n", 1.6, 2.3, 3.6, 1.9), ("gr_bill:2", "w", 9.0, 2.2, 1.1, 2.2), ("gr_bill:1", "e", 11.6, 2.2, 1.1, 2.2)],
    "under": [("gr_bill:0", "n", 7.0, 2.2, 1.0, 2.0, (0.75, 0.8, 1.0)), ("gr_bill:1", "n", 12.2, 2.3, 1.0, 2.0, (0.75, 0.8, 1.0)), ("gr_bill:3", "e", 8.8, 2.2, 1.0, 2.0, (0.75, 0.8, 1.0)), ("gr_mirror", "n", 10.0, 2.9, 1.2, 1.2)],
    "paintshop": [("gr_backdrop", "s", -10.2, 2.4, 6.4, 3.4), ("gr_bill:2", "w", -8.6, 2.2, 1.1, 2.2), ("gr_faces", "e", -6.4, 2.6, 1.6, 0.9)],
    "thunder": [("gr_boiler", "e", -9.4, 2.4, 2.0, 2.0), ("gr_backdrop", "s", 10.6, 3.0, 3.6, 1.9, (0.7, 0.75, 1.1)), ("gr_bill:3", "s", 5.4, 2.2, 1.2, 2.4), ("gr_bill:2", "s", 14.6, 2.2, 1.1, 2.2)],
    "star": [("gr_backdrop", "w", 8.8, 2.4, 3.8, 2.2), ("gr_mirror", "n", -10.6, 2.3, 2.0, 2.2), ("gr_bill:1", "n", -7.8, 2.2, 1.1, 2.2), ("gr_bill:3", "n", -4.4, 2.2, 1.1, 2.2)],
    "pulleys": [("gr_shark", "n", 9.6, 2.8, 3.0, 1.5), ("gr_bill:2", "e", 8.8, 2.2, 1.1, 2.2), ("grille", "n", 4.0, 2.9, 1.2, 1.0), ("gr_bill:1", "n", 14.4, 2.2, 1.1, 2.2)],
    "planets": [("gr_faces", "s", -7.0, 2.6, 3.4, 1.7), ("gr_backdrop", "w", -7.6, 2.4, 3.2, 1.9), ("gr_bill:3", "s", -1.4, 2.2, 1.1, 2.2), ("gr_bill:0", "s", -11.6, 2.2, 1.1, 2.2)],
    "pigeons": [("gr_pigeon:0", "s", 5.4, 1.3, 1.0, 1.0), ("gr_pigeon:0", "s", 6.6, 2.4, 1.0, 1.0), ("gr_pigeon:1", "s", 9.8, 2.6, 1.9, 1.9), ("gr_pigeon:0", "s", 12.4, 3.1, 1.0, 1.0), ("gr_pigeon:0", "e", -8.8, 2.6, 1.0, 1.0), ("gr_pigeon:0", "e", -7.6, 1.6, 1.0, 1.0)],
    "crawl": [("gr_bill:0", "n", -6.4, 2.0, 1.0, 2.0), ("gr_bill:1", "n", 3.6, 2.0, 1.0, 2.0), ("tourcase:0", "n", -9.4, 1.0, 2.4, 1.2), ("gr_bill:3", "n", 8.4, 2.0, 1.0, 2.0)],
}


def wall_at(k, key, wall, u):
    L = k.spaces[key].level; x0, x1, z0, z1, _ = k.rect(key, L)
    for run in walls(k, L, key):                                             # the wall that really stands there (some rooms have an alcove)
        ax, pos, a, b, s, d = run; q = {"n": ("z", -1), "s": ("z", 1), "e": ("x", -1), "w": ("x", 1)}[wall[0]]
        if (ax, s) == q and a < u < b and (wall != "n1" or pos == z1) and (ax == "z" or (pos == x0 if s > 0 else pos == x1)):
            c = pos + s * (d + 0.02); return ((u, c), (0, 0, s)) if ax == "z" else ((c, u), (s, 0, 0))
    raise SystemExit("no wall for a picture: %s %s %.1f" % (key, wall, u))


def walls(k, L, key):
    """The walls of a room, seen from inside: (axis, line, from, to, side the room lies on, half thickness); neighbors in a row are one."""
    c, q = k.cell, {}
    for i in range(k.nx):
        for j in range(k.nz):
            if k.at(L, i, j) != key:
                continue
            for ax, m, s, u in (("x", i, 1, j), ("x", i + 1, -1, j), ("z", j, 1, i), ("z", j + 1, -1, i)):
                e = k._edge(L, ax, m if ax == "x" else i, j if ax == "x" else m)
                if e:
                    q.setdefault((ax, m, s, e[2]), []).append(u)
    for (ax, m, s, th), us in sorted(q.items()):
        us.sort(); a = us[0]; g0, h0 = (k.gx, k.gz) if ax == "x" else (k.gz, k.gx)
        for u, v in zip(us, us[1:] + [None]):
            if v != u + 1:
                yield ax, g0 + m * c, h0 + a * c, h0 + (u + 1) * c, s, th / 2
                a = v


# the lower meter of the walls: room -> surface, color (the far one of the two), color of the rail
DADO = {"green": ("planks", "#8a4ac0", "#ffc83a"), "mail": ("planks", "#5a58c8", "#fff0d8"), "hair": ("tiles", "#38b0a8", "#ff6aa0"), "food": ("tiles", "#38a8a0", "#ffe08a"), "robes": ("planks", "#6a3a9a", "#ffc83a"), "mirror": ("planks", "#5a4ac8", "#ffc83a"),
        "faces": ("planks", "#3aa88a", "#ffe08a"), "props": ("planks", "#d8843a", "#ffe08a"), "diva": ("planks", "#6a5ae0", "#ffd84a"), "quick": ("planks", "#3a50b0", "#ffc83a"), "under": ("planks", "#c8705a", "#ffe08a"), "star": ("planks", "#6a3ab0", "#ff5a7a"),
        "thunder": ("tin", "#5aa84a", "#ffe03a"), "pulleys": ("planks", "#d88a3a", "#ffe08a"), "planets": ("planks", "#d89a4a", "#ff6a9a"), "pigeons": ("planks", "#4a7ac0", "#fff0d8"), "traps": ("planks", "#3a7a9a", "#ffc83a"), "boiler": ("tin", "#c88a3a", "#ffe08a"),
        "graves": ("planks", "#b8683a", "#ffd05a"), "prompt": ("planks", "#b04a8a", "#ffe08a"), "rain": ("planks", "#d8943a", "#fff0d8"), "walk": ("planks", "#d8943a", "#fff0d8"), "paintshop": ("tin", "#e87ab0", "#5ad0ff"),
        "shaft": ("tin", "#e07a3a", "#ffe08a"), "rail": ("planks", "#2f9aa0", "#ffc83a")}


def molding(k, ax, u0, u1, y0, y1, face, back, s, color, under=False, ends=False):
    """A rail along a wall: its front and its top (under: its bottom), nothing nobody sees."""
    P = lambda u, y, o: (o, y, u) if ax == "x" else (u, y, o); V, N = [], []                                         # noqa: E731
    def q(a, n):
        a = np.array(a, float); f = np.cross(a[1] - a[0], a[2] - a[0]); V.append(a if f @ np.asarray(n, float) > 0 else a[::-1]); N.extend([n] * 4)
    q([P(u0, y0, face), P(u1, y0, face), P(u1, y1, face), P(u0, y1, face)], (s, 0, 0) if ax == "x" else (0, 0, s)); y = y0 if under else y1; q([P(u0, y, face), P(u1, y, face), P(u1, y, back), P(u0, y, back)], (0, -1.0 if under else 1.0, 0))
    for u, e in ((u0, -1.0), (u1, 1.0)) if ends else ():
        q([P(u, y0, face), P(u, y0, back), P(u, y1, back), P(u, y1, face)], (0, 0, e) if ax == "x" else (e, 0, 0))
    V = np.concatenate(V); I = np.array([t for i in range(0, len(V), 4) for t in ((i, i + 1, i + 2), (i, i + 2, i + 3))]); k.inked(mf.Mesh(V, I, np.array(N, float), np.zeros((len(V), 2))), color)


def posts(k):
    """Painted posts over the hairline joints where a partition meets the stepped outer wall (tools: check_slits.py)."""
    for L, x, z in ((1, -7.5, 12.5), (1, 7.5, 12.5), (2, -12.5, 12.5), (2, 12.5, 12.5), (3, -5.0, 12.5), (3, 5.0, 12.5), (3, -2.5, -10.0)):
        k.on(L)
        with k.here(0, 0):
            for sx in (-1, 1):
                k.inked(mf.box(0.07, 4.46, 0.34).move(x + sx * 0.255, 0.02, z), rgb("#ffc83a"))
            k.inked(mf.box(0.34, 4.46, 0.07).move(x, 0.02, z - math.copysign(0.255, z)), rgb("#ffc83a"))


def wainscots(k):
    """The lower meter in the room's other color with a rail on it, and a cornice under the ceiling: that is what makes a box a dressing room."""
    H = 1.08
    for key, L, (mat, color, rail) in [(q, k.spaces[q].level, v) for q, v in DADO.items() if q not in ("rail", "shaft")] + [(q, lv, DADO[q]) for q in ("rail", "shaft") for lv in range(5)]:
        k.on(L); tall = key in ("rain", "walk", "rail", "shaft")
        with k.here(0, 0):
            for ax, pos, a, b, s, d in walls(k, L, key):
                gaps = sorted((o[("x", "z")[ax == "x"]] - o["w"] / 2 - (0.26 if o["kind"] == "breach" else 0.02), o[("x", "z")[ax == "x"]] + o["w"] / 2 + (0.26 if o["kind"] == "breach" else 0.02)) for o in k.openings if o["level"] == L and o["axis"] == ax and abs(o[ax] - pos) < 0.1 and a < o[("x", "z")[ax == "x"]] < b and o["sill"] < H + 0.05)
                e = a + 0.02; runs = []
                for g0, g1 in gaps + [(b - 0.02, None)]:
                    if g0 - e > 0.12:
                        runs.append((e, g0))
                    e = g1 if g1 is not None else e
                at = lambda u, y, o: (pos + s * (d + o), y, u) if ax == "x" else (u, y, pos + s * (d + o)); n = (s, 0, 0) if ax == "x" else (0, 0, s)       # noqa: E731
                for u0, u1 in runs:
                    m = max(1, int(round((u1 - u0) / 1.7))); w = (u1 - u0) / m
                    for i in range(m):
                        u = u0 + w * (i + 0.5); k.quad(mat, at(u, H / 2, 0.015), n, w, H, uv=(u0 + w * i, 0, u0 + w * (i + 1), H), tint=rgb(color))
                    m = max(1, int(round((u1 - u0) / 3.0))); w = (u1 - u0) / m
                    for i in range(m):
                        molding(k, ax, u0 + w * i, u0 + w * (i + 1), H - 0.02, H + 0.08, pos + s * (d + 0.085), pos + s * d, s, rgb(rail), ends=m == 1)
                if not tall:
                    m = max(1, int(round((b - a) / 5.0))); w = (b - a) / m
                    for i in range(m):
                        molding(k, ax, a + w * i, a + w * (i + 1), 4.33, 4.49, pos + s * (d + 0.13), pos + s * d, s, rgb(rail) * 0.9, True)


# what hangs under the ceilings: room -> washing lines (from x, z to x, z, height, cutouts), strings of bulbs (from, to, height, bulbs, color)
HANG = {
    "mail": ((((-16.8, 6.4), (-8.0, 11.6), 3.9, ("gr_letter",) * 5 + ("gr_kiss",) + ("gr_letter",) * 4), ((-16.8, 11.6), (-10.8, 5.6), 3.8, ("gr_letter", "gr_rose", "gr_letter", "gr_letter", "gr_kiss", "gr_letter"))), ()),
    "green": ((), (((-7.0, 6.0), (1.0, 12.2), 4.1, 12, "#ffd05a"), ((7.0, 6.0), (-1.0, 12.2), 4.1, 12, "#ff6ab0"), ((-4.8, 14.4), (4.8, 12.8), 4.0, 11, "#6ad0ff"))),
    "hair": ((((8.0, 8.6), (17.0, 6.4), 3.9, ("gr_face:1", "g_mouth", "gr_face:3", "gr_kiss", "gr_face:0", "g_mouth", "gr_face:3")),), ()),
    "food": ((((-16.8, -10.8), (-9.0, -5.8), 3.9, ("skull", "boots", "g_mouth", "boots", "skull", "boots")),), (((-8.0, -5.8), (-0.6, -11.8), 4.0, 11, "#5affd8"),)),
    "mirror": ((), (((-7.0, 5.8), (7.0, 5.8), 4.2, 18, "#fff0c8"), ((-7.0, 11.8), (7.0, 11.8), 4.2, 18, "#fff0c8"), ((-7.2, 6.4), (6.6, 11.4), 4.1, 16, "#ff9ad0"))),
    "faces": ((((8.0, 6.0), (17.0, 11.6), 3.9, ("gr_face:0", "gr_face:1", "gr_face:2", "gr_face:3", "gr_face:1", "gr_face:0", "gr_face:3")),), ()),
    "props": ((((-16.8, -6.4), (-6.0, -11.8), 3.8, ("skull", "cards", "g_hand", "gr_star", "boots", "gr_rose", "skull", "g_hand")),), (((-6.0, -5.8), (-0.6, -11.6), 4.0, 9, "#ffb84a"),)),
    "diva": ((((-17.0, 6.0), (-10.0, 11.8), 3.9, ("gr_rose", "gr_kiss", "gr_rose", "gr_star", "gr_rose", "gr_kiss", "gr_rose")),), (((-10.4, 5.8), (-5.4, 11.8), 4.1, 10, "#7ae0ff"),)),
    "quick": ((), (((-4.6, 5.8), (4.6, 9.8), 4.1, 11, "#ffe05a"),)),
    "under": ((((5.6, 6.2), (16.8, 9.4), 3.9, ("gr_star", "gr_face:1", "gr_star", "gr_letter", "gr_star", "gr_face:1", "gr_star")),), ()),
    "paintshop": ((((-16.8, -5.8), (-8.0, -9.4), 3.9, ("splat:0", "gr_star", "splat:3", "gr_rose", "splat:0", "gr_cloud", "splat:3")),), ()),
    "star": ((((-17.0, 11.6), (-3.2, 8.4), 4.0, ("gr_star",) * 9),), (((-17.0, 5.8), (-10.0, 11.8), 4.1, 11, "#a88aff"),)),
    "traps": ((((-17.0, 11.6), (-8.0, 6.0), 3.8, ("g_hand", "skull", "boots", "g_hand", "boots", "skull")),), (((-7.0, 5.8), (-0.6, 11.4), 4.0, 9, "#5ad0ff"),)),
    "boiler": ((), (((0.8, 5.8), (9.0, 11.8), 4.1, 11, "#ffc84a"),)),
    "graves": ((((-16.8, -5.8), (-8.0, -9.4), 3.8, ("g_note", "skull", "g_note", "g_note", "gr_rose", "g_note")), ((-6.0, -9.4), (1.8, -5.8), 3.8, ("g_note", "g_note", "skull", "g_note", "g_note"))), ()),
    "prompt": ((((3.0, -5.8), (10.0, -9.4), 3.9, ("g_note", "g_mouth", "g_note", "g_mouth", "g_note", "gr_kiss")),), (((10.6, -9.4), (16.8, -5.8), 4.1, 9, "#ff7ac8"),)),
}


def hangings(k):
    for key, (lines, strings) in HANG.items():
        L = k.spaces[key].level; k.on(L)
        with k.here(0, 0):
            for q, (a, b, y, cells) in enumerate(lines):
                k.line((a[0], y + 0.35, a[1]), (b[0], y + 0.35, b[1]), cells, 0.22, 0.66, seed=len(key) * 7 + q)
            for a, b, y, n, c in strings:
                k.bulbs((a[0], y + 0.25, a[1]), (b[0], y + 0.25, b[1]), n, c, 0.35, 2.2, 5.5, 4)


def clear_of_doors(k, L, x, z, n, w, y, h):
    """Does this picture hang in front of an opening?"""
    for o in k.openings:
        if o["level"] != L:
            continue
        if abs(n[0]) > 0.5 and o["axis"] == "x" and abs(o["x"] - x) < 0.6 and abs(o["z"] - z) < (o["w"] + w) / 2 + 0.12 or abs(n[2]) > 0.5 and o["axis"] == "z" and abs(o["z"] - z) < 0.6 and abs(o["x"] - x) < (o["w"] + w) / 2 + 0.12:
            if y - h / 2 < o.get("sill", 0) + o["h"] + 0.15:
                return False
    return True


def bell(k, x, y, z, top, color, power, reach, r, half, shade, spill):
    """The kit's tin bell with fewer sides: there are about fifty of them here."""
    p = np.array([x, y, z], float); k.T("black", rod((x, top, z), p + [0, r * 0.8, 0], 0.018)); k.T(shade, mf.lathe([(r, 0.0), (r * 0.72, r * 0.40), (0.07, r * 0.90)], 8, cap_ends=False).move(*p)); k.glow(mf.disc(r * 0.88, 8).flip().move(x, y + 0.03, z), color, 1.2); k.halo(p - [0, 0.05, 0], r * 2.4, color, 0.26)
    k.lamp(p - [0, 0.14, 0], color, power, reach, p - [0, 3.0, 0], half); k.lamp(p - [0, 0.22, 0], color, power * spill, reach * 0.8)


def room(k, key):
    sp = k.spaces[key]; L = sp.level; k.on(L); mains, other, fills = LIGHT[key]; c = sp.light
    with k.here(0, 0):
        for i, (x, z, p) in enumerate(mains):
            bell(k, x, 3.45, z, 4.45, tuple(0.52 * np.asarray(rgb(c)) + 0.48 * np.array([1.0, 0.86, 0.66])), p * 0.70, 10.5, 0.36, 74.0, SHADES[(len(key) + i) % 6], spill=0.42)
        for x, z, y, p, r in fills:
            k.lamp((x, y, z), other, p * 1.15, r + 1.0)
        for cell, wall, u, y, w, h, *tint in PICTURES.get(key, ()):
            (x, z), n = wall_at(k, key, wall, u)
            if not clear_of_doors(k, L, x, z, n, w, y, h):
                print("  picture %s in %s at %.1f hangs in a doorway: left out" % (cell, key, u)); continue
            if cell == "grille":
                k.card(cell, (x, y, z), n, w, h, off=0.03)
            else:
                k.poster(cell, (x, y, z), n, w, h, 0.0, "mustard" if cell in ("gr_mirror", "gr_faces") else "black")
            if cell == "gr_mirror":
                s = np.array([n[2], 0, -n[0]]); q = np.array([x, y, z], float) + np.array(n) * 0.12
                for a in range(12):
                    t = a / 12 * 4; e = [(-1 + 2 * (t % 1), 1), (1, 1 - 2 * (t % 1)), (1 - 2 * (t % 1), -1), (-1, -1 + 2 * (t % 1))][int(t)]; k.glow(octa(tuple(q + s * e[0] * (w / 2 + 0.06) + [0, e[1] * (h / 2 + 0.06), 0]), 0.05, 0.05), "#ffe6b0", 1.3)


def theater_fronts(k):
    """Curtains and bulbs round every arch to the well, on the well's side."""
    done = 0
    for o in list(k.openings):
        if o["kind"] != "arch" or o["axis"] != "z" or o["w"] < 3:
            continue
        L = o["level"]; sg = 1 if o["z"] > 0 else -1; k.on(L); z = o["z"] - sg * 0.36; key = k.who(L, o["x"], o["z"] + sg * 1.0); c = np.asarray(rgb(k.spaces[key].light)); h = o["h"] + 0.35; top = min(h + 0.20, 4.42)
        with k.here(0, 0):
            for s in (-1, 1):
                x0 = o["x"] + s * (o["w"] / 2 + 0.04); x1 = x0 + s * 0.62; a, b = ((x0, 0.04, z), (x1, 0.04, z)); k.curtain(*((a, b) if s * sg > 0 else (b, a)), h, tuple(np.clip(0.22 + 0.72 * c, 0, 1)), folds=3.4, deep=0.07); k.inked(mf.box(0.66, 0.10, 0.16).move((x0 + x1) / 2, 1.25, z - sg * 0.02), rgb("#ffc83a"))
            k.inked(mf.box(o["w"] + 1.42, 0.22, 0.20).move(o["x"], h, z), rgb("#ffc83a")); n = int(o["w"] / 0.62)
            for i in range(n):
                x = o["x"] - o["w"] / 2 + o["w"] * (i + 0.5) / n; k.glow(octa((x, h + 0.10, z - sg * 0.15), 0.065, 0.065), tuple(0.45 + 0.55 * c), 1.35)
            k.lamp((o["x"], h - 0.2, z - sg * 0.9), k.spaces[key].light, 3.4, 7.0)
        done += 1
    print("  theater fronts: %d" % done)


def towers(k):
    """The two towers: a floor's color and its sign beside every door, so that nobody loses count."""
    hues = ("#ff5a3a", "#ffc23a", "#ff6ab0", "#6aa0ff", "#8af04a")
    for L in range(5):
        k.on(L)
        with k.here(0, 0):
            for sg in (-1, 1):
                x = sg * 12.5; n = (-sg, 0, 0); k.paint("gr_icon:%d" % L, (x - sg * W, 2.5, -sg * 2.6 if L != 1 else sg * 2.4), n, 1.3); k.paint("gr_icon:%d" % L, (x + sg * W, 2.4, -0.2 * sg), (sg, 0, 0), 1.2)
                k.paint("gr_icon:%d" % L, (sg * 15.6, 3.6, 5 - W), (0, 0, -1), 0.8); k.paint("gr_icon:%d" % L, (sg * 15.6 if sg > 0 else -14.6, 3.7, -5 + W), (0, 0, 1), 0.7)
            k.card("gr_bill:%d" % (L % 4), (17.5 - W, 2.35, -2.0), (-1, 0, 0), 1.15, 2.1, off=0.03); k.card(("gr_shark", "gr_faces", "gr_letters", "gr_backdrop", "gr_faces")[L], (17.5 - W, 2.6, 2.9), (-1, 0, 0), 2.2, 1.15, off=0.03); k.paint("gr_face:%d" % (L % 4), (12.5 + W, 1.6, 3.9 if L != 1 else -3.9), (1, 0, 0), 0.8, 8, off=0.04)
            k.card(("gr_ear", "gr_bill:2", "gr_mirror", "gr_bill:0", "gr_pigeon:1")[L], (-12.5 - W, 2.1, 3.9 if L != 1 else -3.9), (-1, 0, 0), 1.0, (1.0, 1.9, 1.3, 1.9, 1.0)[L], off=0.03); k.paint(("boots", "gr_kiss", "gr_star", "skull", "gr_face:1")[L], (-17.5 + W, 1.9, -0.6), (1, 0, 0), 0.62, -10, off=0.04)
            k.cage_lamp((-17.5 + W, 2.9, 2.0), (1, 0, 0), hues[L], 5.0, 8.0, 1.2); k.cage_lamp((-17.5 + W, 2.9, -3.0), (1, 0, 0), "#c78aff", 4.0, 8.0, 1.2); k.cage_lamp((17.5 - W, 2.9, 0.4), (-1, 0, 0), hues[L], 5.0, 8.0, 1.2); k.cage_lamp((17.5 - W, 2.9, -4.4 if L % 2 else 4.4), (-1, 0, 0), "#7cff9e", 4.0, 8.0, 1.2)


def well(k):
    """The well: a painted night over a stage, five floors of edges in five colors, stage lamps that look down."""
    k.on(None); hues = ("#ff5a3a", "#ffc23a", "#ff6ab0", "#6aa0ff", "#8af04a")
    with k.here(0, 0):
        for i, (x, z) in enumerate(((-9.6, -2.6), (-6.0, 1.9), (-2.4, -1.4), (2.6, 2.6), (6.2, -2.0), (9.8, 1.4), (-10.6, 3.4), (4.4, -3.8), (10.8, -3.6))):
            k.paint("gr_star", (x, 19.47, z), (0, -1, 0), 1.0 + 0.35 * (i % 3), 37 * i, up=(0, 0, 1)); k.glow(octa((x + 1.3, 19.36, z + 0.7), 0.07, 0.07), "#ffe6b0", 1.4)
        for s in (-1, 1):                                                    # the rail the moon's trolley runs on
            giants.truss(k, (-9.4, 19.05, s * 0.9), (9.4, 19.05, s * 0.9), 0.32)
        for x, z, tx, tz, ty, c, p in ((-11.4, 4.2, -4, 0, 0, "#ffc27a", 90), (11.4, -4.2, 4, 0, 0, "#ff5aa8", 80), (11.4, 4.2, 2, -1, 0, "#6a9aff", 85), (-11.4, -4.2, -2, 1, 0, "#8a6aff", 80)):
            k.flood((x, 18.6, z), (tx, ty, tz), c, p, 30.0, 34.0, 0.45, 0.30, 0.10)
        for L, y in enumerate((-5, 0, 5, 10, 15)):                           # each floor glows in its own color, so one sees at a glance how high one stands
            for x, z in ((-7.6, 4.0), (0.0, 4.0), (7.6, 4.0), (-7.6, -4.0), (0.0, -4.0), (7.6, -4.0)):
                k.lamp((x, y + 2.4, z * (0.9 if L else 0.6)), hues[L], 2.6 if L else 5.5, 7.5)
        for x, z, c in ((-9.8, 0.0, "#ff7a3a"), (0.0, 3.6, "#ff5a3c"), (9.8, 0.0, "#4a8aff"), (0.0, -3.6, "#ff5a3c")):
            k.lamp((x, -3.0, z), c, 7.0, 8.5)
        for lv, x, y in ((4, 0.0, 15.0), (2, 7.5, 5.0)):                     # where the moon stops: bulbs on the boards' edges, stripes on the boards
            for s in (-1, 1):
                k.paint("c_oil", (x + 1.0, y + 0.0, s * 4.2), (0, 1, 0), 0.6, 30, up=(0, 0, 1)); [k.inked(mf.box(0.34, 0.03, 0.42).rotate(y=30).move(x - 1.3 + 0.52 * i, y, s * 2.72), rgb(("#ff3d6a", "#fff6e2")[i % 2])) for i in range(6)]
                for q in (-1, 1):
                    k.inked(mf.box(0.12, 0.62, 0.12).move(x + q * 1.52, y, s * 2.50), rgb("#8a5a34")); k.glow(octa((x + q * 1.52, y + 0.74, s * 2.50), 0.13, 0.13), "#ffe08a", 1.4); k.halo((x + q * 1.52, y + 0.74, s * 2.50), 0.45, "#ffd05a", 0.30)
                k.lamp((x, y + 1.4, s * 3.2), "#ffe08a", 3.4, 6.0)
        a = (-11.5, -3.5)                                                    # the trapdoor's rim and the way up the moon takes from the stage
        for i in range(12):
            for s in (-1, 1):
                k.glow(octa((-11.2 + 0.67 * i, 0.06, s * 2.98), 0.06, 0.05), "#ffe08a", 1.3)
        for x, z, n, cell, w, h, y in ((-12.5 + W, 2.4, (1, 0, 0), "gr_backdrop", 3.8, 2.1, 12.4), (12.5 - W, 2.4, (-1, 0, 0), "gr_faces", 3.8, 1.9, 12.4), (-12.5 + W, 2.4, (1, 0, 0), "gr_backdrop", 3.8, 2.1, 17.4)):
            k.poster(cell, (x, y, z), n, w, h, 0.0, "mustard")


def legs_art(k, legs, thick):
    """Four giant plywood legs in striped stockings: monster feet in boots at the bottom, garters at the top."""
    k.on(None); pal = (("#ff4a6a", "#fff0d8", "#4a2f8a"), ("#3ac8b8", "#ffe08a", "#b8402a"), ("#ffb83a", "#5a3ab8", "#2f8a5a"), ("#a86aff", "#c8ff6a", "#d8482a"))
    for i, (x, sg) in enumerate(legs):
        a, b, boot = pal[i]; zin, zout = thick + 0.34, 5.20; mid = (zin + zout) / 2; half = (zout - zin) / 2; ys = np.linspace(4.9, 19.2, 14); wd = lambda y: half * np.interp(y, [4.9, 6.2, 8.6, 11.0, 12.2, 15.0, 19.2], [0.40, 0.52, 0.80, 0.62, 0.66, 0.90, 0.98])                  # noqa: E731
        with k.here(0, 0):
            for s in (-1, 1):
                X = x + s * 0.115
                for j, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
                    P = np.array([(X, y0, sg * (mid - wd(y0))), (X, y0, sg * (mid + wd(y0))), (X, y1, sg * (mid + wd(y1))), (X, y1, sg * (mid - wd(y1)))]); I = np.array([[0, 1, 2], [0, 2, 3]]); n = np.cross(P[1] - P[0], P[2] - P[0]); I = I if n[0] * s > 0 else I[:, ::-1]; k.inked(mf.Mesh(P, I, np.tile([float(s), 0, 0], (4, 1))), rgb((a, b)[j % 2]))
                # the boot: its toe points at the middle of the well, over the heads of whoever walks below
                o = np.array([(3.08, -0.96), (3.08, 0.80), (4.3, 0.72), (4.95, 0.62), (4.95, -0.46), (4.15, -0.56), (3.75, -0.96)]); P = np.array([(X + s * 0.01, y, sg * (mid + q * half)) for y, q in o]); c = P.mean(0); Q = np.concatenate([[c], P]); I = np.array([(0, 1 + q, 1 + (q + 1) % 7) for q in range(7)]); n = np.cross(Q[1] - Q[0], Q[2] - Q[0]); I = I if n[0] * s > 0 else I[:, ::-1]; k.inked(mf.Mesh(Q, I, np.tile([float(s), 0, 0], (8, 1))), rgb(boot))
                k.paint("gr_face:%d" % (i % 4), (X + s * 0.02, 3.86, sg * (mid - 0.10 * half)), (s, 0, 0), 0.62, off=0.03); [k.inked(mf.box(0.05, 0.07, half * 1.1).rotate(x=(12, -12)[q % 2]).move(X + s * 0.03, 4.40 + 0.22 * q, sg * (mid + 0.10 * half)), rgb("#fff0d8")) for q in range(2)]
            for q in range(5):                                               # claws that broke through the leather
                k.P(mf.cone(0.09, 0.34, 4).rotate(x=-90 * sg).move(x + (q % 2 - 0.5) * 0.10, 3.20 + 0.10 * (q % 3), sg * (mid - half * 0.94)), "#fff6e2")


def dress(k):
    """Everything above, in one call: returns the keys of the rooms that have their light."""
    for key in LIGHT:
        room(k, key)
    wainscots(k); posts(k); hangings(k); theater_fronts(k); towers(k); well(k)
    # the cloud that is made to cry, hanging in the double height of the rain machine
    k.on(None)
    with k.here(0, 0):
        for s in (-1, 1):
            k.paint("gr_cloud", (6.6, 6.7, -9.6 + s * 0.05), (0, 0, s), 3.0, off=0.02); k.P(rod((6.6 + s * 1.8, 7.7, -9.6), (6.6 + s * 1.8, 9.4, -9.6), 0.03), "#8a5a34")
        g = np.random.default_rng(4); [k.P(rod((x, y, z), (x - 0.03, y - 0.45, z), 0.012), "#8ad8ff") for x, y, z in zip(g.uniform(3.8, 9.4, 40), g.uniform(1.0, 5.4, 40), g.uniform(-10.6, -8.6, 40))]; k.lamp((6.6, 5.4, -7.6), "#8ac8ff", 12.0, 10.0); k.lamp((6.6, 7.4, -11.4), "#4a8aff", 9.0, 9.0)
    k.on(1)
    with k.here(0, 0):
        k.paint("c_puddle", (7.0, 0.012, -7.6), (0, 1, 0), 2.6, 30, (0.8, 1.0, 1.4), up=(0, 0, 1)); k.paint("c_puddle", (10.0, 0.012, -11.0), (0, 1, 0), 1.8, 200, (0.8, 1.0, 1.4), up=(0, 0, 1))
        for i, (x, z, c, h, q) in enumerate(((-2.4, 6.4, "gr_star", 0.9, 10), (2.6, 7.0, "boots", 0.9, 60), (-5.6, 11.8, "cards", 0.9, 0), (4.4, 3.9, "boots", 0.9, 200), (-3.4, -3.7, "gr_rose", 0.8, 70), (0.9, 3.9, "gr_rose", 0.7, 200), (1.8, -3.9, "gr_letter", 0.6, 20))):
            k.paint(c, (x, 0.012, z), (0, 1, 0), h, q, up=(0, 0, 1))
    return set(LIGHT) | {"rail", "shaft", "well", "stage", "orch"}
