#!/usr/bin/env python3
"""The shot list of the trailer, as data. render.sh turns the ids it is given into the JSON that V030Trailer reads.

  python3 shots.py <out.json> <id>... | all | prefix*        python3 shots.py --list

place   home | race:<course> | match:<map> | gig:<id>[@map] | night:<map>        warm    seconds played before the camera rolls
s       race only: metres along the course to start from; negative: seconds before the green light (needs fresh)
body    pilot (flies the course) | path (flies through `path` at `speed`) | stand | fly (toward `aim`) | boss (plays the boss fight)
aim     way | enemy | boss | rival | player | bot<i> | racer<i> | "x y z"         where the gun points; fire, burst, rest: the trigger
cam     fp (your eyes) | chase (behind you) | over (over your shoulder at `track`) | on (behind `track`) | rival / bot (behind `who`; -1 picks the busiest bot) | boss | path (its own way: eye -> to)
eye,to  points x,y,z,...; for cameras that follow somebody: right, up, forward of them, several points = the camera travels
space   world | line (metres along the course, right, up) | home | level / fixed (for following cameras: no pitch / no turning)
events  "1.2 warp; 2 fire 1": see RunEvents in V030Trailer.Body.cs. rivals: metres ahead, right, up for each racer in turn.
"""
import fnmatch, json, sys

DEFAULT = dict(id="", place="home", preset="team_respawn", loud="", weapon="", style="", events="", hide="", glider=-1, seed=7, volume=1, sub=1, skip=1, who=-1, level=0,
               warm=2.0, seconds=3.0, fresh=False, hud=False, heal=True, s=-1.0, cruise=46.0, rivals=[], toys=True,
               body="stand", aim="way", path=[], speed=45.0, lead=.5, fire=False, glide=True, jet=False, burst=.5, rest=.4, stick=0.0, hands=[],
               cam="fp", space="world", track="", ease="smooth", fov=66.0, fovTo=0.0, roll=1.0, shake=0.0, follow=8.0, ahead=0.0, tilt=0.0, eye=[], to=[])
SHOTS = {}


def shot(id, **k):
    bad = set(k) - set(DEFAULT)
    assert not bad, (id, bad)
    assert id not in SHOTS, id
    d = dict(DEFAULT, id=id)
    for key, v in k.items():
        d[key] = [float(x) for x in v] if isinstance(DEFAULT[key], list) else type(DEFAULT[key])(v)
    SHOTS[id] = d


# ---- proof of the pipeline
shot("test-a", place="race:soundhole", s=150, seconds=2, warm=1.0, body="pilot", cam="fp", fov=70, rivals=[14, -4, 1, 24, 5, 2, 34, -2, -2, 8, 7, 0, 44, 0, 3])
shot("test-b", place="race:soundhole", s=150, seconds=2, warm=1.0, body="pilot", cam="chase", fov=60, eye=[1.2, 1.0, -5.0], rivals=[14, -4, 1, 24, 5, 2, 34, -2, -2, 8, 7, 0, 44, 0, 3])

# ---- scouting: a whole lap or a turn around a map, one picture a second (skip)
for c in "soundhole tape-deck ghost-train underpass scrapheap static".split():
    shot("scout-" + c, place="race:" + c, s=60, seconds=100, warm=1, skip=60, body="pilot", cruise=52, cam="chase", fov=62, eye=[1.4, 1.1, -5.5], rivals=[14, -4, 1, 24, 5, 2, 34, -2, -2, 8, 7, 0, 44, 0, 3])


def ring(cx, cy, cz, r, n=9, start=0):
    import math
    return [v for i in range(n) for v in (cx + r * math.sin(start + i * 2 * math.pi / (n - 1)), cy, cz + r * math.cos(start + i * 2 * math.pi / (n - 1)))]


for m, c, r, h in (("amp-sky", (0, 20, 0), 95, 40), ("multistorey", (0, 25, -15), 110, 60), ("spillway", (0, 90, -40), 190, 120), ("cloudweir", (0, 40, 0), 120, 55), ("starwell", (0, 30, 0), 120, 45),
                   ("shaft", (-70, 0, 0), 55, 10), ("lullaby", (0, 25, 0), 70, 40), ("backstage", (0, 15, 0), 70, 35), ("demo-arena", (0, 12, 0), 70, 26), ("windseam", (0, 40, 0), 120, 55), ("stonewood", (0, 25, 0), 120, 45)):
    shot("scout-" + m, place="match:" + m, seconds=20, warm=6, skip=60, body="stand", cam="path", ease="linear", fov=68, eye=ring(c[0], h, c[2], r), to=c)

