"""What else is new in 0.4.0, for the 0.3.0 camera (FILM=Run render.sh <id>...): three races, each with new gliders, and the arena THE GREEN ROOM.
The words of a shot are explained in ../shots.py (this list does not touch it)."""

DEFAULT = dict(id="", place="home", preset="team_respawn", loud="", weapon="", style="", events="", hide="", glider=-1, seed=7, volume=1, sub=1, skip=1, who=-1, level=0,
               warm=2.0, seconds=3.0, fresh=False, hud=False, heal=True, s=-1.0, cruise=46.0, rivals=[], toys=True,
               body="stand", aim="way", path=[], speed=45.0, lead=.5, fire=False, glide=True, jet=False, burst=.5, rest=.4, stick=0.0, hands=[],
               cam="fp", space="world", track="", ease="smooth", fov=66.0, fovTo=0.0, roll=1.0, shake=0.0, follow=8.0, ahead=0.0, tilt=0.0, eye=[], to=[])
SHOTS = {}
PACK = [14, -4, 1, 24, 5, 2, 34, -2, -2, 8, 7, 0, 44, 0, 3]
CASE, SILVER, WEB, BROLLIES = 6, 7, 8, 9
ROADIE, SHARK, LOST, WIDOW = "roadie", "sous_shark", "lost_property", "encore_widow"


def shot(id, **k):
    bad = set(k) - set(DEFAULT)
    assert not bad, (id, bad)
    d = dict(DEFAULT, id=id)
    for key, v in k.items():
        d[key] = [float(x) for x in v] if isinstance(DEFAULT[key], list) else type(DEFAULT[key])(v)
    SHOTS[id] = d


def race(id, course, s, **k):
    warm = k.pop("warm", 1.2)
    cruise = k.get("cruise", 50)
    shot(id, **{**dict(place="race:" + course, s=max(1, s - warm * cruise), warm=warm, seconds=4, body="pilot", cruise=cruise, cam="chase", fov=62, eye=[1.2, 1.0, -4.6], rivals=PACK, hide="Pedal in your hand,Flight controls,R26 elbow flight trails"), **k})


