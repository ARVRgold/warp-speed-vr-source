#!/usr/bin/env python3
"""The shots for the store's screenshots, as data for shots.sh. The words are explained in ../speed-trailer/pit/shots.py (THE PIT) and ../speed-trailer/shots.py (races, arenas)."""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.pop("FILM", None)                                              # the film's own lists change with it


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


pit = load("../speed-trailer/pit/shots.py", "pitshots")
fly = load("../speed-trailer/pit/shots_new.py", "flyshots")
pit.SHOTS.clear(); fly.SHOTS.clear()
F1, F2, F3 = "lost-and-found", "death-by-catering", "dead-air"
L0, L4, L5, L6, L7, L8 = "on-air", "deep-cuts", "space-bar", "dead-on-tour", "heavy-medieval", "block-party"
DOG, YETI, RACCOON, SHARK, ROOSTER, WOLF = 16, 11, 19, 28, 3, 23
ME = "nitro_fang"
GANG = [f"{DOG} axe", f"{YETI} pan", f"{RACCOON} micdrop"]


def tale(id, floor, beat, bag, warm=8, seconds=10, **k):
    pit.shot(id, **{**dict(floor=floor, beat=beat, play=-1, walker="story", bag=bag, warm=warm, seconds=seconds, fov=70, shake=0, friends=GANG), **k})
    pit.SHOTS[id]["style"] = ME


# ---- first look around: the rooms as the test player plays them
SIDE = dict(cam="me", who="*", eye=[1.1, 2.3, -3.0], to=[0, 1.2, 3.0], fov=62)
for name, floor, beat, bag, warm in (("conga", L8, 9, ["gun:mp5"], 9), ("jam", L8, 5, ["gun:mp5"], 8), ("troll", L7, 0, ["bow"], 9), ("table", L7, 5, ["axe"], 8), ("ride", L7, 7, ["bow"], 10), ("hoard", L7, 9, ["bow"], 9),
                                     ("head", L0, 9, ["gun:mp5"], 8), ("tape", L4, 1, ["gun:mp5"], 9), ("ball", L4, 4, ["gun:mp5"], 9), ("jelly", L4, 6, ["gun:mp5"], 8), ("walter", L4, 8, ["gun:mp5"], 8), ("bar", L5, 3, ["gun:vec"], 8), ("nova", L5, 9, ["gun:vec"], 9),
                                     ("street", L6, 3, ["shovel"], 9), ("mall", L6, 5, ["shovel"], 8), ("encore", L6, 9, ["axe"], 9), ("mama", F1, 13, ["axe"], 7), ("cook", F2, 9, ["pan"], 8), ("squid", F2, 7, ["pan"], 8)):
    tale("t-" + name, floor, beat, bag, warm)
    tale("u-" + name, floor, beat, bag, warm, **SIDE)

# ---- second round: set up by hand. I stand and look at the foe; the friends keep their places
def scene(id, floor, beat, me, look, bag, friends, cues=(), warm=2.5, seconds=3, play=0.0, **k):
    pit.shot(id, **{**dict(floor=floor, beat=beat, me=me, walker="stand", look=look, bag=bag, friends=list(friends), cues=list(cues), warm=warm, seconds=seconds, play=play, fov=66, shake=0, most=6), **k})
    pit.SHOTS[id]["style"] = ME