# ---- which outfit and glider read well from behind: one picture each
STYLES = "volt_mohawk crimson_reaper turbo_ghost riot_spark nitro_fang ash_drifter oxblood_ace riot splitlip vandal headliner cinder_scout slag_warden ember_courier kiln_duelist glasswalker tephra_diver caldera_knight soot_sparrow pumice_monk verdant_reclaimer neon_smelter frostline_surveyor dune_signal tidewrecker circuit_jester lantern_keeper rivet_bruiser aurora_medic thunderhead mirage_thief koi_lancer static_owl magma_golem paper_crane".split()
shot("scout-styles", place="race:soundhole", s=2100, seconds=len(STYLES), warm=2, skip=60, body="pilot", cruise=34, cam="chase", fov=40, eye=[1.6, .5, -2.6], glider=1, events=";".join(f"{i - .98:.2f} style {n}" for i, n in enumerate(STYLES)))
shot("scout-gliders", place="race:soundhole", s=2700, seconds=6, warm=1, skip=30, body="pilot", cam="chase", fov=50, eye=[1.6, .8, -3.6], events=";".join(f"{i * 1 - .9:.2f} glider {i}" for i in range(6)))

# ---- races. PACK: five rivals around you (metres ahead, right, up)
PACK = [14, -4, 1, 24, 5, 2, 34, -2, -2, 8, 7, 0, 44, 0, 3]
TIGHT = [6, -4, 1, 11, 4, 2, 17, -2, -1, -5, 5, 1, 24, 1, 3]
HERO = "volt_mohawk"  # the iguana with the mohawk: the character everybody starts with


def race(id, course, s, **k):
    """s: where on the course the first picture is taken."""
    warm = k.pop("warm", 1.2)
    cruise = k.get("cruise", 50)
    if s >= 0:
        s = max(1, s - warm * cruise)
    shot(id, **{**dict(place="race:" + course, s=s, warm=warm, seconds=4, body="pilot", cruise=cruise, cam="chase", fov=64, eye=[1.2, 1.0, -4.6], rivals=PACK, hide="Pedal in your hand,Flight controls", style=HERO, glider=1), **k})


race("r-kraken", "soundhole", 90, eye=[1.4, 1.0, -5.0, .4, .7, -4.0], fov=62, fovTo=74)
race("r-kraken-by", "soundhole", 150, cam="path", space="line", track="player", eye=[215, 9, -3, 222, 7, 1], fov=60, fovTo=48)
race("r-start", "ghost-train", -1.4, fresh=True, eye=[1.6, 1.3, -6.0], fov=66, seconds=5)
race("r-start-front", "tape-deck", -1.4, fresh=True, cam="path", space="line", track="player", eye=[34, 5, 2, 48, 4, 5], fov=58, seconds=5)
race("r-mouth", "ghost-train", 40, eye=[-1.0, .9, -4.4], fov=70)
race("r-wheel", "ghost-train", 1720, eye=[2.4, .6, -5.0, -1.8, .8, -4.6], fov=64, rivals=TIGHT)
race("r-eye", "underpass", 50, eye=[.3, 1.2, -4.8], fov=70)
race("r-lizard", "underpass", 1250, cam="fp", fov=84)
race("r-hands", "underpass", 2040, eye=[-1.6, .8, -4.6], fov=68, rivals=TIGHT)
race("r-crusher", "scrapheap", 70, eye=[1.0, 1.1, -5.0], fov=66)
race("r-furnace", "scrapheap", 1010, eye=[-.8, .8, -4.4], fov=70)
race("r-airliner", "scrapheap", 2440, cam="fp", fov=84)
race("r-lava", "scrapheap", 2770, eye=[2.0, .9, -4.6], fov=66, rivals=TIGHT)
race("r-reel", "tape-deck", 620, eye=[1.8, 1.0, -5.2], fov=66, rivals=TIGHT)
race("r-reel-by", "tape-deck", 640, cam="path", space="line", track="player", eye=[735, 7, 2], fov=62, rivals=TIGHT)
race("r-spiral", "tape-deck", 1590, cam="fp", fov=84, rivals=TIGHT)
race("r-vu", "tape-deck", 2920, eye=[.4, .9, -4.2], fov=72)
race("r-horn", "soundhole", 1740, cam="fp", fov=84, events="0.8 warp; 1.6 fuel")
race("r-horn-chase", "soundhole", 1752, eye=[-1.1, 1.0, -4.4], fov=66, fovTo=80, events="0.8 warp; 1.6 fuel")
race("r-organ", "soundhole", 3220, eye=[-1.8, .9, -4.8], fov=66, rivals=TIGHT)

