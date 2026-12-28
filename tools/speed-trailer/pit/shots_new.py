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
    shot(id, **{**dict(place="race:" + course, s=max(1, s - warm * cruise), warm=warm, seconds=4, body="pilot", cruise=cruise, cam="chase", fov=62, eye=[1.2, 1.0, -4.6], rivals=PACK, hide="Pedal in your hand,Flight controls"), **k})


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