# the jar of jam at the crossroads, three friends round it
JAM = dict(floor=L8, beat=5, look="trafficjam", cues=["0.1 spawn trafficjam 0,11.05,266 180 0 50", "0.4 still trafficjam", "r0.0 act trafficjam taunt 1", "r1.6 act trafficjam honk 1", "r3.0 act trafficjam tell 1"], seconds=4.5)
scene("a-jam-fp", me="-0.6,11.1,256.2", bag=["axe"], friends=[f"{DOG} axe -5.0,11.05,261.2 .5", f"{YETI} pan 4.4,11.05,260.6 .5", f"{RACCOON} micdrop -2.3,11.05,259.6 .5"], **JAM)
scene("a-jam-out", me="1.4,11.1,259.8", bag=["axe"], friends=[f"{DOG} axe -4.4,11.05,261.0 .5", f"{YETI} pan 4.6,11.05,261.4 .5", f"{RACCOON} micdrop -1.8,11.05,259.4 .5"], cam="room", eye=[-3.4, 12.4, 254.6], to=[.4, 13.0, 266], **JAM)
# KING CONGA over the roofs
KING = dict(floor=L8, beat=9, look="kingconga", cues=["0.1 spawn kingconga king1 180 0 50", "0.4 still kingconga", "r0.0 act kingconga taunt 1", "r1.6 act kingconga tellb 1", "r3.0 act kingconga reach 1"], seconds=4.5)
scene("a-king-fp", me="49,11,322.0", bag=["axe"], friends=[f"{DOG} axe 45.2,11,327.0 .5", f"{YETI} pan 52.6,11,326.6 .5", f"{RACCOON} micdrop 47.4,11,329.0 .5"], **KING)
scene("a-king-out", me="50.6,11,326.8", bag=["axe"], friends=[f"{DOG} axe 45.4,11,327.4 .5", f"{YETI} pan 53.2,11,327.0 .5", f"{RACCOON} micdrop 47.8,11,328.6 .5"], cam="room", eye=[47.2, 12.6, 320.0], to=[49, 19, 361], **KING)
# HOARD ROCK on his gold: the story wakes him, then I stand still
BOSS = dict(floor=L7, beat=9, look="hoardrock", play=-1, warm=17, seconds=6)
scene("a-hoard-fp", me="11.4,-12,379.0", bag=["chainguitar"], friends=[f"{DOG} axe 7.4,-16.9,396.0 .6", f"{YETI} shovel 16.8,-16.9,396.4 .6"], cues=["0.1 walk story", "13.0 place 12,-16.9,391.5 0", "13.1 walk stand", "r1.0 act hoardrock tell_breath 1", "r3.5 act hoardrock taunt 1"], **BOSS)
scene("a-hoard-axe", me="11.4,-12,379.0", bag=["axe"], friends=[f"{DOG} axe 7.4,-16.9,396.0 .6", f"{YETI} shovel 16.8,-16.9,396.4 .6"], cues=["0.1 walk story", "13.0 place 12,-16.9,391.5 0", "13.1 walk stand", "r0.5 act hoardrock taunt 1", "r2.5 act hoardrock tell_bite 1", "r4.2 act hoardrock tell_breath 1"], **BOSS)
# the dragon one rides, from ahead and from beside, all four in the saddle
RIDE = dict(floor=L7, beat=7, play=-1, walker="story", warm=11, seconds=8, bag=["bow"], friends=[f"{DOG} fists", f"{YETI} fists", f"{RACCOON} fists"], me="13.0,-12,276", look="")
scene("a-ride-front", cam="me", who="", size=False, solid=False, eye=[3.6, 2.4, 8.0], to=[0, .4, -.5], fov=60, **RIDE)
scene("a-ride-side", cam="me", who="", size=False, solid=False, eye=[-6.0, 3.0, 3.0], to=[0, .4, 1.5], fov=64, **RIDE)
scene("a-ride-back", cam="me", who="", size=False, solid=False, eye=[2.6, 3.4, -6.5], to=[0, .6, 6], fov=70, **RIDE)
# the bar in space: a cocktail on roller skates against a frying pan
BAR = dict(floor=L5, beat=3, look="cosmonaught", seconds=4)
scene("a-bar-fp", me="-7.0,0,96.0", bag=["pan"], friends=[f"{DOG} brolly -9.8,0,99.4 .5", f"{RACCOON} pan -4.0,0,99.8 .5"], cues=["0.1 spawn cosmonaught -7.2,0,98.4 180 0 50", "0.2 spawn cosmonaught -10.6,0,102.4 160 1 50", "0.3 spawn cosmonaught -4.2,0,103 200 2 50", "0.6 still cosmonaught", "r0.2 act cosmonaught laugh 1", "r1.8 act cosmonaught taunt 1", "r2.2 strike side"], **BAR)
# the round table: a record that turns, knights who fly off
TABLE = dict(floor=L7, beat=5, look="knight_a", seconds=4)
scene("a-table-fp", me="12.0,-12,231.6", bag=["axe"], friends=[f"{DOG} axe 7.0,-12,235.0 .6", f"{YETI} shovel 17.4,-12,235.2 .6"], cues=["0.1 spawn roundtable boss 180 0 50", "0.2 spawn knight_a 12,-12,234.0 180 0 50", "0.3 spawn knight_b 9.0,-12,236.4 170 0 50", "0.4 spawn knight_c 15.2,-12,236.6 190 0 50", "0.6 still knight_a", "0.6 still knight_b", "0.6 still knight_c", "r0.2 act knight_a taunt 1", "r0.4 act knight_b taunt 1", "r0.3 act knight_c taunt 1", "r2.2 strike down"], **TABLE)