# CEASEFIRE: pink sky, tanks on parade, a bomber with a dance floor, the can-can boots
race("w-tanks", "ceasefire", 90, style=ROADIE, glider=CASE, eye=[-1.6, 1.1, -5.6], fov=64)
race("w-tanks-front", "ceasefire", 150, style=ROADIE, glider=CASE, cam="path", space="line", track="player", eye=[262, 6, -5, 268, 5, 0], fov=58, fovTo=50)
race("w-bomber", "ceasefire", 1400, style=ROADIE, glider=CASE, eye=[1.4, .9, -5.4], fov=66)
race("w-boots", "ceasefire", 2310, style=WIDOW, glider=BROLLIES, eye=[1.4, .8, -5.6], fov=66)
# WINDFALL: green sky, red fields, the dam that sticks out its tongue, the twister
race("w-dam", "windfall", 770, style=SHARK, glider=SILVER, eye=[1.4, 1.0, -5.6], fov=62)
race("w-cows", "windfall", 1860, style=SHARK, glider=SILVER, eye=[-1.4, .8, -5.6], fov=64)
race("w-twister", "windfall", 3620, style=WIDOW, glider=BROLLIES, eye=[1.6, .6, -5.8], fov=70)
# STAR JAR: yellow sky, the star in its cage, the flowers
race("w-jar", "star-jar", 60, style=LOST, glider=WEB, eye=[1.4, 1.0, -5.4], fov=66)
race("w-star", "star-jar", 640, style=LOST, glider=WEB, eye=[-1.4, .8, -5.4], fov=68)
race("w-flowers", "star-jar", 3300, style=LOST, glider=WEB, eye=[1.2, .8, -5.2], fov=64)
# the wings from the front, one each, in the race whose sky suits them
race("g-case", "ceasefire", 2900, style=ROADIE, glider=CASE, eye=[1.9, .6, 5.2, 1.3, .3, 4.4], ahead=-.4, tilt=.2, fov=46, follow=14, rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
race("g-silver", "windfall", 1200, style=SHARK, glider=SILVER, eye=[-1.9, .6, 5.2, -1.3, .3, 4.4], ahead=-.4, tilt=.2, fov=46, follow=14, rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
race("g-web", "star-jar", 3350, style=LOST, glider=WEB, eye=[1.9, .6, 5.2, 1.3, .3, 4.4], ahead=-.4, tilt=.2, fov=46, follow=14, rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
race("g-brollies", "windfall", 2500, style=WIDOW, glider=BROLLIES, eye=[1.9, .6, 5.2, 1.3, .3, 4.4], ahead=-.4, tilt=.2, fov=46, follow=14, rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
# THE GREEN ROOM: a theater turned inside out. The crocodile, the moon that rides the well, and somebody in the thick of it
GREEN = dict(place="match:green-room", warm=5, seconds=6)
shot("m-croc", **GREEN, body="stand", cam="path", ease="linear", eye=[7.2, 1.9, 5.4, 4.2, 1.7, 8.0], to=[-2.2, 1.2, 13.0], fov=74)
shot("m-moon", **GREEN, body="stand", cam="path", ease="linear", eye=[0, 9.6, 7.8, 0, 12.4, 7.2], to=[0, 13.6, 0], fov=80)
shot("m-fly", **GREEN, body="path", path=[9.5, 2.6, -2.5, 4.5, 3.4, -1.5, -1, 5.2, 1.5, -4.5, 8.5, 0, -1, 12, -2.5, 4, 15, 0], speed=10, cam="chase", fov=70, eye=[.8, .7, -3.2], fire=True, aim="enemy", weapon="shirtgun", style=SHARK, glider=SILVER)
shot("m-fly-fp", **GREEN, body="path", path=[9.5, 2.6, -2.5, 4.5, 3.4, -1.5, -1, 5.2, 1.5, -4.5, 8.5, 0, -1, 12, -2.5, 4, 15, 0], speed=10, cam="fp", fov=84, fire=True, aim="enemy", weapon="records", style=SHARK, glider=SILVER)
shot("m-bot", **GREEN, body="stand", cam="bot", fov=62, eye=[1.1, .7, -3.4])
# one lap a second per picture, to find places: scout
for c in ("windfall", "star-jar", "ceasefire"):
    shot("scout-" + c, place="race:" + c, s=30, seconds=78, warm=1, skip=60, body="pilot", cruise=50, cam="chase", fov=62, eye=[1.4, 1.1, -5.5], rivals=PACK, style=LOST, glider=WEB)

# ================================================================== 0.5.5, the store film. Races: nobody shows a gun; you are faster than the pack (it falls to its own speed) and pass it
AHEAD = [10, -2.6, .4, 17, 2.7, 1.0, 26, -1.0, 1.9, 36, 3.2, -.2, 47, .2, 1.6]
def fast(id, course, s, **k):
    race(id, course, s, **{**dict(cruise=62, rivals=AHEAD, seconds=5, style=LOST, glider=WEB, fov=68), **k})
fast("o-boots", "ceasefire", 2310, eye=[-1.5, .9, -5.0])
fast("o-boots-fp", "ceasefire", 2310, cam="fp", fov=88)
fast("o-bomber", "ceasefire", 1400, eye=[1.5, .9, -5.0], glider=CASE)
fast("o-dam", "windfall", 770, eye=[1.5, 1.0, -5.0], glider=SILVER)
fast("o-dam-fp", "windfall", 770, cam="fp", fov=88)
fast("o-cows", "windfall", 1860, eye=[-1.5, .8, -5.0], glider=SILVER)
fast("o-cows-fp", "windfall", 1860, cam="fp", fov=88)
fast("o-cage", "star-jar", 640, eye=[-1.5, .8, -5.0])
fast("o-cage-fp", "star-jar", 640, cam="fp", fov=88)
fast("o-flowers", "star-jar", 3300, eye=[1.4, .8, -5.0], glider=BROLLIES)
# neck and neck, from the front: the one you pass looks back
SIDE = [2.0, 2.2, .1, 7, -3.4, .8, -9, 1.0, 1.4, -16, -2.0, .4, -24, 2.4, 1.2]
fast("o-side", "windfall", 1200, cruise=50, eye=[-2.4, .7, 4.6, -1.7, .5, 4.0], ahead=-.4, tilt=.25, fov=52, follow=14, rivals=SIDE, glider=SILVER)
fast("o-side-2", "star-jar", 3350, cruise=50, eye=[-2.4, .7, 4.6, -1.7, .5, 4.0], ahead=-.4, tilt=.25, fov=52, follow=14, rivals=SIDE)
# 0.5.5: no guns in a race; the blade cuts whoever flies beside you
CLOSE = [5, 2.6, .1, 11, -2.6, .3, 18, 2.4, .4, 27, -2.4, .2, 36, 2.2, .6]
fast("o-cut-fp", "ceasefire", 2310, cam="fp", fov=88, weapon="blade", rivals=CLOSE, seconds=6, events="0.3 slash side near; 2.2 slash back near; 4 slash side near")
fast("o-cut", "ceasefire", 2310, weapon="blade", eye=[-1.5, .9, -4.4], rivals=CLOSE, seconds=6, events="0.3 slash side near; 2.2 slash back near; 4 slash side near")
# Arenas: your eyes, both hands on a colorful gun, somebody in front of you; and the worlds from the air
import importlib.util as _u, os as _o
_s = _u.spec_from_file_location("old_shots", _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "shots.py")); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m)
for m, gun, side in (("amp-sky", "vec", 1), ("hull", "tec9", 1), ("screamline", "p90", -1), ("last-berth", "mp5", 1), ("quarry", "m1014", -1), ("relay", "mk18", 1), ("spillway", "uzis", -1)):
    path, speed = _m.FLIGHTS[{"quarry": "demo-arena"}.get(m, m)]
    old = "match:" + {"quarry": "demo-arena"}.get(m, m)
    shot("k-meet-" + m, place=old, warm=4, seconds=6, body="stand", events="-0.5 meet 12; 2.6 meet 12", cam="fp", fov=80, fire=True, aim="enemy", weapon=gun, burst=.5, rest=.35, style=LOST, glider=WEB)
    shot("k-fly-" + m, place=old, warm=5, seconds=6, body="path", path=path, speed=speed, cam="fp", fov=84, fire=True, aim="enemy", weapon=gun, burst=.6, rest=.3, style=LOST, glider=WEB)
    shot("k-chase-" + m, place=old, warm=2, seconds=6, body="path", path=path, speed=speed, cam="chase", fov=62, eye=[1.0 * side, .8, -3.3, -.8 * side, .65, -3.1], fire=True, aim="enemy", weapon=gun, style=LOST, glider=WEB, hide="R26 elbow flight trails")
# Fights: the crowd runs at you with blades, you wait, then you fire. Who comes is decided by the seed.
SWEEP = ";".join(f"{-14 + i} slay" for i in range(8))
for m, seed, gun, far, go in (("quarry", 4, "m1014", 13, 1.5), ("amp-sky", 10, "vec", 13, 1.5), ("no-vacancy", 18, "tec9", 9, 1.2), ("grave-shift", 21, "mp5", 9, 1.2), ("hot-wax", 17, "p90", 9, 1.2)):
    n = dict(place="night:" + m.replace("quarry", "demo-arena"), seed=seed, volume=6, body="stand", glide=False, weapon=gun, aim="enemy", style=LOST, seconds=7, fresh=False, hide="Pedal in your hand,R26 elbow flight trails")
    shot("k-night-" + m, **n, warm=17, events=SWEEP + f";-1 meet {far};{go} fire 1", cam="fp", fov=78, burst=.35, rest=.3)
    shot("k-face-" + m, **n, warm=17, events=SWEEP + f";-1 meet {far}", cam="bot", fov=50, eye=[.7, .1, 3.4], ahead=-4, space="level")

# ================================================================== v2. The new tracks, one rival you follow, cut and pass; an opponent in the arena who flies, shoots back and falls
NEW = dict(liner=("sunken-cost", 700), stairs=("sunken-cost", 930), waltz=("sunken-cost", 1150), carpet=("sunken-cost", 1790), throat=("sunken-cost", 2020), jelly=("sunken-cost", 2690), fork=("sunken-cost", 2850),
           street=("conga-line", 20), car=("conga-line", 90), wash=("conga-line", 700), square=("conga-line", 2080), king=("conga-line", 2190), rope=("conga-line", 3000),
           troll=("knight-shift", 190), helmet=("knight-shift", 260), hall=("knight-shift", 420), dragon=("knight-shift", 1500), snore=("knight-shift", 2420), battle=("knight-shift", 3280), stone=("knight-shift", 3450))
ONE = [9, 1.6, .3, 24, -2.6, 1.0, 40, 2.4, .8, 60, -1.4, .4, -30, 2.0, .5]
for n, (course, s) in NEW.items():
    race("s-" + n, course, s, cruise=52, rivals=ONE, seconds=5, cam="fp", fov=88, style=LOST, glider=WEB, skip=12, events="-1 by 0 9 1.6 .4 .1")
for m, gun, foe_gun in (("amp-sky", "vec", "mp5"), ("spillway", "uzis", "vec"), ("screamline", "p90", "mp5"), ("hull", "tec9", "mp5"), ("quarry", "vec", "mp5"), ("last-berth", "mp5", "vec"), ("cloudweir", "p90", "vec"), ("lullaby", "vec", "mp5")):
    key = {"quarry": "demo-arena"}.get(m, m); path, speed = _m.FLIGHTS[key]
    d = dict(place="match:" + key, warm=5, seconds=6, body="path", path=path, speed=min(speed, 30), cam="fp", fov=84, fire=False, aim="bot0", weapon=gun, burst=.5, rest=.3, style=LOST, glider=WEB, hide="Pedal in your hand,R26 elbow flight trails",
             events=f"-4 foe 25 {foe_gun} 13 -5 2; .1 foego 11 3 .5 1.3; .2 foefire 1 2.5; 1.0 fire 1; 1.7 foego 10 -3.5 1.8 1.2; 3.2 foego 8 .6 .3 .9; 4.4 foedown")
    shot("a-duel-" + m, **d)
    shot("s-duel-" + m, **d, skip=12)

# ---- the races of version 2: one rival, TREBLE in pink. He passes you, you cut him, an item hits him, you pass him.
ALONE = [70, 2.0, .4, 24, -3.2, 1.6, 34, 3.0, 1.2, -46, -2.4, .6, -40, 2.0, .5]  # two others stay ahead: with TREBLE in front you are fourth, past him you are third
def duel(id, course, s, ev, **k):
    race(id, course, s, **{**dict(cruise=52, rivals=ALONE, seconds=4, cam="fp", fov=86, style=LOST, glider=WEB, events=ev), **k})
CHASE = dict(cam="chase", eye=[-1.7, 1.0, -5.2], fov=68)
MOUTH = "-1 by 0 2.6 2.5 .3 .1; .6 by 0 3.4 1.9 .5 1.0"
duel("r-mouth", "sunken-cost", 1865, MOUTH, **CHASE)
duel("r-mouth-fp", "sunken-cost", 1865, "-1 by 0 4.4 2.3 .3 .1; .8 by 0 4.0 1.7 .7 1.2")
PASS = "-1 by 0 -5 -2.1 .3 .1; .15 by 0 4.2 -1.7 .45 1.0"
duel("r-car", "conga-line", 130, PASS)
duel("r-car-chase", "conga-line", 130, "-1 by 0 -3 2.2 .3 .1; .15 by 0 5 1.8 .45 1.1", **CHASE)
CUT = "-1 by 0 3.2 1.5 .15 .1; .5 by 0 2.2 1.25 .1 .4; 1.0 slash side near; 1.05 let 0"
duel("r-cut", "sunken-cost", 1010, CUT, weapon="blade")
duel("r-cut-chase", "sunken-cost", 1010, CUT, weapon="blade", **{**CHASE, "eye": [-1.6, 1.0, -4.4]})
ITEM = "-1 by 0 11 1.6 .4 .1; -.6 pedal 1; .7 usepedal; 1.3 let 0"
duel("r-item", "conga-line", 705, ITEM, hide="Flight controls,R26 elbow flight trails")
duel("r-item6", "conga-line", 705, ITEM.replace("pedal 1", "pedal 6").replace(" 11 ", " 6 "), hide="Flight controls,R26 elbow flight trails")
BACK = "-1 by 0 6 1.7 .2 .1; .5 by 0 -4 1.9 .2 1.3"
duel("r-king", "conga-line", 2242, BACK)
duel("r-king-chase", "conga-line", 2242, "-1 by 0 5 2.3 .2 .1; .4 by 0 -2.5 2.3 .2 1.4", **CHASE)
duel("r-dragon", "knight-shift", 2430, "-1 by 0 7 -1.9 .5 .1; .6 by 0 -4 -2.2 .5 1.2")
duel("r-dragon-chase", "knight-shift", 2430, "-1 by 0 4 2.3 .3 .1; .6 by 0 -2.5 2.3 .3 1.2", **CHASE)
duel("r-troll", "knight-shift", 230, "-1 by 0 5 -1.8 .4 .1")
# ---- the arena of version 2: one opponent, near, who shoots back and falls
NOROAD = "Pedal in your hand,R26 elbow flight trails,sky road,SPEED sky roads"
AIR = "-4 foe 25 mp5 9 -4.5 2.6; -.3 foego 5.6 -2.3 .7 .9; .3 foefire 1 3; 1.0 foego 5.0 2.3 .3 .8; 1.5 fire 1; 2.1 foego 4.4 .5 .8 .6; 3.0 foedown; 3.15 fire 0"
for m, gun in (("amp-sky", "vec"), ("cloudweir", "uzis"), ("quarry", "p90"), ("lullaby", "vec")):
    key = {"quarry": "demo-arena"}.get(m, m); path, speed = _m.FLIGHTS[key]
    d = dict(place="match:" + key, warm=5, seconds=4.5, body="path", path=path, speed=min(speed, 26), fire=False, aim="bot0", weapon=gun, burst=.5, rest=.25, style=LOST, glider=WEB, hide=NOROAD)
    shot("a2-air-" + m, **d, events=AIR, cam="fp", fov=80)
    if m in ("amp-sky", "cloudweir"):
        shot("a2-bot-" + m, **{**d, "seconds": 3.5}, events=AIR.replace("5.6 -2.3 .7", "6.5 -2.3 .9"), cam="bot", fov=58, eye=[1.0, .55, -2.7])
        shot("a2-ground-" + m, **{**d, "body": "stand", "path": [], "glide": False}, events="-4 foe 25 mp5 11 -5 0; -3.9 foeland 1; -.3 foego 7 2.6 0 1.2; .2 foefire 1 3; 1.0 fire 1; 1.1 foego 5.4 -2.4 0 1.1; 2.3 foego 4.6 .5 0 .7; 3.1 foedown; 3.25 fire 0", cam="fp", fov=80)
# ---- nearer, faster, one place: CLOUDWEIR, whose sky is empty enough to read a fight
_p, _v = _m.FLIGHTS["cloudweir"]
A3 = dict(place="match:cloudweir", warm=5, body="path", path=_p, speed=min(_v, 26), fire=False, aim="bot0", burst=.5, rest=.2, style=LOST, glider=WEB, hide=NOROAD, weapon="uzis", cam="fp", fov=72)
shot("a3-in", **A3, seconds=3, events="-4 foe 25 mp5 15 7 4.5; -.15 foego 4.0 -1.5 .5 .75; .2 foefire 1 2; .95 foego 3.6 1.7 -.1 .55; 1.1 fire 1; 1.7 foego 4.0 -1.2 1.0 .55; 2.4 foego 3.4 1.0 .2 .5")
shot("a3-win", **{**A3, "path": _p[3:]}, seconds=3.4, events="-4 foe 25 mp5 5 2.4 1.4; -.6 foefire 1 2; 0 fire 1; .05 foego 3.6 -1.3 .5 .55; .7 foego 3.1 .8 .5 .5; 1.45 foedown; 1.6 fire 0")
shot("a3-win-vec", **{**A3, "path": _p[3:], "weapon": "vec"}, seconds=3.4, events="-4 foe 25 mp5 5 2.4 1.4; -.6 foefire 1 2; 0 fire 1; .05 foego 3.6 -1.3 .5 .55; .7 foego 3.1 .8 .5 .5; 1.45 foedown; 1.6 fire 0")
shot("a3-bot", **{**A3, "cam": "bot", "fov": 54, "eye": [.9, .25, -2.2]}, seconds=3, events="-4 foe 25 mp5 7 -4 1.6; -.6 foefire 1 2; 0 foego 5.5 3 .2 .9; .5 fire 1; .9 foego 4.6 -2.6 1.0 .8; 1.8 foego 4 1.5 .2 .7")
W4 = "-4 foe 25 mp5 5 2.4 1.4; -.6 foefire 1 2; 0 fire 1; .05 foego 3.6 -1.3 .5 .55; .6 foego 3.3 .7 .7 .45; 1.05 foedown; 1.2 fire 0"
shot("a4-win", **{**A3, "path": _p[3:], "warm": 4.3}, seconds=3, events=W4)
shot("a4-fall", **{**A3, "path": _p[3:], "warm": 4.3, "cam": "bot", "fov": 62, "eye": [.8, .9, -3.0]}, seconds=3, events=W4)
W5 = "-4 foe 25 mp5 5 2.4 1.4; -.6 foefire 1 2; 0 fire 1; .05 foego 3.6 -1.3 .5 .55; .62 foego 3.3 .7 .7 .45; 1.10 foedown; 1.25 fire 0"
shot("a5-win", **{**A3, "path": _p[3:], "speed": 19}, seconds=3, events=W5)
# neck and neck in the dragon's hall: he draws level, looks at you, and draws ahead
duel("r-dragon2", "knight-shift", 2470, "-1 by 0 -1.8 2.4 .3 .1; .5 by 0 1.6 1.9 .35 1.5", **CHASE)
duel("r-king2", "conga-line", 2290, "-1 by 0 -30 1.9 .2 .1", fov=84)

# ================================================================== v3
DELTA = 0  # the wings with the pink and lime stripes: big, and seen from behind
# the dragon from behind and above: your own wings, the rival beside you, the jaws ahead
DRAG = "-1 by 0 -2.6 3.4 .1 .1; .4 by 0 1.4 2.9 .2 1.6"
for i, g, eye, s0 in (("a", DELTA, [-.5, 2.3, -4.7], 2440), ("b", BROLLIES, [-.5, 2.3, -4.7], 2440), ("c", DELTA, [-1.3, 2.9, -5.6], 2432)):
    duel("r-dragon3" + i, "knight-shift", s0, DRAG, **dict(cam="chase", eye=eye, fov=70, tilt=-.35, glider=g))
# the cut: he keeps two meters away, the blade leans out of the way, and hangs low afterwards
CUT3 = "-1 by 0 5.2 3.0 -.1 .1; .45 by 0 3.4 2.35 -.1 .5; .95 slash side near; 1.0 let 0; 1.55 blade 1"
duel("r-cut2", "sunken-cost", 1010, CUT3, weapon="blade")
duel("r-cut2b", "sunken-cost", 1010, CUT3.replace("5.2 3.0 -.1", "6.0 -2.9 .1").replace("3.4 2.35 -.1", "3.6 -2.3 .1").replace("slash side", "slash back"), weapon="blade")
duel("r-cut2w", "sunken-cost", 1022, CUT3, weapon="blade", glider=DELTA)
# the arena on the ground: THE QUARRY. Two of them run at you, jump and shoot; one is hit and thrown, the bat takes off
QUARRY = dict(place="match:demo-arena", warm=5, seconds=4, body="stand", glide=False, path=[74.5, 1.2, 33.1, 60, 1.2, 36.4], cam="fp", fov=78, weapon="vec", aim="bot0", burst=.42, rest=9, style=LOST, glider=WEB, hide=NOROAD + ",HEAT cuff")
GROUND = ("-4.5 foe 9 mp5 12 -4.5 0; -4.4 foeland 1; -4.5 foe2 25 mp5 16 6 0; -4.4 foeland2 1; -.5 foego 5.6 -1.5 0 1.55; -.4 foego2 7.5 2.6 0 1.7; .1 foefire 1 3; .2 foefire2 1 3; .3 foejump2 1.5 .62; .55 foejump 1.0 .5; 1.0 fire 1; 1.42 fire 0; 1.42 foedown -4 7 13; "
          "1.55 aim bot1; 1.6 foego2 5.6 -.8 0 .8; 1.95 fire 1; 2.35 fire 0; 2.40 foejump2 9 2.2; 2.45 foeglide2 1; 2.40 foego2 9 2.4 0 .9")
shot("a6-ground", **QUARRY, events=GROUND)
shot("a6-ground-b", **{**QUARRY, "path": [40, 1.2, 20, 26, 1.2, 14]}, events=GROUND)
shot("a6-ground-c", **{**QUARRY, "path": [74.5, 1.2, 33.1, 74.5, 1.2, 18]}, events=GROUND)
shot("a6-ground-d", **{**QUARRY, "weapon": "p90", "stick": .35}, events=GROUND.replace("foe 9 ", "foe 13 "))
# the duel in the air: one gun in two hands, always on him; three short bursts; the last one sends him into the jaws
D6 = {**A3, "hide": NOROAD + ",HEAT cuff", "path": _p[3:], "speed": 19, "weapon": "vec", "burst": .3, "rest": 9}
W6 = "-4 foe 25 mp5 8 4.2 1.8; -1.2 foefire 1 3; -.5 foego 5.0 -1.6 .9 .9; .25 fire 1; .55 fire 0; .5 foego 4.4 1.7 .5 .7; 1.30 foego 4.0 -.2 .8 .6; 1.80 fire 1; 1.98 foedown -1 6 24; 2.1 fire 0"
shot("a6-win", **D6, seconds=4, events=W6)
shot("a6-win-b", **{**D6, "weapon": "uzis"}, seconds=4, events=W6)
shot("a6-win-c", **{**D6, "warm": 4.2}, seconds=4, events=W6)
# ------ second takes of round 3: he waits for the blade (it meets him .38 s after "slash"), and the two on the ground come near
for i, by in (("r-cut3", "5.2 2.7 0 .1; .45 by 0 3.0 2.0 -.05 .5"), ("r-cut3b", "4.6 2.8 .2 .1; .45 by 0 2.5 2.2 .05 .5")):
    duel(i, "sunken-cost", 1010, f"-1 by 0 {by}; .95 slash side near; 1.36 let 0; 1.62 blade 1", weapon="blade")
def ground(a, b, c, d, e): return (f"-4.5 foe 13 mp5 {a} -3.6 0; -4.4 foeland 1; -4.5 foe2 25 mp5 {b} 5 0; -4.4 foeland2 1; -.5 foego {c} -1.0 0 1.6; -.4 foego2 {d} 2.2 0 1.7; .1 foefire 1 3; .2 foefire2 1 3; .3 foejump2 1.5 .62; .55 foejump 1.1 .5; .95 fire 1; "
    f"1.42 fire 0; 1.42 foedown -4 7 13; 1.55 aim bot1; 1.55 foego2 {e} -.5 0 .8; 1.95 fire 1; 2.35 fire 0; 2.40 foejump2 9 2.2; 2.45 foeglide2 1; 2.40 foego2 {e + 4} 2.4 0 .9")
shot("a7-ground", **QUARRY, events=ground(9, 12, 3.3, 5.5, 3.6))
shot("a7-ground-c", **{**QUARRY, "path": [74.5, 1.2, 33.1, 74.5, 1.2, 18]}, events=ground(9, 12, 3.3, 5.5, 3.6))
shot("a7-ground-w", **{**QUARRY, "stick": .35}, events=ground(15, 18, 10.8, 13, 12.4))
for i, by in (("r-cut4", "6.0 2.8 0 .1; .45 by 0 4.2 1.9 -.05 .5"), ("r-cut4b", "6.4 2.9 .2 .1; .45 by 0 5.0 2.1 .1 .5"), ("r-cut4c", "5.4 2.8 .2 .1; .45 by 0 3.5 1.8 .15 .5")):
    duel(i, "sunken-cost", 1010, f"-1 by 0 {by}; .53 slash side slow; 1.75 blade 1", weapon="blade")
# the duel once more: the way leads through the middle of the jaws, and he is thrown up into them
def higher(p, m): return [v + (m if k % 3 == 1 else 0) for k, v in enumerate(p)]
W8 = W6.replace("foedown -1 6 24", "foedown 0 15 42")
for i, m in (("a8-win", 5), ("a8-win-b", 8), ("a8-win-c", 11)):
    shot(i, **{**D6, "path": higher(_p[3:], m)}, seconds=4, events=W8)
# and the whole duel, eight beats before the kill and four after it
W9 = ("-4 foe 25 mp5 8 4.2 1.8; -1.2 foefire 1 3; -.5 foego 5.2 -1.7 .9 .9; .25 fire 1; .55 fire 0; .5 foego 4.4 1.8 .4 .8; 1.35 foego 5.0 -1.4 1.0 .8; 1.55 fire 1; 1.85 fire 0; 2.2 foego 4.0 .9 .5 .5; 2.65 foego 4.0 -.2 .8 .45; 2.92 fire 1; 3.10 foedown 0 15 42; 3.22 fire 0")
def duel9(m): return [-83.7, 59.3 + m, -101.8] + higher(_p[3:], m)
for i, m in (("a9-win", 5), ("a9-win-b", 8), ("a9-win-c", 11)):
    shot(i, **{**D6, "path": duel9(m)}, seconds=4.8, events=W9)
# the same with a way that leads on down the throat, so that the eye stays straight after the kill
def on_down(p): return p + [p[-3] + 41, p[-2] + 9, p[-1] + 47]
for i, m in (("a10-win", 8), ("a10-win-b", 7), ("a10-win-c", 9)):
    shot(i, **{**D6, "path": on_down(duel9(m))}, seconds=4.8, events=W9)
# and nearer to the jaws: the start lies further along the way
def start_on(p, d):
    n = sum((p[3 + k] - p[k]) ** 2 for k in range(3)) ** .5
    return [p[k] + (p[3 + k] - p[k]) * d / n for k in range(3)] + p[3:]
for i, m, d in (("a11-win", 5, 0), ("a11-win-b", 8, 0), ("a11-win-c", 8, 6), ("a11-win-d", 8, 9), ("a11-win-e", 8, 12), ("a11-win-f", 7, 10)):
    shot(i, **{**D6, "path": on_down(start_on(duel9(m), d))}, seconds=4.8, events=W9)
# the point he looks at lies far ahead (lead 3), or he overtakes it in the wind of the throat and turns round
for i, m, d in (("a12-win", 8, 0), ("a12-win-b", 8, 2), ("a12-win-c", 7, 0)):
    shot(i, **{**D6, "lead": 3, "path": on_down(start_on(duel9(m), d))}, seconds=4.8, events=W9)

# ================================================================== v4 (0.5.6): the blade in every race, no gun; the arena on foot, in two places
# ---- the races of v3 again, same places and rival, with the blade low at your side. Hidden: the lights on the wrist and the ring that shows where the second hand goes
LOW = "-1.1 blade 1; "; BARE = "Pedal in your hand,Flight controls,R26 elbow flight trails,HEAT cuff,Source hilt support cue"
def sword(id, course, s, ev, **k): duel(id, course, s, LOW + ev, weapon="blade", hide=BARE, **k)
sword("q-mouth", "sunken-cost", 1865, "-1 by 0 4.4 2.3 .3 .1; .8 by 0 4.0 1.7 .7 1.2")
sword("q-car", "conga-line", 130, PASS)
sword("q-dragon", "knight-shift", 2440, DRAG, cam="chase", eye=[-.5, 2.3, -4.7], fov=70, tilt=-.35, glider=DELTA)
sword("q-dragon2", "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=[-.5, 2.2, -4.3], fov=70, tilt=-.35, glider=DELTA)
sword("q-king", "conga-line", 2290, "-1 by 0 -30 1.9 .2 .1", fov=84)
# the cut of 0.5.6: two rolls in a second and a half. The blow takes some of your own speed too, so that he stays in the picture
HEW = "-1.05 blade 0; -1 by 0 6.4 2.8 0 .1; .45 by 0 {z} 1.9 -.05 .5; .53 slash side slow; 1.9 blade 1"
duel("q-cut", "sunken-cost", 1010, HEW.format(z=4.2), weapon="blade", hide=BARE)
duel("q-cut-b", "sunken-cost", 1010, HEW.format(z=4.8) + "; 1.24 forward -14; 1.24 cruise 40", weapon="blade", hide=BARE)
duel("q-cut-c", "sunken-cost", 1010, HEW.format(z=4.8) + "; 1.24 forward -9; 1.24 cruise 45", weapon="blade", hide=BARE)
AFTER = "; 1.24 forward -21; 1.24 cruise 31; 1.26 glance .75; 2.75 glance 0; 2.75 let 0; 2.85 cruise 52; 2.85 forward 12"
duel("q-cut-d", "sunken-cost", 1010, HEW.format(z=4.8) + AFTER, weapon="blade", hide=BARE)
duel("q-cut-e", "sunken-cost", 1010, HEW.format(z=4.6) + "; 1.2 hold 1; 1.24 by 0 5.6 2.5 .1 .5; 1.26 glance .5; 2.0 by 0 -2 3.4 -.3 1.1; 2.6 glance 0; 2.75 let 0", weapon="blade", hide=BARE)
HELD = "-1.05 blade 0; -1 by 0 6.4 2.8 0 .1; .45 by 0 4.6 1.9 -.05 .5; .53 slash side slow; 1.25 blade 1; 1.2 hold 1; 1.24 by 0 4.9 {x} .25 .45; 1.28 glance .45; {t} by 0 -3 3.6 -.2 1.2; 2.65 glance 0; 2.75 let 0"
duel("q-cut-f", "sunken-cost", 990, HELD.format(x=2.5, t=1.85), weapon="blade", hide=BARE)
duel("q-cut-g", "sunken-cost", 975, HELD.format(x=2.2, t=2.05).replace("4.9", "4.3"), weapon="blade", hide=BARE)
# ---- HOT WAX: the hall of the record presses, on foot. Three run at you between the presses; the SHIRT CANNON pulls a shirt over their heads and throws two of them.
# Hidden: the wings that open for a moment in every jump, and the hoops in the sky: this part must not look like a race
NOWING = ",HEAT cuff,SPEED gliders,SPEED boost pads"
WAX = dict(place="match:hot-wax", warm=5, seconds=5, body="stand", glide=False, path=[0, 1.2, -5.8, 0, 1.2, 6], cam="fp", fov=74, roll=.3, weapon="shirtgun", aim="bot1", burst=.12, rest=9, style=LOST, glider=WEB, hide=NOROAD + NOWING,
           hands=[-.24, -.28, .42, .27, -.27, .47])
def wax(a, b, c): return (f"-4.5 foe {a} mp5 7.6 .9 0; -4.4 foeland 1; -4.5 foe2 {b} mp5 4.8 -3.5 0; -4.4 foeland2 1; -4.5 foe3 {c} mp5 5.7 4.4 0; -4.4 foeland3 1; "
    "-.1 foego 4.4 .35 0 1.7; -.1 foego2 2.5 -.65 0 1.55; .4 foejump2 1.1 .6; .2 foego3 5.6 1.9 0 1.4; .9 foejump3 1.0 .55; 1.65 foego 2.2 -.15 0 1.25; 2.1 foejump 1.0 .55; 1.8 foego3 3.7 1.1 0 1.3; "
    ".1 foefire 1 5; .1 foefire2 1 5; .3 foefire3 1 5; .72 fire 1; .85 fire 0; 1.47 fire 1; 1.6 fire 0; 1.6 foedown2 -7 7 9; 1.72 aim bot0; 2.24 fire 1; 2.37 fire 0; 2.97 fire 1; 3.1 fire 0; 3.1 foedown 1 9 13; 3.3 aim bot2; 3.2 foego3 11 1.0 0 1.8; 3.5 foejump3 1.2 .6; 4.15 foejump3 1.0 .5; 3.75 fire 1; 3.9 fire 0")
shot("b-shirt4", **WAX, events=wax(12, 5, 9))
shot("b-shirt5", **WAX, fresh=True, events=wax(23, 12, 5))
# ---- THE QUARRY once more: nearer, three of them, and nobody takes off
HERE = ("-4.5 foe 13 mp5 6.6 -2.6 0; -4.4 foeland 1; -4.5 foe2 25 mp5 9 4.4 0; -4.4 foeland2 1; -4.5 foe3 9 mp5 11 1.2 0; -4.4 foeland3 1; -.2 foego 2.7 -.8 0 1.5; -.2 foego2 4.6 1.5 0 1.6; -.2 foego3 6.5 .5 0 2.6; "
     ".05 foefire 1 3; .15 foefire2 1 3; .3 foejump2 1.5 .62; .6 foejump 1.1 .5; 1.05 fire 1; 1.5 fire 0; 1.5 foedown -4 7 13; 1.62 aim bot1; 1.5 foego2 2.7 -.2 0 1.05; 1.95 foejump2 .9 .45; 2.15 fire 1; 2.63 fire 0; 2.63 foedown2 4 7 12; 2.75 aim bot2; 2.8 foego3 11 1.5 0 1.4; 3.0 foejump3 1.2 .6")
shot("b-quarry2", **{**QUARRY, "roll": .4, "hide": NOROAD + NOWING}, events=HERE)
shot("b-quarry3", **{**QUARRY, "roll": .4, "hide": NOROAD + NOWING, "weapon": "drum12"}, fresh=True, events=HERE)
# the cut once more: he stays out of reach while the hand goes back, one blow, and both rolls in the middle of the picture, clear of the blade
HELD2 = "-1.05 blade 0; -1 by 0 9.5 2.7 .1 .1; .72 by 0 4.7 1.7 .1 .46; .53 slash side slow; 1.2 hold 1; 1.25 cut 0; 1.25 blade 1; 1.27 by 0 5.0 {x} {y} .5; 1.28 glance {g}; 2.2 by 0 -3 {out} .9 1.0; 2.7 glance 0; 3.0 let 0"
duel("q-cut-h", "sunken-cost", 1010, HELD2.format(x=.7, y=.75, g=0, out=2.6), weapon="blade", hide=BARE)
duel("q-cut-i", "sunken-cost", 1010, HELD2.format(x=1.6, y=.5, g=.35, out=3.2), weapon="blade", hide=BARE)
sword("q-dragon3", "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=[-.4, 1.9, -3.7], fov=70, tilt=-.3, glider=DELTA)
# THE QUARRY once more, turned away from the hoops that hang round the mirror ball: 45 and 60 degrees to the right; the second with CALLIOPE
AWAY = {**QUARRY, "roll": .4, "fov": 70, "hide": NOROAD + NOWING}
shot("b-quarry4", **{**AWAY, "path": [74.5, 1.2, 33.1, 66.6, 1.2, 45.6]}, events=HERE)
shot("b-quarry5", **{**AWAY, "path": [74.5, 1.2, 33.1, 70.1, 1.2, 47.2], "weapon": "gl40", "burst": .1, "rest": 9}, fresh=True, events=HERE.replace("1.05 fire 1; 1.5 fire 0", "1.42 fire 1; 1.52 fire 0").replace("2.15 fire 1; 2.63 fire 0", "2.55 fire 1; 2.65 fire 0"))
duel("q-cut-j", "sunken-cost", 1010, HELD2.format(x=.95, y=.7, g=0, out=2.8).replace("by 0 5.0", "by 0 4.0"), weapon="blade", hide=BARE)
sword("q-dragon4", "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=[-.4, 1.9, -3.7], fov=70, tilt=-.3, glider=DELTA); SHOTS["q-dragon4"]["hide"] += ",Source short world blade ribbon"
HERE6 = HERE.replace("mp5 9 4.4 0", "mp5 9 2.9 0").replace("foego2 4.6 1.5 0", "foego2 4.6 1.45 0").replace("foejump2 1.5 .62", "foejump2 1.0 .55")
shot("b-quarry6", **{**AWAY, "path": [74.5, 1.2, 33.1, 68.9, 1.2, 46.8]}, events=HERE6)
# HOT WAX, last time: the bee is the one of the shout and stays in sight as he flies; the third comes near and gets a shirt over his head on A + 18
LAST = wax(12, 5, 14).replace("foedown 1 9 13", "foedown .6 7 6").replace("3.3 aim bot2; 3.2 foego3 11 1.0 0 1.8; 3.5 foejump3 1.2 .6; 4.15 foejump3 1.0 .5; 3.75 fire 1; 3.9 fire 0", "3.25 aim bot2; 3.12 foego3 2.5 .1 0 .62; 3.72 fire 1; 3.86 fire 0; 4.05 foego3 3.0 .7 0 .5")
shot("b-shirt6", **{**WAX, "fov": 68}, fresh=True, events=LAST)
sword("q-dragon5", "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=[-.3, 1.8, -3.4], fov=70, tilt=-.3, glider=DELTA); SHOTS["q-dragon5"]["hide"] += ",Source short world blade ribbon"
shot("b-quarry7", **{**AWAY, "path": [74.5, 1.2, 33.1, 68.9, 1.2, 46.8]}, events=HERE6)
# the glove goes where `hands` says, whatever the blade's own place is: so the sword hand of the dragon shot is set there
for i, h in (("6", [.62, -.50, .0]), ("7", [.50, -.36, .22])):
    sword("q-dragon" + i, "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=[-.3, 1.8, -3.4], fov=70, tilt=-.3, glider=DELTA, hands=[-.24, -.20, .42] + h); SHOTS["q-dragon" + i]["hide"] += ",Source short world blade ribbon"
shot("b-shirt7", **{**WAX, "fov": 68}, fresh=True, events=LAST.replace("3.12 foego3 2.5 .1 0 .62; 3.72 fire 1; 3.86 fire 0", "3.12 foego3 2.6 .1 0 .42; 3.78 fire 1; 3.92 fire 0"))
# the blade's flat side to the eye (6 and 7 showed its edge: nothing), a step nearer
for i, e in (("8", [-.3, 1.8, -3.4]), ("9", [-.3, 1.5, -2.8])):
    sword("q-dragon" + i, "knight-shift", 2440, "-1.05 blade 2; " + DRAG, cam="chase", eye=e, fov=70, tilt=-.3, glider=DELTA); SHOTS["q-dragon" + i]["hide"] += ",Source short world blade ribbon"
# the quarry without the bat: his dress has wings on its back
shot("b-quarry8", **{**AWAY, "path": [74.5, 1.2, 33.1, 68.9, 1.2, 46.8]}, events=HERE6.replace("foe2 25 ", "foe2 12 "))
shot("b-quarry9", **{**AWAY, "path": [74.5, 1.2, 33.1, 68.9, 1.2, 46.8]}, events=HERE6.replace("foe2 25 ", "foe2 3 "))
# HOT WAX without the bee (small wings on her back) and without the shot that met nobody: the cannon holds four, so the last one is there for the clown
FOUR = LAST.replace("2.24 fire 1; 2.37 fire 0; ", "").replace("3.12 foego3 2.5 .1 0 .62; 3.72 fire 1; 3.86 fire 0", "3.12 foego3 2.6 .1 0 .42; 3.74 fire 1; 3.88 fire 0")
for i, who in (("8", 9), ("9", 3)): shot("b-shirt" + i, **{**WAX, "fov": 68}, fresh=True, events=FOUR.replace("foe2 5 ", "foe2 %d " % who))

# ================================================================== v5: more flying, more arenas, and who you play with
for c, n in (("soundhole", 76), ("tape-deck", 70), ("ghost-train", 70), ("underpass", 70), ("scrapheap", 70), ("static", 70), ("star-jar", 70), ("windfall", 70), ("ceasefire", 70)):
    shot("z-" + c, place="race:" + c, s=20, seconds=n, warm=1, skip=60, body="pilot", cruise=62, cam="fp", fov=86, rivals=[60, 1.6, .3, 80, -2.6, 1.0, 100, 2.4, .8, 120, -1.4, .4, -30, 2.0, .5], style=LOST, glider=WEB, weapon="blade", events="-.9 blade 1", hide=BARE)

# ---- first looks: four pictures a second, to choose from
def look(id, course, s, ev, **k): sword(id, course, s, ev, **{**dict(skip=15, seconds=3.5), **k})
TRIO = [70, 2.0, .4, 80, -3.2, 1.6, 90, 3.0, 1.2, -46, -2.4, .6, -60, 2.0, .5]
WING4 = "-1 by 0 .8 -4.4 .3 .1; -1 by 1 2.0 4.3 .5 .1; -1 by 2 5.0 .3 1.9 .1; .3 by 0 2.6 -3.9 .5 2.2; .5 by 1 1.0 4.0 .2 2"
look("y-four-a", "soundhole", 170, WING4, cam="chase", eye=[0, 1.9, -6.4], fov=66, rivals=TRIO, glider=DELTA)
look("y-four-b", "soundhole", 230, WING4.replace("5.0 .3 1.9", "-3.5 .4 1.9"), cam="chase", eye=[1.0, .9, 6.6], fov=66, rivals=TRIO, glider=DELTA)
look("y-dive-a", "ceasefire", 1735, "-1 by 0 7 1.8 -.6 .1; .5 by 0 5 2.0 -.4 1.5", fov=90, cruise=70)
look("y-dive-b", "ceasefire", 1735, "-1 by 0 3 2.8 -.3 .1", cam="chase", eye=[-.4, 1.9, -3.4], fov=80, cruise=70, glider=DELTA)
look("y-bank-a", "star-jar", 2195, "-1 by 0 6 1.6 .5 .1", fov=88, roll=2.7, cruise=62)
look("y-bank-b", "ghost-train", 1895, "-1 by 0 6 -2.0 .4 .1", cam="chase", eye=[.4, 1.3, -3.6], fov=76, roll=2.7, cruise=60, glider=CASE)
look("y-bank-c", "ghost-train", 1895, "-1 by 0 6 -2.0 .4 .1", fov=88, roll=2.7, cruise=60)
look("y-wing-a", "windfall", 1185, "-1 by 0 7 2.6 .8 .1", cam="chase", eye=[-.2, .75, -2.3], fov=84, glider=BROLLIES)
look("y-wing-b", "windfall", 1185, "-1 by 0 7 2.6 .8 .1", cam="chase", eye=[-.2, .75, -2.3], fov=84, glider=SILVER)
look("y-wing-c", "windfall", 2150, "-1 by 0 -6 2.4 1.2 .1; .3 by 0 -3.5 2.6 1.0 2", cam="chase", eye=[.8, .2, 3.4], fov=74, glider=DELTA)
look("y-eye-a", "underpass", 90, "-1 by 0 6 2.0 .3 .1; .45 warp; .5 by 0 2 2.4 .2 .5; 1.1 let 0", fov=88)
look("y-eye-b", "underpass", 90, "-1 by 0 6 2.0 .3 .1; .45 warp; .5 by 0 2 2.4 .2 .5; 1.1 let 0", cam="chase", eye=[-.6, 1.1, -3.6], fov=78, glider=CASE)
look("y-reel", "tape-deck", 625, "-1 by 0 6 -1.8 .5 .1", fov=86)
look("y-bat", "tape-deck", 1200, "-1 by 0 4 2.6 .3 .1", cam="chase", eye=[-.4, 1.5, -3.4], fov=74, glider=CASE)
look("y-drum", "soundhole", 1280, "-1 by 0 5 -2.4 .3 .1", cam="chase", eye=[.5, 1.4, -3.8], fov=72, glider=DELTA)
def pan(id, place, x, y, z):
    import math
    shot(id, place="match:" + place, warm=3, seconds=8, skip=40, body="stand", cam="path", ease="linear", eye=[x, y, z], to=[v for k in range(13) for v in (x + 20 * math.sin(k * math.pi / 6), y + 1.5, z + 20 * math.cos(k * math.pi / 6))], fov=84, hide=NOROAD + NOWING)
pan("x-amp", "amp-sky", 0, 1.8, -26); pan("x-amp2", "amp-sky", 0, 1.8, 0); pan("x-stage", "backstage", 0, 3.6, -39); pan("x-stage2", "backstage", 0, 3.4, 0); pan("x-hotel", "no-vacancy", -1.25, 1.8, -7.5); pan("x-grave", "grave-shift", 3, 1.8, 10)
pan("x-wind", "windseam", 2, 1.9, -85); pan("x-moon", "green-room", 1.25, 1.8, -2.6)

# ---- second looks
def out(id, course, s, ev, **k): look(id, course, s, "-1.05 blade 2; " + ev, **{**dict(cam="chase", glider=DELTA), **k}); SHOTS[id]["hide"] += ",Source short world blade ribbon"
out("y-four-c", "soundhole", 170, "-1 by 0 1.4 -3.0 .2 .1; -1 by 1 2.6 3.1 .5 .1; -1 by 2 5.2 -.5 1.8 .1; .3 by 0 2.8 -2.8 .4 2.2; .4 by 1 1.2 3.0 .2 2", eye=[.1, 1.5, -4.6], fov=72, rivals=TRIO)
out("y-four-d", "soundhole", 285, "-1 by 0 .4 -2.9 .1 .1; -1 by 1 -.9 2.8 .5 .1; -1 by 2 -3.4 .9 1.9 .1; .3 by 0 -.8 -2.8 .3 2; .4 by 1 .5 2.7 .2 2", eye=[.5, .55, 4.2], fov=78, rivals=TRIO)
out("y-wing-d", "tape-deck", 1200, "-1 by 0 -4 2.4 .9 .1; .2 by 0 -1.5 2.5 .6 1.6", eye=[.3, .2, 1.9], fov=86)
out("y-wing-e", "windfall", 2130, "-1 by 0 -5 2.4 1.0 .1; .2 by 0 -2 2.6 .7 1.6", eye=[.3, .15, 1.9], fov=86)
out("y-wing-f", "tape-deck", 1200, "-1 by 0 4 2.6 .3 .1", eye=[-.3, 1.7, -2.1], fov=86)
out("y-eye-c", "underpass", 90, "-1 by 0 5 2.4 .3 .1; .45 warp; .5 by 0 0 2.6 .2 .7; 1.3 let 0", eye=[-.5, 1.1, -3.0], fov=80, glider=SILVER)
out("y-eye-d", "underpass", 90, "-1 by 0 5 2.4 .3 .1; .45 warp; .5 by 0 0 2.6 .2 .7; 1.3 let 0", eye=[-.5, 1.7, -2.9], fov=80)
# the arena, three more places. Nobody of the bat, the bee, the sun
FOOT = dict(warm=5, seconds=5, skip=10, body="stand", glide=False, cam="fp", roll=.3, burst=.12, rest=9, style=LOST, glider=WEB, hide=NOROAD + NOWING, fresh=True)
def yaw(x, y, z, deg, far=12):
    import math
    return [x, y, z, x + far * math.sin(math.radians(deg)), y, z + far * math.cos(math.radians(deg))]
def three(a, b, c): return f"-4.5 foe{a} 0; -4.4 foeland 1; -4.5 foe2{b} 0; -4.4 foeland2 1; -4.5 foe3{c} 0; -4.4 foeland3 1; "
SHOOT = ".1 foefire 1 5; .15 foefire2 1 5; .3 foefire3 1 5; "
REC = three(" 23 mp5 8 1.2", " 10 mp5 6 -3.0", " 3 mp5 8.5 3.8") + SHOOT + ("-.1 foego 4.4 .7 0 1.7; -.1 foego2 2.8 -.7 0 1.45; .2 foego3 5.2 2.1 0 1.8; .45 foejump2 1.1 .6; 1.0 foejump3 1.0 .55; "
    "1.42 fire 1; 1.52 fire 0; 1.5 foedown2 -6 7 10; 1.6 aim bot0; 1.65 foego 2.7 -.1 0 .6; 1.75 foejump .8 .5; 2.17 fire 1; 2.27 fire 0; 2.25 foedown 1 8 13; 2.35 aim bot2; 2.3 foego3 3.0 .3 0 .75; 2.92 fire 1; 3.02 fire 0; 3.0 foedown3 5 7 11")
shot("b-rec", **FOOT, place="match:amp-sky", path=[0, 1.2, -26, 0, 1.2, -14], fov=74, weapon="records", aim="bot1", events=REC)
MATE = ("-4.6 mate 1; -4.5 foe 24 vec 1.9 -1.15 0; -4.4 foeland 1; -4.4 foeat 1; -4.5 foe2 13 mp5 7.5 -2.2 0; -4.4 foeland2 1; -4.5 foe3 14 mp5 7 2.4 0; -4.4 foeland3 1; -4.5 foe4 9 mp5 10 .6 0; -4.4 foeland4 1; .1 foefire 1 1.2; .15 foefire2 1 5; .2 foefire3 1 5; .3 foefire4 1 5; "
    "-.1 foego2 4.2 -1.6 0 1.5; -.1 foego3 3.6 .9 0 1.6; .1 foego4 6.0 .3 0 2; .5 foejump3 1.0 .6; 1.5 foedown2 -5 7 10; 1.55 foeat 3; 1.42 fire 1; 1.52 fire 0; 2.17 fire 1; 2.27 fire 0; 2.25 foedown3 5 8 11; 2.35 aim bot3; 2.3 foego4 3.2 0 0 .7; 2.92 fire 1; 3.02 fire 0; 3.0 foedown4 0 8 13; 3.1 foefire 0; 3.2 foejump 1.0 .55; 3.85 foejump 1.0 .55")
shot("b-mate", **FOOT, place="match:no-vacancy", path=yaw(16.3, 6.2, 1.0, 14), fov=76, weapon="drum12", aim="bot2", events=MATE)
shot("b-mate2", **FOOT, place="match:no-vacancy", path=yaw(-1.25, 1.2, -7.5, 42), fov=76, weapon="drum12", aim="bot2", events=MATE)
AXE = three(" 13 mp5 7 .4", " 23 mp5 7.5 3.4", " 14 mp5 8.5 -2.6") + SHOOT + ("-.2 foego 1.75 .1 0 1.45; .1 foego2 2.0 .7 0 1.95; .3 foego3 1.8 -.35 0 2.5; .6 foejump .9 .5; 1.5 foejump2 1.0 .6; 2.2 foejump3 .8 .5; 1.12 slash side; 1.5 foedown -9 6 7; 1.55 aim bot1; 1.87 slash back; 2.25 foedown2 9 7 7; 2.35 aim bot2; 2.62 slash up; 3.0 foedown3 0 12 9")
shot("b-axe", **{**FOOT, "roll": .2}, place="match:green-room", path=yaw(1.25, 1.2, -2.6, 38), fov=80, weapon="axe", aim="bot0", events=AXE)
shot("b-axe2", **{**FOOT, "roll": .2}, place="match:grave-shift", path=yaw(3, 1.2, 10, 140), fov=80, weapon="axe", aim="bot0", events=AXE)
HERE7 = HERE6.replace("foe2 25 ", "foe2 23 ").replace("foego 2.7 -.8 0 1.5", "foego 1.9 -.55 0 1.5").replace("foego2 2.7 -.2 0 1.05", "foego2 1.9 .1 0 1.05")
shot("b-quarry10", **{**AWAY, "skip": 10, "path": [74.5, 1.2, 33.1, 68.9, 1.2, 46.8]}, events=HERE7)
shot("h-rooms", place="home", seconds=3, warm=2, skip=30, body="stand", cam="fp", fov=60, style=LOST, events="-1.5 rooms", path=[])

# ---- third looks
out("y-wing-g", "tape-deck", 1200, "-1 by 0 -4 2.2 .8 .1; .2 by 0 -1.3 2.3 .5 1.6", eye=[.25, .3, 1.5], fov=92)
out("y-wing-h", "tape-deck", 1200, "-1 by 0 -4 2.2 .8 .1; .2 by 0 -1.3 2.3 .5 1.6", eye=[-1.5, .5, 1.0], fov=88)
MATE3 = MATE.replace("foego2 4.2 -1.6", "foego2 2.9 -1.1").replace("foego3 3.6 .9", "foego3 2.6 .55").replace("foego4 6.0 .3", "foego4 3.9 -.2").replace("foego4 3.2 0 0 .7", "foego4 2.5 -.1 0 .7").replace("vec 1.9 -1.15", "vec 1.8 -1.0")
shot("b-mate3", **FOOT, place="match:no-vacancy", path=yaw(16.0, 6.2, 2.2, -4), fov=76, weapon="drum12", aim="bot2", events=MATE3)
shot("b-mate4", **FOOT, place="match:amp-sky", path=[0, 1.2, 8, 0, 1.2, 20], fov=76, weapon="drum12", aim="bot2", events=MATE3)
SHOTS["h-rooms"].update(cam="path", space="home", eye=[-3.9, 1.75, -1.4], to=[-8, 1.9, -1.0], ease="linear")
shot("h-rooms2", place="home", seconds=3, warm=2, skip=30, cam="path", space="home", ease="linear", fov=80, eye=[0, 1.7, -1], to=[-8, 1.7, -1, 0, 1.7, 7, 8, 1.7, -1], style=LOST, events="-1.5 rooms")

# ---- the new shots in full (what the film uses)
def full(id, like, **k): SHOTS[id] = {**{a: b for a, b in SHOTS[like].items() if a != "skip"}, "id": id, "seconds": 3, **k}
full("f-dive", "y-dive-a"); full("f-four", "y-four-c"); full("f-faces", "y-four-d"); full("f-bank", "y-bank-a")
out("y-wing-i", "tape-deck", 1200, "-1 by 0 -4 2.4 .3 .1; .2 by 0 -1.5 2.35 -.1 1.6", eye=[.25, .38, 1.62], fov=92); full("f-wings", "y-wing-i")
out("y-eye-e", "underpass", 90, "-1 by 0 5 2.4 .3 .1; .45 warp; .5 by 0 0 2.6 .2 .7; 1.3 let 0", eye=[-.5, 1.7, -2.9], fov=80, rivals=[70, 2.0, .4]); full("f-under", "y-eye-e"); SHOTS["f-under"]["hide"] += ",sky road,SPEED sky roads,SPEED boost pad ,SPEED jump pad "   # gold boards that stand in the picture for one frame in six: a strobe
shot("b-rec2", **{**FOOT, "seconds": 4}, place="match:no-vacancy", path=yaw(16.0, 6.2, 2.2, -4), fov=74, weapon="records", aim="bot1", events=REC.replace("foego3 5.2 2.1", "foego3 4.4 1.0").replace("mp5 8.5 3.8", "mp5 8.5 1.6"))
AXE2 = three(" 13 mp5 7 -.7", " 23 mp5 7.5 2.4", " 14 mp5 8.5 -2.2") + SHOOT + ("-.2 foego 1.75 -.4 0 1.45; .1 foego2 2.0 .25 0 1.95; .3 foego3 1.8 -.5 0 2.5; .6 foejump .9 .5; 1.5 foejump2 1.0 .6; 2.2 foejump3 .8 .5; 1.12 slash side; 1.5 foedown -9 6 7; 1.55 aim bot1; 1.87 slash back; 2.25 foedown2 9 7 7; 2.35 aim bot2; 2.62 slash up; 3.0 foedown3 0 12 9")
shot("b-axe3", **{**FOOT, "roll": .2, "seconds": 4}, place="match:green-room", path=yaw(1.25, 1.2, -2.6, 38), fov=80, weapon="axe", aim="bot0", events=AXE2)
full("b-mate5", "b-mate4", seconds=4.2); full("b-quarry11", "b-quarry10", seconds=4)
for k in ("b-rec2", "b-axe3"): SHOTS[k].pop("skip", None)
# second takes: the dive begins later (it left the bomber only at the end), the wings fill the picture, the records fly in the desert
full("f-dive2", "y-dive-a", s=1905, seconds=3.6)
out("y-wing-j", "tape-deck", 1200, "-1 by 0 -4 2.4 .3 .1; .2 by 0 -1.4 2.5 -.1 1.6", eye=[.05, .42, 1.7], fov=66); full("f-wings2", "y-wing-j")
shot("b-rec3", **{**FOOT, "seconds": 4}, place="match:windseam", path=yaw(2, 1.3, -85, 80), fov=74, weapon="records", aim="bot1", events=REC.replace("foego3 5.2 2.1", "foego3 4.4 1.2").replace("mp5 8.5 3.8", "mp5 8.5 2.2"))
SHOTS["b-rec3"].pop("skip", None)
full("f-dive3", "y-dive-a", s=1808, seconds=3.6)
full("f-dive4", "y-dive-a", seconds=6.6)         # the whole way: out of the bomber at 2.8 s, the ground from there