# ---- the cast: faces on the start line, faces in the pack, and one flyer who is somebody else on every beat
race("r-ready", "ghost-train", -1.4, fresh=True, eye=[.9, .1, 3.2, .7, .0, 2.6], ahead=-.4, tilt=-.15, fov=38, seconds=4)
race("r-ready-side", "soundhole", -1.4, fresh=True, eye=[2.6, .1, 2.2, 1.8, .0, 2.8], tilt=-.2, fov=40, seconds=4)
CAST = "volt_mohawk nitro_fang tephra_diver circuit_jester caldera_knight turbo_ghost verdant_reclaimer crimson_reaper dune_signal riot_spark static_owl aurora_medic frostline_surveyor koi_lancer neon_smelter paper_crane".split()
swap = lambda every, wings: ";".join(f"{i * every:.3f} style {n}" + (f";{i * every:.3f} glider {(i + 1) % 6}" if wings else "") for i, n in enumerate(CAST) if i)
race("r-cast", "soundhole", 2150, seconds=6.4, cruise=44, eye=[.75, .0, 3.0], ahead=-.35, tilt=-.02, fov=36, follow=14, events=swap(.4, True), rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
race("r-cast-2", "static", 900, seconds=6.4, cruise=44, eye=[-.75, -.1, 2.9], ahead=-.35, tilt=-.02, fov=36, follow=14, events=swap(.4, True), rivals=[-34, -5, 1, -42, 5, 2, -50, -3, -2, -60, 4, 1, -70, 0, 3])
race("r-cast-back", "underpass", 1500, seconds=6.4, cruise=44, eye=[1.1, .5, -2.6], fov=52, follow=12, events=swap(.4, True))
race("r-pass", "soundhole", 2700, cam="path", space="line", track="player", eye=[2790, 2.4, .2], fov=70, fovTo=60, rivals=[-3, -4, 1, 5, 4, 2, 9, -2, -1, -8, 3, 1, 14, 1, 3])

# ---- the band, close: each rival is one of the cast on a flying instrument (0 TREBLE heart on a violin, 1 BASS cloud on a bass guitar, 2 ALTO flytrap on a saxophone,
# 3 TENOR bulldog on a trombone with a spiked bell, 4 REED raccoon on a clarinet)
race("r-band", "soundhole", 340, cam="rival", who=0, eye=[1.0, 1.0, 7.0, .3, .9, 5.4], ahead=-3, tilt=.3, fov=50, rivals=[12, -1.2, 0, 7, 2.8, .8, 3, -3.6, 1.6, -3, 1.6, 2.6, -6, -2, -1])
race("r-band-2", "tape-deck", 700, cam="rival", who=1, eye=[-1.4, .5, 6.0, -.8, .6, 4.6], ahead=-2, tilt=.4, fov=50, rivals=[5, -2.6, .8, 12, .6, 0, 7, 3.4, 1.4, 1, -1.4, 2.4, -4, 3, -1])
race("r-tenor", "tape-deck", 600, cam="rival", who=3, eye=[1.2, 1.7, -5.2, .5, 1.2, -4.0], ahead=3, tilt=.4, fov=58, rivals=[20, -3.4, 1, 26, 3, 2, 33, -1, -1, 9, 0, 0, 14, 3.2, 1])
race("r-tenor-2", "soundhole", 2560, cam="rival", who=3, eye=[-1.1, 1.6, -5.0, -.4, 1.2, -4.0], ahead=3, tilt=.4, fov=58, rivals=[20, 3.4, 1, 26, -3, 2, 33, 1, -1, 9, 0, 0, 14, -3.2, 1])
race("r-duel", "static", 960, cam="rival", who=1, eye=[2.6, .7, 3.6, 2.0, .6, 2.6], ahead=-.3, tilt=.3, fov=52, follow=12, rivals=[26, -4, 1, 1, 2.6, 0, 34, 4, 2, -14, -3, 1, -20, 3, 2])
race("r-duel-2", "soundhole", 2150, cam="rival", who=0, eye=[-2.6, .7, 3.4, -2.0, .6, 2.6], ahead=-.3, tilt=.3, fov=52, follow=12, rivals=[1, -2.6, 0, 26, 2, 1, 34, 4, 2, -14, -3, 1, -20, 3, 2])
race("r-feedback", "static", 1000, cam="rival", who=5, eye=[-2.8, 1.2, 5.4, -1.8, 1.0, 4.4], ahead=-.4, tilt=.5, fov=52, follow=12, rivals=[26, -4, 1, 34, 4, 2, 42, 0, 2, -14, -3, 1, -20, 3, 2, 1, -3.4, 0])
race("r-conductor", "ghost-train", 1000, cam="rival", who=5, eye=[2.8, 1.0, 5.0, 1.9, .9, 4.2], ahead=-.4, tilt=.5, fov=52, follow=12, rivals=[26, -4, 1, 34, 4, 2, 42, 0, 2, -14, -3, 1, -20, 3, 2, 1, 3.4, 0])
race("r-pack-fp", "soundhole", 2560, cam="fp", fov=84, rivals=[5, -2.4, .3, 9, 2.8, .8, 14, -.6, 2, 11, 5, 0, 19, -3, 1])

# ---- STATIC, the storm
race("r-storm", "static", 560, eye=[1.3, .9, -4.8], fov=66, rivals=[9, -3.6, .6, 16, 3.4, 1.4, 25, -1, -1, 13, -.5, 2.6, 34, 1, 2])
race("r-storm-fp", "static", 1950, cam="fp", fov=84, rivals=TIGHT)
race("r-ears", "static", 2320, eye=[-1.2, .9, -4.6], fov=66, rivals=[9, 3.6, .6, 16, -3.4, 1.4, 25, 1, -1, 13, .5, 2.6, 34, -1, 2])

# ---- fights. A flight through each map three ways: your eyes with the gun, from behind, and whichever bot has the most going on
FLIGHTS = {  # world points, speed
    "amp-sky": ([0, 46, -98, 8, 30, -54, 20, 25, -4, 32, 26, 30, 70, 44, 62, 40, 60, 92, -30, 44, 60], 48),
    "multistorey": ([-62, 74, -72, -24, 54, -30, -9, 37, -12, -5, 16, -5, 0, 5, 6, 18, 4, 30], 46),
    "spillway": ([10, 120, -330, 4, 74, -200, 14, 58, -90, 6, 84, 10, 0, 150, 60, 0, 190, 120], 62),
    "cloudweir": ([-160, 44, -190, -70, 62, -86, -33, 70, -42, 0, 77, -3, 40, 84, 44, 90, 70, 100], 52),
    "starwell": ([60, 44, -130, 46, 30, -50, 34, 40, 40, 14, 58, 100, -50, 60, 110, -90, 40, 20], 52),
    "lullaby": ([-92, 40, 62, -34, 22, 22, 14, 16, -6, 58, 30, -40, 40, 46, -66, -20, 40, -60, -70, 26, -20], 42),
    "shaft": ([-130, 26, 70, -88, 14, 20, -52, 16, -20, -20, 24, -52, 30, 26, -40, 70, 20, 10], 44),
    "demo-arena": ([-66, 24, -56, -24, 24, -16, 16, 20, 14, 56, 30, 48, 20, 40, 76, -40, 30, 50], 46),
    "screamline": ([-40, 12, -20, -84, 20, -38, -140, 46, -52, -200, 70, -60, -238, 74, -14, -210, 56, 50, -120, 40, 80], 54),
    "last-berth": ([-150, 46, -58, -74, 34, -24, -36, 32, -10, 0, 31, 0, 36, 36, 12, 80, 50, 44, 110, 50, 100], 52),
    "backstage": ([-2, 9, -52, 0, 12, -30, 0, 12, -10, 0, 10, 12, 3, 14, 26], 30),
    "grave-shift": ([2.2, 2.2, 20, 2.2, 2.2, 12, 1.2, 2.5, 4, .2, 2.5, -6, .4, 2.2, -12, .6, 2.0, -20], 15),
    "hot-wax": ([-12, 2.2, -15.4, -5, 2.2, -15.2, -.6, 2.3, -11.5, 0, 2.6, -3, -.6, 2.6, 6, -1.4, 2.2, 14], 15),
    "relay": ([-40, 112, 110, -78, 92, 30, -104, 76, -50, -126, 68, -120, -146, 66, -200], 56),
    "hull": ([-70, 52, 0, -20, 44, 0, 30, 28, 0, 62, 21, 0, 84, 20, 0, 112, 22, 0, 160, 48, 0], 50),
}
CLAD = dict(zip(FLIGHTS, "nitro_fang volt_mohawk koi_lancer turbo_ghost riot_spark circuit_jester crimson_reaper tephra_diver caldera_knight dune_signal verdant_reclaimer lantern_keeper neon_smelter frostline_surveyor volt_mohawk".split()))
GUNS = dict(zip(FLIGHTS, "mk18 akm mk18 p90 uzis vec akm mk18 akm mk18 p90 mp5 mp5 mk18 akm".split()))
for m, (path, speed) in FLIGHTS.items():
    n = m.replace("demo-arena", "quarry")
    shot(f"f-{n}-fp", place="match:" + m, warm=5, seconds=6, body="path", path=path, speed=speed, cam="fp", fov=84, fire=True, aim="enemy", weapon=GUNS[m], burst=.7, rest=.25, style=CLAD[m], glider=list(FLIGHTS).index(m) % 6)
    shot(f"f-{n}-chase", place="match:" + m, warm=2, seconds=6, body="path", path=path, speed=speed, cam="chase", fov=62, eye=[1.0, .8, -3.3, -.8, .65, -3.1], fire=True, aim="enemy", weapon=GUNS[m], style=CLAD[m], glider=list(FLIGHTS).index(m) % 6)
    shot(f"f-{n}-bot", place="match:" + m, warm=3, seconds=6, body="stand", cam="bot", fov=62, eye=[1.2, .8, -4.2])
    shot(f"f-{n}-face", place="match:" + m, warm=3, seconds=6, body="stand", cam="bot", fov=54, eye=[1.1, .3, 3.6], ahead=-3, space="level")

# the gate of SCREAMLINE is a mouth, and THE NIGHT MARE rears out of the sea behind the big wheel
shot("s-gate", place="match:screamline", warm=2, seconds=5, body="path", path=[262, 11, 10, 226, 8, 10, 196, 7, 10, 140, 16, 10, 70, 34, 16, 0, 44, 20], speed=48, cam="chase", fov=62, eye=[1.0, .8, -3.4], style="caldera_knight", glider=1, fire=True, aim="enemy")
shot("s-mare", place="match:screamline", warm=2, seconds=5, body="path", path=[-96, 30, -44, -140, 44, -52, -200, 66, -60, -240, 74, -20, -220, 60, 50, -150, 44, 90], speed=46, cam="chase", fov=58, eye=[-1.3, .5, -3.6, .9, .5, -3.4], style=HERO, glider=1)
shot("s-mare-wide", place="match:screamline", warm=2, seconds=4, body="stand", cam="path", ease="linear", eye=[-84, 5, -40, -112, 14, -46], to=[-280, 92, -86], fov=44)
shot("y-crab", place="match:relay", warm=2, seconds=5, body="path", path=FLIGHTS["relay"][0], speed=56, cam="chase", fov=46, eye=[1.4, 1.0, -5.0], style="frostline_surveyor", glider=3)
shot("u-mouth", place="match:hull", warm=2, seconds=5, body="path", path=FLIGHTS["hull"][0], speed=50, cam="chase", fov=62, fovTo=72, eye=[.8, .7, -3.4], style=HERO, glider=1)
shot("l-kraken-wide", place="match:last-berth", warm=2, seconds=4, body="stand", cam="path", ease="linear", eye=[-84, 24, -24, -52, 26, -14], to=[-6, 40, 0], fov=66)

# ---- the wings: off an edge, falling, open
shot("w-open", place="match:cloudweir", warm=.35, seconds=3.5, body="path", path=[-120, 110, -130, -70, 70, -80, -32, 70, -40, 0, 77, 0], speed=36, glide=False, events="0.6 glide 1; 0.65 forward 14", cam="chase", space="level", follow=6, fov=60, eye=[2.4, .3, 2.6, 2.6, .2, -2.8], ahead=0, tilt=.4, style=HERO, glider=1)
shot("w-open-2", place="match:amp-sky", warm=.35, seconds=3.5, body="path", path=[0, 70, -98, 8, 44, -54, 20, 34, -4, 32, 30, 30, 70, 44, 62], speed=34, glide=False, events="0.6 glide 1; 0.65 forward 14", cam="chase", space="level", follow=6, fov=60, eye=[-1.5, -.5, -3.2, -2.0, -.1, -3.0], ahead=1, tilt=.6, style="circuit_jester", glider=4)
shot("w-open-fp", place="match:cloudweir", warm=.35, seconds=3.5, body="path", path=[-120, 110, -130, -70, 70, -80, -32, 70, -40, 0, 77, 0], speed=40, glide=False, events="0.6 glide 1; 0.65 forward 16; 1.4 warp", cam="fp", fov=88)

# ---- gigs: a boss, and bikes that lay their own road
SIGN = "Boss sign"  # his name and the hint over his head
shot("b-riot-fp", place="gig:riot", warm=5, seconds=9, body="boss", cam="fp", fov=62, fire=True, aim="boss", weapon="m1014", hide=SIGN, style="volt_mohawk", glider=0)
shot("b-riot-over", place="gig:riot", warm=.5, seconds=9, body="boss", cam="over", track="boss", fov=42, eye=[1.1, .35, -2.6], ahead=20, tilt=-.6, follow=9, aim="boss", fire=True, hide=SIGN)
shot("b-riot", place="gig:riot", warm=.5, seconds=9, body="boss", cam="boss", fov=50, eye=[2.6, .2, 5.0, -2.2, .1, 4.4], space="level", aim="boss", fire=True, hide=SIGN + ",Boss sunburst")
shot("b-vandal-fp", place="gig:vandal", warm=5, seconds=9, body="boss", cam="fp", fov=80, fire=True, aim="boss", weapon="akm", hide=SIGN, style="volt_mohawk", glider=0)
shot("b-vandal", place="gig:vandal", warm=.5, seconds=8, body="boss", cam="boss", fov=48, eye=[2.4, .3, 5.6, -1.8, -.2, 4.4], space="level", aim="boss", fire=True, hide=SIGN)
shot("b-splitlip-fp", place="gig:splitlip", warm=5, seconds=9, body="boss", cam="fp", fov=74, fire=True, aim="boss", weapon="uzis", hide=SIGN, style="volt_mohawk", glider=0)
shot("b-splitlip", place="gig:splitlip", warm=.5, seconds=8, body="boss", cam="boss", fov=50, eye=[2.2, .3, 5.0, -1.6, .1, 4.0], space="level", aim="boss", fire=True, hide=SIGN)
for boss, side in (("riot", 1), ("vandal", -1), ("splitlip", 1)):
    shot(f"b-{boss}-close", place="gig:" + boss, warm=.5, seconds=7, body="boss", cam="boss", fov=46, eye=[1.5 * side, -.5, 3.6, -.9 * side, -.3, 2.7], tilt=.1, ahead=-.3, follow=10, space="level", aim="boss", fire=True, hide=SIGN)
shot("v-courier", place="gig:bootleggers", warm=5, seconds=8, body="stand", events="-4.5 givebot; -0.6 givebot", cam="on", track="courier", fov=60, eye=[3.4, 1.4, 4.4, 3.0, 1.8, -5.5], follow=6)
shot("v-ride", place="gig:bootleggers", warm=3, seconds=6, body="fly", aim="courier", speed=40, events="-2.8 givebot; -0.4 behind courier 14 20", cam="fp", fov=84, stick=1, glide=False, fire=True, weapon="mp5")
shot("v-ride-chase", place="gig:bootleggers", warm=3, seconds=6, body="fly", aim="courier", speed=40, events="-2.8 givebot; -0.4 behind courier 14 20", cam="chase", fov=62, eye=[1.6, 1.4, -5.0], stick=1, glide=False, weapon="mp5", style=HERO)
for m in ("multistorey", "amp-sky"):
    shot(f"v-tank-{m}", place="match:" + m, loud="tank_night", warm=4, seconds=5, body="stand", aim="tank", cam="on", track="tank", space="fixed", fov=50, eye=[7, 2.6, 7, -3, 2.2, 9], ahead=0)

# ---- the night: you stand your ground and they come. The seed decides what wave 2 is: SWARM (eight with blades, running) or FLYERS.
# Wave 1 is swept away in the warm-up; wave 2 walks on about six seconds after its last one is down.
NIGHT = {  # seed; gun; outfit; how near the crowd is when the film rolls
    "amp-sky": (10, "p90", "nitro_fang", 15), "quarry": (4, "akm", HERO, 15), "hot-wax": (17, "p90", "tephra_diver", 9), "grave-shift": (21, "m1014", "crimson_reaper", 9), "no-vacancy": (18, "mk18", "circuit_jester", 9),
}
for m, (seed, gun, who, far) in NIGHT.items():
    k = dict(place="night:" + m.replace("quarry", "demo-arena"), seed=seed, volume=6, body="stand", glide=False, weapon=gun, aim="enemy", fire=True, style=who, seconds=7, warm=3, fresh=False,
             hide="Pedal in your hand", events=f"-1 meet {far}")
    sweep = ";".join(f"{-14 + i} slay" for i in range(8))
    shot(f"n-{m}-fp", **{**k, "warm": 17, "events": sweep + f";-1 meet {far}"}, cam="fp", fov=78, burst=.5, rest=.35)
    shot(f"n-{m}-over", **k, cam="over", track="enemy", fov=54, eye=[.9, .45, -2.5], ahead=12, tilt=-.4, burst=.5, rest=.5)
    shot(f"n-{m}-face", **k, cam="bot", fov=50, eye=[.7, .1, 3.4], ahead=-4, space="level", burst=.4, rest=1.2)

# ---- home: the street, posters going up on the beat (0.4 s), and who you could be, on the drum in front of the stage
shot("h-wall", place="home", seconds=7, warm=1, cam="path", space="home", fov=50, ease="linear", eye=[-2.9, 1.7, -4.2, -2.8, 1.8, 1.2], to=[-8, 1.95, -1.9, -8, 1.95, 2.0], style=HERO,
     events="0.01 post 0; 0.4 post 1; 0.8 post 2; 1.2 post 3; 1.6 post 4; 2.0 post 5; 2.4 post 6; 2.8 post 7; 3.2 post 8; 3.6 post 9; 4.0 post 10")
shot("h-street", place="home", seconds=5, warm=1, cam="path", space="home", fov=72, eye=[1.3, 1.5, -6.6, .7, 1.8, -5.7], to=[0, 2.6, 6.5], style=HERO,
     events="0.01 post 0 track; 0.4 post 1 track; 0.8 post 2 track; 1.2 post 3 track; 1.6 post 4 track; 2.0 post 5 track; 2.4 post 6 track")
shot("h-cast", place="home", seconds=6.4, warm=8, cam="path", space="home", ease="linear", fov=46, eye=[.7, 1.5, -2.1, 2.0, 1.4, -1.9], to=[1.45, 1.3, .64], style=HERO,
     events=";".join(f"{-7.6 + i * .4:.2f} style {n}" for i, n in enumerate(CAST)) + ";-.4 style " + CAST[0] + ";" + swap(.4, False))

if __name__ == "__main__":
    if sys.argv[1:] == ["--list"]:
        for d in SHOTS.values():
            print(f"{d['id']:16} {d['place']:24} {d['body']:6} {d['cam']:6} {d['seconds']:4.1f} s")
        sys.exit()
    out, want = sys.argv[1], sys.argv[2:]
    ids = [i for i in SHOTS if any(w == "all" and not i.startswith(("test", "scout")) or fnmatch.fnmatch(i, w) for w in want)]
    missing = [w for w in want if w != "all" and not any(fnmatch.fnmatch(i, w) for i in SHOTS)]
    if missing or not ids:
        sys.exit(f"no such shot: {missing or want}")
    places = list(dict.fromkeys(SHOTS[i]["place"] for i in ids))  # one load per place
    ids.sort(key=lambda i: places.index(SHOTS[i]["place"]))
    json.dump(dict(shots=[SHOTS[i] for i in ids]), open(out, "w"), indent=1)
    print("filming", " ".join(ids))