# ---- third round: friends in sight (hide: nothing), the axe at the boss, nearer to the riders
KOI, WASP, SUN, JESTER = 20, 5, 12, 14
JAM3 = dict(floor=L8, beat=5, look="trafficjam", cues=["0.1 spawn trafficjam 0,11.05,266 180 0 50", "0.4 still trafficjam", "r0.0 act trafficjam taunt 1", "r1.6 act trafficjam honk 1", "r3.0 act trafficjam tell 1"], seconds=3.6, hide="none")
scene("b-jam-1", me="-0.2,11.1,256.0", bag=["axe"], friends=[f"{WASP} pan -3.3,11.05,259.6 .3", f"{KOI} micdrop -5.4,11.05,262.6 .3", f"{SUN} brolly 2.2,11.05,260.6 .3"], **JAM3)
scene("b-jam-2", me="0.8,11.1,257.2", bag=["pan"], friends=[f"{DOG} axe -2.8,11.05,260.8 .3", f"{YETI} pan -4.9,11.05,263.4 .3", f"{WASP} axe 4.4,11.05,262.6 .3"], **JAM3)
KING3 = dict(floor=L8, beat=9, look="kingconga", cues=["0.1 spawn kingconga king1 180 0 50", "0.4 still kingconga", "r0.0 act kingconga taunt 1", "r1.6 act kingconga tellb 1"], seconds=3.0, hide="none", fov=60)
scene("b-king-1", me="49.2,11,320.2", bag=[], friends=[f"{DOG} axe 46.6,11,323.6 .3", f"{YETI} pan 51.4,11,323.4 .3", f"{WASP} axe 49.2,11,325.4 .3"], **KING3)
scene("b-king-2", me="50.4,11,320.4", bag=["axe"], friends=[f"{WASP} axe 48.4,11,323.4 .3", f"{KOI} pan 46.2,11,324.4 .3", f"{SUN} axe 50.2,11,326.0 .3"], **KING3)
BOSS3 = dict(floor=L7, beat=9, look="hoardrock", play=-1, warm=15, most=1, seconds=6, hide="none", me="11.4,-12,379.0")
AT = ["1.5 place 12,-12.4,386 0", "4.0 place 12,-16.9,391.5 0"]
scene("b-hoard-1", bag=["axe"], friends=[f"{DOG} axe 8.6,-16.9,395.0 .4", f"{YETI} shovel 15.6,-16.9,396.0 .4"], cues=AT + ["r0.5 act hoardrock tell_bite 1", "r3.4 act hoardrock tell_bite 1"], **BOSS3)
scene("b-hoard-2", bag=["chainguitar"], friends=[f"{WASP} axe 8.6,-16.9,395.0 .4", f"{DOG} shovel 15.6,-16.9,396.0 .4"], cues=AT + ["r0.5 act hoardrock tell_breath 1", "r3.4 act hoardrock tell_bite 1"], **BOSS3)
RIDE3 = dict(RIDE, seconds=6, friends=[f"{DOG} fists", f"{YETI} fists", f"{WASP} fists"])
scene("b-ride-1", cam="me", who="", size=False, solid=False, eye=[-4.6, 1.9, 4.6], to=[0, .5, -.6], fov=58, **RIDE3)
scene("b-ride-2", cam="me", who="", size=False, solid=False, eye=[-3.4, 1.4, 6.4], to=[.2, .5, 0], fov=56, **RIDE3)
scene("b-ride-3", cam="me", who="", size=False, solid=False, eye=[4.4, 2.6, 5.4], to=[-.2, .4, -.6], fov=60, **RIDE3)
BAR3 = dict(floor=L5, beat=3, look="cosmonaught", seconds=3.4, hide="none", fov=60)
scene("b-bar-1", me="-7.0,0,96.2", bag=["pan"], friends=[f"{DOG} axe -9.2,0,98.6 .3", f"{RACCOON} pan -4.6,0,99.4 .3"], cues=["0.1 spawn cosmonaught -7.2,0,98.2 180 0 50", "0.2 spawn cosmonaught -10.0,0,101.2 160 1 50", "0.3 spawn cosmonaught -4.8,0,101.8 200 2 50", "0.6 still cosmonaught", "r0.2 act cosmonaught laugh 1", "r1.6 act cosmonaught taunt 1", "r1.9 strike side .7"], **BAR3)

# ---- fifth round: HOARD ROCK awake in a scene of his own, seen from where his mouth opens; the bar with friends who are whole in the picture
BITE = dict(floor=L7, beat=9, seconds=4.6, hide="none", cues=["0.1 spawn hoardrock boss 180 0 50", "0.4 still hoardrock", "r0.0 act hoardrock taunt 1", "r1.0 act hoardrock do_bite 1", "r3.0 act hoardrock do_bite 1"])
scene("c-hoard-1", me="18,-16.9,391.5", look="15,-12.5,412", bag=["axe"], friends=[f"{WASP} axe 14.4,-16.9,396.4 .3", f"{DOG} shovel 21.8,-16.9,397.4 .3"], **BITE)
scene("c-hoard-2", me="21,-16.9,392.5", look="16,-12.5,410", bag=["axe"], friends=[f"{WASP} axe 16.4,-16.9,396.4 .3", f"{SUN} shovel 13.4,-16.9,398.6 .3"], **BITE)
scene("c-hoard-3", me="12,-16.9,391.5", look="21,-13,414", bag=["axe"], friends=[f"{WASP} axe 11.6,-16.9,397.0 .3", f"{SUN} shovel 8.6,-16.9,396.0 .3"], **BITE)
scene("c-hoard-4", me="15,-16.9,391.5", look="19,-13,412", bag=["chainguitar"], friends=[f"{WASP} axe 11.4,-16.9,396.4 .3", f"{SUN} shovel 20.4,-16.9,397.4 .3"], **BITE)
BAR5 = dict(BAR3, cues=["0.1 spawn cosmonaught -7.2,0,98.3 180 0 50", "0.2 spawn cosmonaught -10.6,0,102.8 160 1 50", "0.3 spawn cosmonaught -4.6,0,102.4 200 2 50", "0.6 still cosmonaught", "r0.2 act cosmonaught laugh 1", "r1.6 act cosmonaught taunt 1", "r1.9 strike side .7"])
scene("c-bar-1", me="-7.0,0,96.2", bag=["pan"], friends=[f"{WASP} axe -9.6,0,100.0 .3", f"{SUN} pan -5.0,0,100.4 .3"], **BAR5)
scene("c-bar-2", me="-6.6,0,96.0", bag=["pan"], friends=[f"{WASP} axe -9.0,0,99.4 .3", f"{RACCOON} pan -3.6,0,100.6 .3"], **dict(BAR5, look="-7.6,1.35,98.6"))

# KING CONGA again: the friend at the left holds the axe or the shovel, his hand closes on those
scene("c-king-1", me="50.4,11,320.4", bag=["axe"], friends=[f"{WASP} axe 48.4,11,323.4 .3", f"{KOI} axe 46.4,11,324.6 .3", f"{SUN} axe 50.2,11,326.0 .3"], **KING3)
scene("c-king-2", me="50.4,11,320.4", bag=["axe"], friends=[f"{WASP} axe 48.4,11,323.4 .3", f"{KOI} shovel 46.4,11,324.6 .3", f"{SUN} axe 50.2,11,326.0 .3"], **KING3)

# ---- sixth round: the bite again, his whole head in the picture, the friends beside him and not under his chin
BITE6 = dict(BITE, seconds=2.2, cues=["0.1 spawn hoardrock boss 180 0 50", "0.4 still hoardrock", "r0.0 act hoardrock taunt 1", "r0.7 act hoardrock do_bite 1"], friends=[f"{WASP} axe 17.6,-16.9,398.6 .3", f"{YETI} shovel 20.6,-16.9,400.6 .3"])
scene("d-hoard-1", me="15.5,-16.9,389.5", look="10.5,-10.8,411", bag=["chainguitar"], **dict(BITE6, fov=68))
scene("d-hoard-2", me="15,-16.9,391.5", look="9.5,-10.4,412", bag=["chainguitar"], **dict(BITE6, fov=74))
scene("d-hoard-3", me="14.4,-16.9,389.3", look="13,-10.8,411", bag=["axe"], **dict(BITE6, fov=70))
# the friends' shovel hangs upside down in the hand, so nobody holds one in the final pictures
scene("e-hoard", me="15,-16.9,391.5", look="9.5,-10.4,412", bag=["chainguitar"], **dict(BITE6, fov=74, friends=[f"{WASP} axe 17.6,-16.9,398.6 .3", f"{YETI} axe 20.6,-16.9,400.6 .3"]))

# ---- wings and arenas (FILM=Run). No guns in a race
sys.path.insert(0, HERE)
old = load("../speed-trailer/shots.py", "oldshots"); FLIGHTS, CLAD, GUNS = old.FLIGHTS, old.CLAD, old.GUNS
NEAR = [9, -3.4, .4, 15, 3.2, 1.2, 22, -1.0, 2.0, 6, 5.4, -.6, 31, 1.2, .4]
for n, course, s, side in (("r-jar", "star-jar", 640, -1.4), ("r-flowers", "star-jar", 3300, 1.2), ("r-tanks", "ceasefire", 90, -1.6), ("r-boots", "ceasefire", 2310, 1.4), ("r-dam", "windfall", 770, 1.4), ("r-cows", "windfall", 1860, -1.4), ("r-tape", "tape-deck", 700, 1.3)):
    fly.race(n, course, s, style=ME, glider=7, eye=[side, .9, -4.4], fov=64, rivals=NEAR, seconds=5)
    fly.race(n + "-fp", course, s, style=ME, glider=7, cam="fp", fov=76, rivals=NEAR, seconds=5)
for m in ("screamline", "relay", "cloudweir", "last-berth", "amp-sky", "lullaby"):
    path, speed = FLIGHTS[m]
    fly.shot("m-" + m + "-fp", place="match:" + m, warm=5, seconds=6, body="path", path=path, speed=speed * .7, cam="fp", fov=74, fire=True, aim="enemy", weapon=GUNS[m], style=ME, glider=7)
    fly.shot("m-" + m + "-bot", place="match:" + m, warm=3, seconds=6, body="stand", cam="bot", fov=56, eye=[1.1, .5, 3.6], ahead=-2.5, space="level")

# ---- fourth round, at final size: an enemy close by in the arena. "near" puts me beside the nearest one again and again
OFF = ["3.0 -1.2 -3.4", "-3.2 -1.2 -3.0", "3.6 -1.2 2.4", "-2.6 -1.2 3.8", "0.8 -1.2 -4.2", "4.2 -1.2 0.6"]
for m, gun, far in (("amp-sky", "p90", 14), ("relay", "mk18", 14), ("lullaby", "vec", 12), ("screamline", "uzis", 12)):
    fly.shot("g-" + m, place="match:" + m, warm=4, seconds=9, body="stand", glide=False, cam="fp", fov=70, fire=True, aim="enemy", weapon=gun, burst=.5, rest=.35, style=ME, glider=7, events=";".join(f"{i * 1.5:.1f} near enemy {o}" for i, o in enumerate(OFF)))
# the night's crowd with blades, running at me (seeds from the film of 0.3.0)
for m, seed, gun, far in (("amp-sky", 10, "p90", 13), ("hot-wax", 17, "p90", 9)):
    fly.shot("n-" + m, place="night:" + m, seed=seed, volume=6, body="stand", glide=False, weapon=gun, aim="enemy", fire=True, style=ME, seconds=6, warm=17, fresh=False, cam="fp", fov=70, burst=.5, rest=.35, hide="Pedal in your hand",
             events=";".join(f"{-14 + i} slay" for i in range(8)) + f";-1 meet {far}")
for n, gun in (("mk18", "mk18"), ("uzis", "uzis")):
    fly.shot("o-" + n, place="night:amp-sky", seed=10, volume=6, body="stand", glide=False, weapon=gun, aim="enemy", fire=True, style=ME, seconds=2.6, warm=17, fresh=False, cam="fp", fov=70, burst=.5, rest=.35, hide="Pedal in your hand",
             events=";".join(f"{-14 + i} slay" for i in range(8)) + ";-1 meet 13")
# 0.5.5: a race has blades and pedals, no guns; a white marker turns in the next ring. One rival flies close beside me
SIDE_BY = [5.5, -2.6, .2, 13, 3.4, 1.0, 22, -1.0, 2.0, 8, 5.4, -.8, 31, 1.2, .4]
OTHER = [6.0, 2.9, .3, 12, -3.6, 1.2, 22, 1.4, 1.8, 30, -1.2, .4, 40, 2, 1]
fly.race("x-cows", "windfall", 1860, style=ME, glider=7, cam="fp", fov=76, rivals=SIDE_BY, seconds=5)
fly.race("x-cows-2", "windfall", 1860, style=ME, glider=7, cam="fp", fov=76, rivals=NEAR, seconds=5)
fly.race("x-tanks", "ceasefire", 90, style=ME, glider=7, cam="fp", fov=76, rivals=OTHER, seconds=5)
fly.race("x-boots", "ceasefire", 2310, style=ME, glider=7, cam="fp", fov=76, rivals=SIDE_BY, seconds=4)
# the race's blade in the hand, and a cut at whoever flies beside me ("slash" is the film camera's, 0.5.5)
CUT = "-0.9 weapon katana; -0.4 weapon katana; 0.5 slash side near; 1.7 slash back near; 2.9 slash side near; 4.1 slash back near"
LEFT = [6, -2.5, .1, 12, 2.6, .5, 19, -2.2, .6, 28, 2.0, .3, 36, -1.5, .8]
RIGHT = [6, 2.4, .1, 12, -2.6, .5, 19, 2.2, .6, 28, -2.0, .3, 36, 1.5, .8]
for n, course, at, who in (("y-cows-l", "windfall", 1860, LEFT), ("y-cows-r", "windfall", 1860, RIGHT), ("y-tanks", "ceasefire", 90, LEFT), ("y-jar", "star-jar", 3300, LEFT), ("y-boots", "ceasefire", 2310, RIGHT)):
    fly.race(n, course, at, style=ME, glider=7, cam="fp", fov=76, rivals=who, cruise=56, seconds=5, events=CUT)

# 0.5.5, the arena again: whoever comes is large and in motion, both hands visible or the left one down, the look level (the stage behind him, not the floor)
SWEEP = ";".join(f"{-14 + i} slay" for i in range(8))
CUTS = ";".join(f"{.3 + i * 1.0:.1f} slash {('side', 'back')[i % 2]}" for i in range(5))
LOW = [-.55, -.75, .05, .19, -.17, .44]
def crowd(id, m, seed, gun, far, **k):
    fly.shot(id, **{**dict(place="night:" + m, seed=seed, volume=6, body="stand", glide=False, weapon=gun, aim="enemy", fire=gun != "katana", style=ME, seconds=5, warm=17, fresh=False, cam="fp", fov=72, burst=.4, rest=.5, hide="Pedal in your hand",
                           events=f"{SWEEP};-1 meet {far}" + (";" + CUTS if gun == "katana" else "")), **k})
crowd("q-swarm-k", "amp-sky", 10, "katana", 8, aim="way", hands=LOW)       # swords against my sword
crowd("q-swarm-u", "amp-sky", 10, "uzis", 9)
crowd("q-fly-u", "amp-sky", 8, "uzis", 11)                             # LOOK UP: they come on kites
crowd("q-ride-u", "amp-sky", 7, "uzis", 11)                            # and on hoverbikes
crowd("q-wax-k", "hot-wax", 17, "katana", 7, aim="way", hands=LOW)
# in a match: behind and below whoever flies nearest, a new place every 0.8 s
BELOW = ["1.4 -2.4 -3.2", "-1.6 -2.2 -3.0", "2.6 -1.2 -2.4", "-2.8 -2.6 1.8", "1.8 -1.2 2.8", "-1.2 -3.0 3.4", "3.2 -2.0 0.8"]
fly.shot("q-match-u", place="match:amp-sky", warm=6, seconds=5.6, body="stand", glide=False, cam="fp", fov=72, fire=True, aim="enemy", weapon="uzis", burst=.4, rest=.4, style=ME, glider=7, events=";".join(f"{i * .8:.1f} near enemy {o}" for i, o in enumerate(BELOW)))
fly.shot("q-chase-u", place="match:amp-sky", warm=6, seconds=5, body="fly", speed=24, cam="fp", fov=74, fire=True, aim="enemy", weapon="uzis", burst=.4, rest=.4, style=ME, glider=7, events="-0.4 near enemy 2 0.4 -7; 2.4 near enemy -2 0.2 7")

# takes of the best one (the night's crowd never comes the same way twice): two guns, the look straight ahead, short bursts
for i, (seed, far, at) in enumerate(((10, 8, "way"), (17, 8, "way"), (18, 7, "way"), (21, 8, "way"), (4, 9, "way"), (34, 8, "way"), (10, 7, "enemy"), (17, 8, "enemy"))):
    crowd(f"z-{i + 1}", "amp-sky", seed, "uzis", far, aim=at, fov=74, burst=.12, rest=.7, seconds=4.5)

# the two recipes that gave the best pictures, more takes, without the ammunition tags on the guns
for i, (seed, far, at) in enumerate(((10, 7, "enemy"), (10, 8, "way"), (10, 7, "enemy"), (17, 7, "enemy"), (10, 8, "way"), (34, 7, "enemy"), (10, 7, "enemy"), (4, 7, "enemy"))):
    crowd(f"arena-{i + 1}", "amp-sky", seed, "uzis", far, aim=at, fov=74, fire=False, seconds=4.5, hide="Pedal in your hand,ammo panel")

if __name__ == "__main__":
    import fnmatch
    both = {**pit.SHOTS, **fly.SHOTS}
    ids = [i for n in sys.argv[2:] for i in ([n] if n in both else fnmatch.filter(both, n))]
    assert ids, "no such shot"
    for i in ids: both[i]["skip"] = int(os.environ.get("SKIP", 1))          # the film itself only draws the pictures that are saved
    json.dump(dict(shots=[both[i] for i in ids]), open(sys.argv[1], "w"), indent=1)
    print(len(ids), "shots:", " ".join(ids))
