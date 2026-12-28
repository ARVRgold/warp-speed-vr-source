#!/usr/bin/env python3
"""The shot list of the film about THE PIT, as data. render.sh turns the ids it is given into the JSON that V040TrailerPit.cs reads.

  python3 shots.py <out.json> <id>... | all | prefix*        python3 shots.py --list

floor   lost-and-found | death-by-catering | dead-air | after-party      beat   which room of its story (0 = the first)      level 0..3
play    seconds the story runs before it stands still; 0: only the room, my own foes; -1: the story goes on
me      where you stand: "x,y,z" on the floor plan, a mark ("foe1"), a mark of another room ("03/foe1"), each with "+x,y,z" behind it
walker  fight | stand (looks at `look`, hands: palms / guard / low / "") | story (plays the room) | go:<place>        bag, prefer: what it carries
cues    "2.5 spawn oddsock foe1 180 2 1": seconds after the room was set up, foe, place, yaw (- the mark's, me: at you), look, health; "r1.2 ...": after the film began
wait    the film begins when: near:<kind>:<m>  act:<kind>:<clip begins with>  is:<kind>:<mood>  alive:<n>  sec:<s>   (after `warm`, at most `most` seconds more)
cam     fp | me (beside you, toward `who`) | foe (in front of `who`, in the frame foe -> you) | duel (beside you both) | room (its own way on the floor plan: eye -> to, or `track`)
        eye, to: right, up, forward; size: times the height of the foe (foe) or the distance between you (duel)
friends "36 axe foe2 1.5": outfit 35 roadie 36 sous shark 37 lost property 38 encore widow, what it carries, where, how far it may go
"""
import fnmatch, json, os, sys

DEFAULT = dict(id="", floor="", me="", walker="fight", look="", prefer="", wait="", hide="", style="", hands="", bag=[""], cues=[""], friends=[""], beat=-1, level=1, seed=7, skip=1,
               play=0.0, warm=1.0, most=14.0, seconds=4.0, slow=1.0, heal=True, keep=False, hud=False, clad=False,
               cam="fp", who="", track="", ease="smooth", fov=72.0, fovTo=0.0, follow=8.0, turn=4.0, shake=.3, tilt=0.0, roll=0.0, size=True, solid=True, eye=[], to=[])
SHOTS = {}
F1, F2, F3 = "lost-and-found", "death-by-catering", "dead-air"
HERO = "lost_property"
TALL = dict(baggageclaim=1.2, binbelly=1.35, bouncer=3.0, boxershorts=1.75, boybanned=1.9, brollybat=1.0, bside=1.6, calamari=2.0, cartblanche=1.45, cease=2.7, coatcheck=2.4, coldsnap=2.8, colonelkernel=1.85, copycat=1.22,
            cordonbleugh=8.0, desist=2.7, discjockey=1.5, ghostwriter=2.1, groupie=1.84, hotdog=.66, hothead=1.32, hush=3.2, icescream=1.6, jackrat=.6, kernel=.46, klepto=.74, knifeblock=1.0, levels=2.35, loanshark=1.7, lockjaw=2.0,
            mamahoard=4.6, moptop=1.7, mrtick=2.25, nigiri=1.12, oddsock=.5, pinch=1.9, popper=.86, popstar=1.0, silverservice=1.55, sircuddles=2.95, smoothie=2.3, spindoctor=.94, staplegator=.66, stompers=1.45, subwoofer=1.6,
            sucker=2.2, sunnyside=.32, talkinghead=1.1, tapeworm=1.02, wobble=2.0, wokstar=2.6, yesman=1.95)


# your own chest is in the way when you look down (a headset leans, this camera does not): eyes show gloves and sleeves only; a foe's close-up shows nobody but the foe
BODY = "ammo panel,Jacket,ChestPlate,LThigh,LShin,LBoot,RThigh,RShin,RBoot,Belt"
NOBODY = "R23 appearance,R23 selected player skin,R23 VR player,R23 hands-weapons content"


def shot(id, **k):
    if k.get("cam", "fp") == "fp" and "hide" not in k:
        k["hide"] = BODY
    bad = set(k) - set(DEFAULT)
    assert not bad, (id, bad)
    assert id not in SHOTS, id
    d = dict(DEFAULT, id=id, style=HERO)
    for key, v in k.items():
        if isinstance(DEFAULT[key], list):
            v = [x for x in v] if DEFAULT[key] == [""] else [float(x) for x in v]
        else:
            v = type(DEFAULT[key])(v)
        d[key] = v
    for key in ("bag", "cues", "friends"):
        d[key] = [x for x in d[key] if x]
    if any(b.startswith("gun:") or b in ("shirtgun", "records", "cleaver", "theremin") for b in d["bag"]) and d["cam"] != "room":  # a foe that falls before it is near is no picture
        d["cues"] = [c + " 2.5" if " spawn " in c and len(c.split()) == 6 and c.split()[2] not in ("oddsock", "popstar", "kernel") else c for c in d["cues"]]
    SHOTS[id] = d


def face(kind, side=.5, far=1.0, up=.62, fov=50):
    """In front of a foe, a little beside your line, so that it looks past the lens at you."""
    h = TALL[kind]
    d = max(.95, 1.15 * h) * far
    return dict(cam="foe", who=kind, size=False, eye=[side * d, up * h + .12, .85 * d, side * d * .8, up * h + .05, .7 * d], to=[0, .56 * h, 0], fov=fov, follow=7, turn=3, hide=NOBODY)


def trio(id, foe, near=3.2, side=1, only="fxd", face_wait=None, fp={}, close={}, duel={}, **k):
    """One foe three times: with your eyes, its face, and both of you from the side."""
    if "f" in only:
        shot(id + "-fp", **{**dict(k, cam="fp", who=foe, wait=f"near:{foe}:{near}", seconds=5), **fp})
    if "x" in only:
        still = {} if k.get("play") else dict(walker="stand", look=foe, hands="low", bag=[])
        shot(id + "-face", **{**dict(k, **face(foe, .5 * side)), **still, "wait": face_wait or f"act:{foe}:tell", "seconds": 4, **close})
    if "d" in only:
        h = TALL[foe]
        shot(id + "-duel", **{**dict(k, cam="duel", who=foe, wait=f"near:{foe}:{near}", seconds=4, size=False, eye=[side * (1.7 + .7 * h), .35 + .15 * h, -1.3 - .2 * h, side * (1.6 + .6 * h), .25 + .12 * h, -.9 - .2 * h], to=[0, .1, .1], fov=58, follow=6, turn=2.5), **duel})


# ------------------------------------------------------------------ floor 1, LOST AND FOUND
A = dict(floor=F1)
shot("l-fall", **A, beat=0, walker="stand", look="foe5+0,1,0", hands="low", warm=1.5, seconds=6, cam="room", eye=[.6, 8.4, -1.6, 1.0, 5.6, -2.0, 1.5, 3.4, -1.9], track="me", fov=60, fovTo=52, cues=["0.2 spawn oddsock foe5 - 1"])
shot("l-hands", **A, beat=0, walker="stand", look="foe5+0,.9,0", hands="palms", warm=2.0, seconds=6, cues=["0.2 spawn oddsock foe5 - 1", "r3.4 hands guard"], fov=74)
shot("l-first-fp", **A, beat=0, me="foe5+0,0.05,-2.3", walker="stand", look="oddsock", hands="palms", warm=1.4, seconds=6, cues=["0.2 spawn oddsock foe5 - 1", "r1.2 hands guard", "r1.9 walk fight"])
shot("l-first-duel", **A, beat=0, me="foe5+0,0.05,-2.0", walker="stand", look="oddsock", hands="guard", warm=1.4, seconds=6, cues=["0.2 spawn oddsock foe5 - 1", "r1.0 walk fight"], cam="duel", who="oddsock", size=False, eye=[2.5, -.25, -.2, 2.1, -.3, .1], to=[0, .12, 0], fov=54)
shot("l-first-face", **A, beat=0, me="foe5+0,0.05,-2.0", walker="stand", look="oddsock", hands="guard", warm=1.4, seconds=5, cues=["0.2 spawn oddsock foe5 - 1", "r1.6 walk fight"], **face("oddsock", .35, .9, .7))
trio("l-sock", "oddsock", 1.8, **A, beat=0, me="start1", cues=["0.1 spawn oddsock foe1 me 0", "0.1 spawn oddsock foe2 me 2", "0.3 spawn oddsock foe4 me 3", "1.5 spawn oddsock foe5 me 4", "3 spawn oddsock foe3 me 1"], warm=.5)
shot("l-dryer-fp", **A, beat=1, play=-1, walker="story", bag=["brolly"], warm=3, wait="alive:2", most=30, seconds=6)
shot("l-dryer-room", **A, beat=1, play=-1, walker="story", bag=["brolly"], warm=3, wait="alive:2", most=30, seconds=6, cam="me", who="*", eye=[.55, 1.9, -1.6, .5, 1.75, -1.3], to=[0, 1.0, 2.5], fov=70)
trio("l-bin", "binbelly", 2.6, **A, beat=2, me="foe6", bag=["brolly"], cues=["0.1 spawn binbelly foe5 me 0", "0.6 spawn binbelly foe4 me 1", "4 spawn oddsock foe5 me 3"])
trio("l-bat", "brollybat", 4, **A, beat=3, play=-1, walker="story", bag=["pan"], me="29,0.6,24", face_wait="act:brollybat:tell", warm=5, most=25)
shot("l-bat-low", **A, beat=3, play=-1, walker="story", bag=["pan"], me="29,0.6,24", warm=6, seconds=6, cam="room", eye=[26.2, 1.1, 21.6, 26.8, 1.3, 21.0], track="mid", fov=74)
trio("l-lock", "lockjaw", 3.4, **A, beat=4, me="29.3,0.6,13.4", bag=["gun:px4"], face_wait="act:lockjaw:tell", cues=["0.1 spawn lockjaw locker2 - 0"], most=8)
trio("l-klepto", "klepto", 4.5, **A, beat=5, me="50.5,0.6,3.0", bag=["gun:px4"], cues=["0.1 spawn klepto high1 me 0", "0.4 spawn klepto high2 me 1", "3 spawn klepto high4 me 2"])
trio("l-shorts", "boxershorts", 2.3, **A, beat=5, me="51.5,0.6,3.0", cues=["0.1 spawn boxershorts foe1 me 0"])
trio("l-bull", "cartblanche", 9, **A, beat=6, me="50.5,-0.7,-30", bag=["gun:px4"], cues=["0.1 spawn cartblanche cart1 0 0"], face_wait="act:cartblanche:tell", fp=dict(wait="act:cartblanche:tell"), duel=dict(wait="act:cartblanche:tell"))
trio("l-coat", "coatcheck", 6, **A, beat=6, me="50.8,-0.9,-37.5", bag=["gun:px4"], cues=["0.1 spawn coatcheck coatcheck me 0"])
trio("l-stomp", "stompers", 4, **A, beat=7, me="38,-0.9,-41.2", bag=["gun:m1014"], cues=["0.1 spawn stompers foe8 me 0"])
trio("l-mop", "moptop", 3.2, **A, beat=7, me="38,-0.9,-41.2", bag=["gun:m1014"], cues=["0.1 spawn moptop foe8 me 0"])
trio("l-pop", "popstar", 4, **A, beat=7, me="38,-0.9,-41.2", bag=["gun:m1014"], cues=["0.1 spawn popstar high2 me 0", "0.4 spawn popstar 34,1.5,-39 me 0", "0.8 spawn popstar 34,2,-44 me 0"])
trio("l-bear", "sircuddles", 4.5, **A, beat=8, me="17.4,-0.9,-38.6", bag=["gun:m1014"], cues=["0.1 spawn sircuddles 11.5,-1.2,-38 me 0"], warm=.8)
trio("l-rat", "jackrat", 6, **A, beat=9, me="-8,-0.9,-35.5", bag=["gun:m1014"], cues=["0.1 spawn jackrat foe3 90 1", "0.1 spawn jackrat foe4 90 1"], only="fx")
shot("l-worm-fp", **A, beat=10, play=-1, walker="story", bag=["gun:m1014"], me="-34,-0.9,-35.5", warm=5, seconds=6, wait="near:baggageclaim:9")
shot("l-worm-room", **A, beat=10, play=-1, walker="story", bag=["gun:m1014"], me="-34,-0.9,-35.5", warm=5, seconds=6, cam="room", eye=[-46.5, 1.0, -26.5, -44.5, 1.8, -27.0], track="baggageclaim", fov=62)
shot("l-worm-face", **A, beat=10, play=-1, walker="story", bag=["gun:m1014"], me="-34,-0.9,-35.5", warm=5, seconds=5, **face("baggageclaim", .8, 1.5))
shot("l-mosh-fp", **A, beat=11, play=-1, walker="fight", bag=["axe"], me="-36.5,-0.9,-14", warm=5, wait="alive:7", most=20, seconds=7)
shot("l-mosh-me", **A, beat=11, play=-1, walker="fight", bag=["axe"], me="-36.5,-0.9,-14", warm=5, wait="alive:7", most=20, seconds=7, cam="me", who="*", eye=[.7, 2.2, -2.3, .4, 1.9, -1.9], to=[0, .9, 2.2], fov=68)
shot("l-mosh-top", **A, beat=11, play=-1, walker="fight", bag=["axe"], me="-36.5,-0.9,-14", warm=5, wait="alive:7", most=20, seconds=7, cam="room", eye=[-37.6, 2.7, -18.5, -35.4, 2.8, -10.0], track="me", fov=66)
trio("l-bside", "bside", 4, **A, beat=11, me="-36.5,-0.9,-13", bag=["axe"], cues=["0.1 spawn bside bside me 0"])
trio("l-suck", "sucker", 5, **A, beat=12, me="-34.5,-0.9,15.5", bag=["gun:m1014"], cues=["0.1 spawn sucker sucker me 0", "1 spawn popstar vent1 me 0", "2.5 spawn popstar vent2 me 0"])
trio("l-mama", "mamahoard", 11, **A, beat=13, play=-1, walker="story", bag=["gun:m1014", "axe"], warm=5, close=dict(eye=[2.6, 1.6, 6.2, 2.0, 1.9, 5.0], to=[0, 2.4, 0], fov=58, face_wait=None) if False else {}, duel=dict(eye=[8.0, 1.8, -2.5, 7.0, 1.5, -2.0], to=[0, 1.2, 1.5], fov=62))
shot("l-mama-room", **A, beat=13, play=-1, walker="story", bag=["gun:m1014", "axe"], warm=6, seconds=6, cam="room", eye=[-23.5, -2.2, 36.5, -22.5, -1.4, 38.5], track="mamahoard", fov=66)

# ------------------------------------------------------------------ floor 2, DEATH BY CATERING
B = dict(floor=F2)
trio("c-egg", "sunnyside", 2.4, **B, beat=0, me="0,0,-1", bag=["pan"], cues=["0.1 spawn sunnyside stove2 me 0", "0.7 spawn sunnyside stove4 me 0", "1.6 spawn sunnyside foe2 me 0"], face_wait="act:sunnyside:tell", fp=dict(wait="act:sunnyside:tell"), duel=dict(wait="act:sunnyside:tell"))
trio("c-toast", "popper", 5, **B, beat=1, me="0,-0.8,12.2", bag=["pan"], cues=["0.1 spawn popper hatch2 - 1", "0.6 spawn popper hatch4 - 1"], only="fx", most=6)
trio("c-knife", "knifeblock", 6, **B, beat=2, me="0,-0.8,34.5", bag=["cleaver"], cues=["0.1 spawn knifeblock 0.6,-0.8,40.5 me 0"])
trio("c-dog", "hotdog", 2.4, **B, beat=3, me="20,-0.8,40", bag=["pan"], cues=["0.1 spawn hotdog 24,-0.8,39.3 me 0", "0.4 spawn hotdog 25,-0.8,40.6 me 0"])
trio("c-cone", "icescream", 4, **B, beat=3, me="20,-0.8,40", bag=["cleaver"], cues=["0.1 spawn icescream 24.5,-0.8,40 me 0"])
trio("c-cold", "coldsnap", 5, **B, beat=4, me="39,-0.8,39", bag=["gun:uzis"], cues=["0.1 spawn coldsnap 45,-0.8,42.2 me 0"])
trio("c-sushi", "nigiri", 2.6, **B, beat=5, me="41,-0.8,15", bag=["gun:katana"], cues=["0.1 spawn nigiri 40.6,-0.8,10 me 0", "0.8 spawn nigiri 41.6,-0.8,8.6 me 1"])
trio("c-wok", "wokstar", 3.6, **B, beat=6, me="41,-0.8,-16.5", bag=["gun:katana"], cues=["0.1 spawn wokstar boss me 0"])
trio("c-squid", "calamari", 9, **B, beat=7, play=-1, me="26,-0.8,-18.5", walker="story", bag=["gun:pump12"], warm=6, most=20, fp=dict(seconds=7))
D = dict(B, beat=8, me="5.5,-0.8,-20", bag=["gun:mp5"])
trio("c-silver", "silverservice", 4, **D, cues=["0.1 spawn silverservice foe8 me 0"])
trio("c-disc", "discjockey", 5, **D, cues=["0.1 spawn discjockey foe9 me 0"])
trio("c-colonel", "colonelkernel", 6, **D, cues=["0.1 spawn colonelkernel -3,-0.8,-20 me 0"])
trio("c-pinch", "pinch", 4, **D, cues=["0.1 spawn pinch -2,-0.8,-20 me 0"])
trio("c-corn", "kernel", 2.5, **B, beat=9, play=-1, walker="story", bag=["pan", "hotsauce"], warm=4, most=30, only="fx")
trio("c-hot", "hothead", 4, **B, beat=10, me="-34.5,-0.4,-20", bag=["cleaver"], cues=["0.1 spawn hothead -39.5,-0.4,-19.4 me 0"])
trio("c-wobble", "wobble", 3.4, **B, beat=10, me="-34.5,-0.4,-20", bag=["pan"], cues=["0.1 spawn wobble -39.5,-0.4,-20.4 me 0"])
trio("c-smooth", "smoothie", 4.5, **B, beat=11, me="-58,-0.4,-20", bag=["cleaver"], cues=["0.1 spawn smoothie -64,-0.4,-20.6 me 0"])
shot("c-chef-fp", **B, beat=12, play=-1, walker="story", bag=["axe", "gun:mp5"], warm=8, seconds=8, fov=80)
shot("c-chef-face", **B, beat=12, play=-1, walker="story", bag=["axe", "gun:mp5"], warm=8, seconds=6, cam="foe", who="cordonbleugh", size=False, eye=[3.2, 2.2, 9.5, 2.4, 2.8, 8.0], to=[0, 4.6, 0], fov=66)
shot("c-chef-room", **B, beat=12, play=-1, walker="story", bag=["axe", "gun:mp5"], warm=9, seconds=7, cam="room", eye=[-52.5, 1.2, -7.5, -53.5, 2.4, -6.0], to=[-61.5, 3.6, 3.0], fov=74)
shot("c-chef-top", **B, beat=12, play=-1, walker="story", bag=["axe", "gun:mp5"], warm=9, seconds=7, cam="room", eye=[-50.5, 9.5, -6.5, -56.0, 10.5, -8.5], to=[-61, .5, 2.0], fov=70)

# ------------------------------------------------------------------ floor 3, DEAD AIR
MATES3 = ["35 gun:mp5 ~-2.0,0,2.6 0 shoot foe"]
E = dict(floor=F3)
trio("a-yes", "yesman", 4, **E, beat=0, me="0,0,7", bag=["records"], cues=["0.1 spawn yesman foe1 me 0", "0.5 spawn yesman foe3 me 1"])
trio("a-gator", "staplegator", 4, **E, beat=1, me="5.3,0,19", bag=["records"], cues=["0.1 spawn staplegator foe1 me 0"])
trio("a-copy", "copycat", 3.4, **E, beat=1, me="5.3,0,21", bag=["records"], cues=["0.1 spawn copycat 2.4,0,26.5 me 0"])
shot("a-dolls-fp", **E, beat=2, play=-1, walker="stand", look="29,1.2,30", hands="guard", me="19.6,0,30", bag=["records"], warm=3, seconds=8)
shot("a-dolls-room", **E, beat=2, play=-1, walker="stand", look="29,1.2,30", hands="guard", me="19.6,0,30", bag=["records"], warm=3, seconds=8, cam="room", eye=[27.6, 1.5, 30.2, 25.6, 1.6, 30.0], track="me", fov=66)
trio("a-doc", "spindoctor", 6, **E, beat=3, me="41.5,0,39", bag=["gun:vec"], cues=["0.1 spawn spindoctor 41.5,2.4,45 me 0", "0.1 spawn yesman foe1 me 2"])
shot("a-bridge-room", **E, beat=3, me="41.5,0,37", bag=["gun:vec"], cues=["0.1 spawn yesman foe1 me 0", "0.1 spawn yesman foe2 me 1", "0.1 spawn yesman foe3 me 2"], warm=1.5, seconds=6, cam="room", eye=[46.5, 2.6, 34.5, 47.0, 1.6, 39.0], track="mid", fov=62)
trio("a-head", "talkinghead", 7, **E, beat=4, me="29.5,0,56", bag=["gun:vec"], cues=["0.1 spawn talkinghead head1 me 0"])
trio("a-tape", "tapeworm", 5, **E, beat=5, me="1,0,54", bag=["theremin"], cues=["0.1 spawn tapeworm high1 me 0", "1 spawn tapeworm high3 me 0"])
trio("a-shark", "loanshark", 5, **E, beat=6, me="1,0,72.5", bag=["gun:vec"], prefer="gun:vec", friends=MATES3, cues=["0.1 spawn loanshark foe1 me 0"], face_wait="act:loanshark:tell", most=10)
BOYS = dict(**E, beat=7, play=-1, walker="story", me="18.5,0,74.5", warm=1.0, wait="alive:4", most=40)  # the band comes when somebody takes the gun in the nook
shot("a-boys-fp", **BOYS, seconds=7)
shot("a-boys-room", **BOYS, seconds=7, cam="room", eye=[20.5, .7, 71.0, 21.0, 1.0, 72.6], to=[26.4, 1.3, 74.8], fov=60)
shot("a-boys-near", **BOYS, seconds=7, cam="room", eye=[22.6, .5, 73.4, 22.4, .7, 75.4], to=[26.6, 1.2, 74.8], fov=58)
shot("a-boys-face", **BOYS, seconds=6, **{k: v for k, v in face("boybanned", .5).items() if k not in ("walker", "look", "hands", "bag", "wait")})
trio("a-tick", "mrtick", 3.4, **E, beat=8, me="50.5,0,74.5", bag=["gun:katana"], cues=["0.1 spawn mrtick 56.5,0,74.5 me 0"])
trio("a-level", "levels", 7, **E, beat=9, play=-1, walker="story", me="72.5,0,74.5", bag=["micdrop"], warm=6, only="fx")
shot("a-level-room", **E, beat=9, play=-1, walker="story", me="72.5,0,74.5", bag=["micdrop"], warm=6, seconds=6, cam="room", eye=[68.0, 2.2, 66.5, 69.0, 1.6, 68.0], to=[78.0, 1.6, 75.0], fov=66)
trio("a-dog", "subwoofer", 4.5, **E, beat=9, me="80,0,68", bag=["micdrop"], cues=["0.1 spawn subwoofer 88,0,68 me 0"])
trio("a-bounce", "bouncer", 4, **E, beat=10, me="80,0,68", bag=["micdrop"], cues=["0.1 spawn bouncer 88,0,68 me 0"])
trio("a-cease", "cease", 5, **E, beat=11, me="79.5,0,53", bag=["gun:katana"], cues=["0.1 spawn cease 77,0,48 me 0", "0.1 spawn desist 82.5,0,48 me 0"], fp=dict(seconds=7))
trio("a-desist", "desist", 5, **E, beat=11, me="79.5,0,53", bag=["gun:p90"], cues=["0.1 spawn cease 77,0,48 me 0", "0.1 spawn desist 82.5,0,48 me 0"], only="xd")
trio("a-ghost", "ghostwriter", 4, **E, beat=12, me="83.5,0,31", bag=["gun:katana"], cues=["0.1 spawn ghostwriter 83.5,0,24 me 0"])
trio("a-hush", "hush", 8, **E, beat=13, play=-1, walker="story", bag=["micdrop", "gun:katana"], warm=7, most=25, fp=dict(seconds=8))
shot("a-hush-room", **E, beat=13, play=-1, walker="story", bag=["micdrop", "gun:katana"], warm=6, seconds=7, cam="room", eye=[90.5, 1.0, 6.5, 89.5, 1.6, 4.5], track="hush", fov=64)
shot("a-sky-fp", **E, beat=14, play=-1, walker="stand", look="225,14,20", hands="guard", bag=["gun:vec", "gun:p90"], warm=9, seconds=8, fov=82)
shot("a-sky-room", **E, beat=14, play=-1, walker="stand", look="225,14,20", hands="guard", bag=["gun:vec", "gun:p90"], warm=9, seconds=8, cam="room", eye=[222.0, 1.0, -6.5, 219.5, 2.2, -5.5], to=[225, 9.5, 14.0], fov=74)
shot("a-sky-far", **E, beat=14, play=-1, walker="stand", look="225,14,20", hands="guard", bag=["gun:vec", "gun:p90"], warm=9, seconds=8, cam="room", eye=[246.0, 9.0, -9.0, 242.0, 12.0, -11.0], to=[225, 9.0, 16.0], fov=66)

# ------------------------------------------------------------------ friends: four players, back to back in the mosh pit
CREW = ["35 axe -37.2,-0.9,-13.4 .5", "36 pan -35.8,-0.9,-13.4 .5", "38 micdrop -36.5,-0.9,-12.2 .5"]
FANS = "oddsock oddsock jackrat oddsock binbelly oddsock oddsock boxershorts oddsock oddsock moptop oddsock oddsock jackrat oddsock oddsock stompers oddsock oddsock binbelly oddsock oddsock oddsock boxershorts oddsock oddsock moptop oddsock".split()
CROWD = [f"{.1 + .32 * i:.2f} spawn {k} crowd{1 + i * 3 % 7} me {i % 5 if k == 'oddsock' else 0}" for i, k in enumerate(FANS)]
P = dict(floor=F1, beat=11, bag=["brolly"], me="-36.5,-0.9,-14.6", friends=CREW, cues=CROWD, warm=2.6)
P["me"] = "-36.5,-0.9,-14.2"
shot("p-front", **P, seconds=8, cam="room", eye=[-37.0, .55, -16.3, -36.1, .5, -16.0], to=[-36.5, .4, -13.2], fov=62)
shot("p-ring", **P, seconds=8, cam="room", ease="linear", eye=[-38.0, .9, -15.6, -36.5, 1.0, -16.1, -34.9, .9, -14.6, -34.7, .9, -12.6, -35.6, .9, -10.9], to=[-36.5, .2, -13.3], fov=68)
shot("p-low", **P, seconds=8, cam="room", eye=[-35.7, -.55, -15.9, -37.2, -.5, -15.8], to=[-36.5, .5, -13.2], fov=70)
shot("p-back", **P, seconds=8, cam="room", eye=[-37.0, .5, -10.4, -36.0, .45, -10.6], to=[-36.5, .4, -13.2], fov=62)
shot("p-fp", **{**P, "hide": "R23 appearance lost_property"}, seconds=7, fov=80)
P2 = dict(floor=F1, beat=7, bag=["axe"], me="36.0,-0.9,-43.2", friends=["35 brolly 34.9,-0.9,-41.4 1.0", "36 pan 37.1,-0.9,-41.4 1.0", "38 micdrop 36.0,-0.9,-40.2 1.0"], warm=2.2,
          cues=[f"{.1 + .45 * i:.2f} spawn {k} {m} me {v}" for i, (k, m, v) in enumerate(2 * [("oddsock", "31,-0.9,-45", 0), ("oddsock", "41,-0.9,-45", 1), ("binbelly", "32,-0.9,-39", 0), ("popstar", "38,2,-46", 0), ("moptop", "41,-0.9,-39", 0), ("oddsock", "36,-0.9,-48", 2), ("oddsock", "33,-0.9,-47", 3), ("stompers", "30,-0.9,-42", 0), ("oddsock", "39,-0.9,-47", 4), ("binbelly", "42,-0.9,-42", 1), ("brollybat", "34,3,-38", 0)])])
shot("p-hall", **P2, seconds=8, cam="room", eye=[34.6, .55, -45.6, 37.4, .6, -45.4], to=[36.0, .4, -41.8], fov=60)
# the new weapons in the pit (the arena camera cannot give them)
XS = {**P2, "bag": ["shirtgun"], "friends": []}
shot("x-shirt-fp", **XS, play=-1, walker="fight", seconds=6, fov=80)
shot("x-shirt-room", **XS, play=-1, walker="fight", seconds=6, cam="room", eye=[34.6, .55, -45.6, 37.4, .6, -45.4], to=[36.0, .4, -41.8], fov=60)
XR = dict(**E, beat=0, me="0,0,7", bag=["records"], cues=["0.1 spawn yesman foe1 me 0", "0.5 spawn yesman foe3 me 1", "2.5 spawn yesman foe2 me 2"])
shot("x-rec-fp", **XR, play=-1, walker="fight", seconds=6, fov=80)
shot("p-hall-ring", **P2, seconds=8, cam="room", ease="linear", eye=[34.2, .9, -45.0, 36.6, 1.0, -45.6, 39.0, .9, -43.2, 39.0, .9, -40.4, 36.6, .9, -38.2], to=[36.0, .2, -41.8], fov=64)
shot("p-hall-top", **P2, seconds=8, cam="room", eye=[41.0, 4.6, -47.5, 36.0, 6.2, -46.0], to=[36.0, -.4, -41.8], fov=62)


if os.environ.get("FILM") == "Run":  # the other new things, for the 0.3.0 camera
    import shots_new
    SHOTS = shots_new.SHOTS


# ------------------------------------------------------------------ guns in their monster designs, with your eyes (Dec 24: about half of the fighting is done with them)
G = dict(only="f", warm=.8)
trio("s-slobber", "boxershorts", 4.5, **A, **G, beat=5, me="51.5,0.6,3.0", bag=["gun:tec9"], cues=["0.1 spawn boxershorts foe1 me 0", "1.2 spawn klepto high1 me 0"])
trio("s-dustdevil", "sircuddles", 5.5, **A, **G, beat=8, me="start1", bag=["gun:lever"], cues=["0.1 spawn sircuddles 11.8,-1.4,-40.2 me 0"])
trio("s-gator", "stompers", 5, **A, **G, beat=7, me="38,-0.9,-41.2", bag=["gun:m1014"], cues=["0.1 spawn stompers foe8 me 0", "0.6 spawn moptop foe7 me 0", "0.3 spawn popstar high2 me 0"])
trio("s-roadkill", "binbelly", 7, **A, **G, beat=10, me="-26.6,-0.9,-41.6", bag=["gun:mk18"], cues=["0.1 spawn binbelly -32.4,-0.9,-43 me 0", "0.1 spawn binbelly -33.6,-0.9,-40.6 me 0", "0.6 spawn oddsock -30.8,-0.9,-41.8 me 1"])
trio("s-mammoth", "mamahoard", 12, only="f", **A, beat=13, play=-1, walker="story", bag=["gun:m60"], warm=5, fp=dict(seconds=7))
trio("s-chrome", "mamahoard", 12, only="f", **A, beat=13, play=-1, walker="story", bag=["axe"], clad=True, warm=6, fp=dict(seconds=7))
trio("s-chromecold", "coldsnap", 6, **B, **G, beat=4, me="39,-0.8,39", bag=["gun:katana"], clad=True, cues=["0.1 spawn coldsnap 45,-0.8,42.2 me 0"])
trio("s-hornet", "knifeblock", 5, **B, **G, beat=2, me="start1", bag=["gun:mp9"], cues=["0.1 spawn knifeblock foe1 me 0", "0.4 spawn knifeblock foe2 me 0"])
trio("s-warpig", "icescream", 6, **B, **G, beat=3, me="20,-0.8,40", bag=["gun:drum12"], cues=["0.1 spawn icescream 27,-0.8,40 me 0", "0.4 spawn hotdog 25,-0.8,39.3 me 0", "0.6 spawn hotdog 26,-0.8,40.6 me 0"])
trio("s-twoimps", "coldsnap", 6, **B, **G, beat=4, me="39,-0.8,39", bag=["gun:uzis"], cues=["0.1 spawn coldsnap 45,-0.8,42.2 me 0"])
trio("s-bouncer", "calamari", 9, only="f", **B, beat=7, play=-1, me="26,-0.8,-18.5", walker="story", bag=["gun:pump12"], warm=6, most=20, fp=dict(seconds=7))
trio("s-bloodmoon", "cordonbleugh", 14, only="f", **B, beat=12, play=-1, walker="story", bag=["gun:mp5"], warm=9, most=24, fp=dict(seconds=8))
trio("s-bruiser", "yesman", 7, **E, **G, beat=3, me="41.5,0,39", bag=["gun:ump"], cues=["0.1 spawn yesman foe1 me 2", "0.3 spawn yesman foe2 me 2", "0.8 spawn spindoctor 41.5,2.4,46 me 0"])
trio("s-snakeoil", "mrtick", 6, **E, **G, beat=8, me="50.5,0,74.5", bag=["gun:magnum"], cues=["0.1 spawn mrtick 57.5,0,74.5 me 0"])
trio("s-sharkbait", "bouncer", 7, **E, **G, beat=10, me="80,0,68", bag=["gun:drum45"], cues=["0.1 spawn bouncer 88,0,68 me 0"])
trio("s-jelly", "loanshark", 6, **E, **G, beat=6, me="1,0,72.5", bag=["gun:p90"], cues=["0.1 spawn loanshark foe1 me 0"], most=12, fp=dict(wait="act:loanshark:tell"))

# ================================================================== 0.5.5, the store film: levels 0 and 4 to 8 (home-sweet-home, level 9, is never filmed)
TALL.update(troll=3.2, tolltroll=3.2, sirrender=1.9, kingconga=26.0, pufferpunk=1.0, pearl=4.0, angler=9.0, cosmonaught=1.8, ringmaster=3.4, supernova=9.0, deadhead=1.8, bellhop=1.8, misterblister=3.4, earworm=9.0, shortfuse=1.2,
            elfesteem=1.8, spellingbee=.8, hoardrock=14.0, taxidermy=1.9, jaywalker=1.8, trafficjam=5.0, alleygator=1.4, skyscraper=2.4, watch=1.9, headliner=7.0, moonwalker=1.8, ufo=1.4, cometbro=1.7, gravedancer=1.8)
L0, L4, L5, L6, L7, L8 = "on-air", "deep-cuts", "space-bar", "dead-on-tour", "heavy-medieval", "block-party"
def tale(id, floor, beat, bag, warm=6, seconds=6, **k):
    """A room of the story, played by the test player, with your eyes."""
    shot(id, **{**dict(floor=floor, beat=beat, play=-1, walker="story", bag=bag, warm=warm, seconds=seconds, fov=78), **k})
MP5, SHOT = "35 gun:mp5", "37 gun:m1014"
def mates(a="-2.0,0,2.8", b="2.2,0,3.0", f=0, one="shoot", two="shoot"):
    """Two friends who stay beside you (a place with ~): f -1 = they float."""
    return ([f"{MP5} ~{a} {f} {one} foe"] if a else []) + ([f"{SHOT} ~{b} {f} {two} foe"] if b else [])
tale("n0-wings", L0, 4, ["gun:px4"], 10, 8, prefer="gun:px4")
tale("n0-head", L0, 9, ["gun:mp5"], 8, prefer="gun:mp5", friends=mates("-2.4,0,3.4", "2.6,0,3.8"))
tale("n4-tape", L4, 1, ["gun:mp5"], 10)
tale("n4-ball", L4, 4, ["gun:vec"], 10, prefer="gun:vec", friends=mates("-2.6,-.4,4.4", "2.8,.5,5", -1))
tale("n4-whale", L4, 8, ["gun:mp5"], 8, prefer="gun:mp5", friends=mates("-2.6,.3,4.4", "", -1))
tale("n4-angler", L4, 9, ["gun:p90"], 12, prefer="gun:p90", friends=mates("-2.7,-.2,3.6", "2.9,.7,4.2", -1))
tale("n5-hull", L5, 2, ["gun:vec"], 8, prefer="gun:vec")
tale("n5-bar", L5, 3, ["gun:vec"], 8)
tale("n5-bar-f", L5, 3, ["gun:vec"], 8, friends=mates("-2.4,0,3.0", ""))
tale("n5-nova", L5, 9, ["gun:vec"], 10, prefer="gun:vec", friends=mates("-2.4,-.2,3.2", "2.7,.5,3.6", -1))
tale("n6-street", L6, 3, ["shovel"], 10)
tale("n6-rink", L6, 5, ["gun:tec9"], 8, prefer="gun:tec9", friends=mates("-1.9,0,2.6", ""))
tale("n6-drive", L6, 7, ["gun:mp5"], 10)
tale("n7-troll", L7, 0, ["bow"], 10, prefer="bow")
tale("n7-siege", L7, 2, ["bow"], 12, prefer="bow")
tale("n7-table", L7, 5, ["axe"], 8)
tale("n7-ride", L7, 7, ["bow"], 12, 8, prefer="bow")
tale("n7-hoard", L7, 9, ["bow"], 10, prefer="bow", friends=mates("-2.4,0,3.4", "2.6,0,3.8"))
tale("n8-rush", L8, 0, ["gun:mp5"], 8)
tale("n8-roofs", L8, 2, ["gun:p90"], 10, prefer="gun:p90", friends=mates("-2.2,0,2.8", ""))
tale("n8-jam", L8, 5, ["gun:mp5"], 8, prefer="gun:mp5", friends=mates("-2.4,0,3.4", "2.6,0,3.8"))
tale("n8-conga", L8, 9, ["gun:tec9"], 10, 8, prefer="gun:tec9", friends=mates("-2.6,0,3.6", "2.8,0,4"))
# hand tests
T7 = dict(**A, beat=7, me="38,-0.9,-41.2", fov=78)
shot("t-brolly", **T7, bag=["brolly"], cues=["0.1 spawn oddsock foe8 me 0", "0.6 spawn oddsock foe7 me 1"], warm=.8, seconds=5)
shot("t-shovel", **T7, bag=["shovel"], cues=["0.1 spawn deadhead foe8 me 0", "0.6 spawn binbelly foe7 me 1"], warm=.8, seconds=5)

# ---- friends who act (V055TrailerFriends.cs): "outfit thing place tether does look"
HORDE = [f"{.1 + .05 * i:.2f} spawn deadhead {-3.9 + 2.6 * (i % 4) + .7 * (i // 4 % 2)},0,{110.5 + 2.2 * (i // 4)} 180 {i % 3}" for i in range(16)]
CREW4 = ("35 gun:mp5", "36 pan", "38 axe", "37 gun:m1014")
def crew(spots, does, look):
    does = does if isinstance(does, (list, tuple)) else [does] * 4
    return [f"{w} {p} 0 {d} {look}" for w, p, d in zip(CREW4, spots, does)]
shot("f-run", floor=L6, beat=3, me="1.6,0,87", walker="stand", look="0,1,110", warm=2.0, seconds=6, cam="room", eye=[-1.6, .75, 95.6, -1.5, .95, 88.2], to=[-1.4, 1.35, 108], fov=48, hide=NOBODY,
     friends=crew(("-3.2,0,102.0", "-1.9,0,103.2", "-.6,0,102.2", ".6,0,103.4"), "idle", "ahead"), cues=HORDE + ["1.6 friend 0 run -3.1,0,92.4 4.2", "1.6 friend 1 run -2.0,0,92.0 4.5", "1.6 friend 2 run -.9,0,92.6 4.2", "1.6 friend 3 run .2,0,92.2 4.4"])
shot("f-conga", floor=L8, beat=9, play=-1, me="49,11,308", walker="stand", look="49,20,360", warm=7, seconds=8, cam="room", eye=[49, 12.0, 319.2, 49, 12.2, 318.2], to=[49, 15.0, 335], fov=58, hide=NOBODY,
     friends=crew(("46.7,11,324", "48.2,11,325", "49.9,11,324.3", "51.3,11,325"), "dance", "cam"),
     cues=[f"r{3.4 + .3 * i:.1f} friend {i} {c}" for i in range(4) for c in ("look kingconga", "does " + ("idle", "point", "idle", "aim")[i])])
shot("f-end0", floor=L0, beat=9, me="0,95.9,-12", walker="stand", look="0,96,0", warm=1.5, seconds=6, cam="room", eye=[0, 96.7, 11.6, 0, 96.9, 10.2], to=[0, 97.2, 0], fov=42, hide=NOBODY,
     friends=crew(("-2.1,95.9,5.3", "-.75,95.9,4.6", ".8,95.9,4.9", "2.2,95.9,5.2"), ("cheer", "wave", "guitar", "cheer"), "cam"), cues=["r.6 confetti 0,99.4,6.4 180 5", "r2.0 confetti 0,99.6,6 180 5"])
shot("f-tower", floor=L0, beat=9, me="0,95.9,-20", walker="stand", look="0,96,0", warm=1.5, seconds=5, cam="room", eye=[.4, 96.35, 15.2, .3, 96.4, 14.4], to=[0, 100.4, 0], fov=56, hide=NOBODY,
     friends=crew(("-2.1,95.9,9.2", "-.8,95.9,9.8", ".9,95.9,9.5", "2.2,95.9,9.1"), "idle", "0,112,0"), cues=["r1.6 friend 1 does point"])
shot("f-bridge", floor=L7, beat=0, me="4,0,3", walker="stand", look="tolltroll", warm=2, seconds=6, cam="room", eye=[4.6, 1.1, 6.6, 4.4, 1.0, 7.6], to=[4, 2.0, 20], fov=60, hide=NOBODY,
     friends=crew(("2.2,0,11.0", "3.4,0,12.4", "4.9,0,12.0", "6.2,0,10.8"), ("shoot", "melee", "melee", "shoot"), "foe"), cues=["0.1 spawn tolltroll 4,0,21 180 0 6"])
shot("f-chef", floor=F2, beat=12, play=-1, me="-53.6,-0.4,-14", walker="stand", look="cordonbleugh", warm=9, seconds=7, cam="room", eye=[-51.6, .7, -8.6, -52.0, .9, -8.0], to=[-61.2, 3.6, 2.6], fov=58, hide=NOBODY,
     friends=crew(("-57.8,-.4,-5.0", "-56.6,-.4,-4.0", "-55.2,-.4,-3.0", "-54.0,-.4,-2.0"), ("shoot", "point", "guitar", "shoot"), "cordonbleugh"))
BAR = dict(floor=L5, beat=3, me="-8,0,94", bag=["pan"], warm=1.0, seconds=6, fov=78, cues=["0.1 spawn cosmonaught -8,0,100 me 0", "0.3 spawn cosmonaught -5.4,0,103 me 0", "0.5 spawn cosmonaught -10.6,0,103 me 0"])
shot("v-bar", **BAR, friends=["38 axe -5.9,0,98.2 0 melee foe", "35 gun:mp5 -10.6,0,98.0 0 shoot foe"])
shot("v-bar2", **{**BAR, "me": "-8,0,95"}, friends=["36 shovel -6.2,0,98.8 0 melee foe", "37 gun:m1014 -10.3,0,98.4 0 shoot foe"])
# your eyes, friends around you
shot("v-end", floor=L0, beat=9, me="0,95.9,8.4", walker="stand", look="0,97.4,5", bag=["fists"], hands="wave", warm=1.5, seconds=6, fov=70, friends=crew(("-1.7,95.9,6.0", "-.55,95.9,5.5", ".75,95.9,5.6", "1.9,95.9,6.1"), ("cheer", "wave", "guitar", "cheer"), "me"),
     cues=["r.6 confetti 0,99.2,6.8 180 4", "r2.4 confetti 0,99.2,6.8 180 4"])
# a friend waves, and does not see what stands up behind it
shot("v-behind", floor=L6, beat=3, me="1.0,0,98", walker="stand", look="0,1.5,104", bag=["gun:tec9"], warm=1.4, seconds=6, fov=72, friends=["36 pan .2,0,101.6 0 wave me"], cues=["0.1 spawn misterblister .4,0,112 180 0 4", "r2.0 friend 0 look foe", "r2.2 friend 0 does melee", "r1.6 look misterblister", "r1.9 fire 1", "r3.6 fire 0"])

def pick(names):
    out = []
    for n in names:
        got = list(SHOTS) if n == "all" else fnmatch.filter(SHOTS, n)
        if not got:
            raise SystemExit("no shot " + n)
        out += [g for g in got if g not in out]
    return sorted(out, key=list(SHOTS).index)

# ================================================================== v2: friends who do things together, the thief, the two hands
GREEN, BAT, GHOST, SPARK, HARE = 24, 25, 26, 27, 29  # iguana with a pink mohawk, red bat, white ghost, bomb with a pink jacket, gray hare in a poncho
def act(id, floor, beat, me, look, seconds, cues, friends=(), bag=("fists",), **k):
    """A scene: nobody decides anything by itself, every foe and every friend does what the cues say."""
    shot(id, **{**dict(floor=floor, beat=beat, me=me, look=look, seconds=seconds, cues=list(cues), friends=list(friends), bag=list(bag), walker="stand", warm=1.6, fov=76, shake=.4), **k})
# the teddy knight hugs your friend; you hit it with the guitar and the friend falls out
HUG = ["0.1 spawn sircuddles 34.2,-0.9,-40.6 90 0 3", "0.2 still sircuddles", "0.4 face sircuddles 37.2,-0.9,-40.9", "0.5 act sircuddles squeeze 1 1", "0.6 friend 0 held sircuddles/grab 0 0,-1.30,.30 up",
       "r.75 strike side 1", "r1.15 act sircuddles hurt 1", "r1.15 pop Star sircuddles_ .4 1.6 .2 FFD23F", "r1.18 friend 0 fly 36.3,-0.9,-38.7 .55 .7 0", "r1.45 act sircuddles stun 1 1", "r1.8 friend 0 does cheer", "r1.8 friend 0 look me"]
HUG = [c for c in HUG if "sircuddles_" not in c]
act("p-hug", F1, 7, "36.7,-0.9,-40.9", "sircuddles", 4, HUG, [f"{GREEN} fists 35,-0.9,-39 0 idle cam"], ["axe"])
act("p-hug-side", F1, 7, "36.7,-0.9,-40.9", "sircuddles", 4, HUG, [f"{GREEN} fists 35,-0.9,-39 0 idle cam"], ["axe"], cam="room", eye=[37.0, .9, -37.0], to=[35.0, .7, -40.6], fov=52)
# the chef's cleaver: your friend jumps away from under it, and both of you hit that arm while it sticks
CHEF = ["0.1 spawn cordonbleugh boss 190 0", "0.2 still cordonbleugh", "0.3 spawn cb_arm_a arm1 202.5 0 3", "0.4 still cb_arm_a", "0.6 face cb_arm_a -64.9,-0.4,-5.5", "0.7 act cb_arm_a sway 1 1", "0.7 act cordonbleugh idle 1 1", "0.6 aimat cb_arm_a -64.9,-0.4,-5.5 1",
        "r.0 act cb_arm_a tell_slam 1.3 0", "r.75 act cb_arm_a do_slam 1", "r.72 friend 0 hop -67.0,-0.4,-4.8 .42 .45", "r1.3 act cb_arm_a stuck 1 1", "r1.25 strike side 1", "r1.65 hurt cb_arm_a 40 a11 4", "r1.2 friend 0 does melee", "r2.3 kill cb_arm_a", "r2.3 act cordonbleugh hurtbig 1", "r2.6 friend 0 does cheer", "r2.6 friend 0 look me"]
act("p-chef", F2, 12, "-63.1,-0.4,-6.7", "-64.2,1.9,-2.6", 4, CHEF, [f"{BAT} axe -64.9,-0.4,-5.5 0 idle cb_arm_a"], ["axe"], fov=80)
act("p-chef-room", F2, 12, "-63.1,-0.4,-6.7", "-64.2,1.9,-2.6", 4, CHEF, [f"{BAT} axe -64.9,-0.4,-5.5 0 idle cb_arm_a"], ["axe"], cam="room", eye=[-66.0, 1.0, -10.6], to=[-63.4, 2.4, -1.0], fov=60)
# the thief: MISTER HUSH, his finger, his line; and grown to 25 meters
HUSH = ["0.1 spawn hush boss me 0", "0.2 still hush", "0.3 act hush idle 1 1", "r.0 act hush taunt 1", "r1.5 act hush tell_shush 1.2", "r2.3 act hush do_shush 1"]
act("p-hush", F3, 12, "83.5,0,-0.6", "hush/head", 4, HUSH, warm=1.4, fov=70)
act("p-hush-face", F3, 12, "83.5,0,2", "hush/head", 4, HUSH, warm=1.4, cam="foe", who="hush", size=False, eye=[-.55, 2.5, 2.3, -.35, 2.65, 1.75], to=[0, 2.62, 0], fov=46, hide=NOBODY)
BIG = ["0.1 spawn bighush boss me 0", "0.2 still bighush", "0.3 act bighush idle 1 1"]
act("p-big-swipe", F3, 13, "225,0,-0.4", "225,15,20", 4, BIG + ["r.0 act bighush tell_swipeR 1", "r1.0 act bighush do_swipeR 1", "r2.2 act bighush tell_clap 1", "r3.0 act bighush do_clap 1"], [f"{GREEN} gun:mp5 222.6,0,3.4 0 shoot 225,16,20", f"{BAT} gun:m1014 227.8,0,3.9 0 shoot 225,16,20"], ["gun:vec"], warm=2.4, fov=82)
act("p-big-swallow", F3, 13, "225,0,-0.4", "225,15,20", 4, BIG + ["r.0 act bighush tell_swallow 1", "r1.0 act bighush do_swallow 1"], [f"{GREEN} gun:mp5 222.6,0,3.4 0 shoot 225,16,20"], ["gun:vec"], warm=2.4, fov=82)
# MISTER BLISTER bites you, a friend's shovel gets him off you
BITE = ["0.1 spawn misterblister 44.0,0,166.0 me 0 3", "0.2 still misterblister", "0.3 act misterblister idle 1 1", "r.0 act misterblister tell_bite 1", "r.0 move misterblister 40.4,0,168.2 .8", "r.8 act misterblister do_bite 1",
        "r1.0 act misterblister do_bite .05", "r1.2 friend 0 run 39.6,0,166.4 7", "r1.75 friend 0 strike side 1.2", "r2.05 act misterblister crash 1", "r2.05 move misterblister 45.0,0,171.5 .7 .8", "r2.6 friend 0 does cheer", "r2.5 friend 0 look me"]
act("p-bite", L6, 5, "38.4,0,168.6", "misterblister/mouth", 4, BITE, [f"{GHOST} shovel 38.4,0,163.0 0 idle misterblister"], ["fists"], warm=1.2)
act("p-bite-side", L6, 5, "38.4,0,168.6", "misterblister/mouth", 4, BITE, [f"{GHOST} shovel 38.4,0,163.0 0 idle misterblister"], ["fists"], warm=1.2, cam="room", eye=[41.0, 1.4, 161.6], to=[40.0, 1.3, 168.4], fov=52)
# down on the floor, a friend takes your hand and pulls you up
UP = ["0.1 low 1.12", "r.0 friend 0 run 52.2,95.9,0 6", "r.25 reach 1", "r.65 friend 0 does reach", "r1.0 friend 0 does help", "r1.15 low 0 .55", "r1.75 reach 0", "r1.85 friend 0 does cheer"]
act("p-up", L0, 9, "0,95.9,8.4", "friend0", 3.2, [c.replace("52.2,95.9,0", "~.15,0,.95") for c in UP], [f"{GREEN} fists 1.9,95.9,4.4 0 idle me"], ["fists"], warm=1.6)
# the high five
FIVE = ["r.30 five", "r.30 friend 0 does five", "r.80 pop Star five .25 1.5 .20 FFD23F", "r.80 pop Star five .15 .85 .24 FFFFFF", "r.80 burst Spark five 22 5 .10 .5 FF3D9A 4", "r.80 burst Bolt five 8 3.4 .22 .5 3DF0FF 2", "r.82 confetti ~0,2.7,1.6 160 5", "r.82 confetti ~-1.6,2.4,2.2 90 5", "r.82 confetti ~1.6,2.4,2.2 90 5"]
act("p-five", L0, 9, "0,95.9,8.4", "friend0+0,-.10,0", 3, FIVE, [f"{GREEN} fists ~0,0,1.12 0 idle me", f"{BAT} fists -1.55,95.9,4.9 0 cheer me", f"{GHOST} axe 1.6,95.9,4.7 0 guitar me"], ["fists"], warm=1.6, fov=72)
# KING CONGA in the silence: what he can do
for k in ("peek", "finger", "listen", "climb", "cling", "telll", "taunt", "palm", "reach"):
    act("q-conga-" + k, L8, 9, "49,11,324.6", "kingconga/mouth", 3, ["0.1 spawn kingconga boss me 0", "0.2 still kingconga", f"0.4 act kingconga {k} 1 1"], warm=2, skip=10, fov=80)


# ---- the second takes
HUG2 = [c for c in HUG if "fly" not in c and "cheer" not in c and "look me" not in c] + ["r1.18 friend 0 fly 35.2,-0.9,-42.3 .60 .8 0", "r1.80 friend 0 look me", "r1.95 friend 0 does cheer"]
act("p-hug2", F1, 7, "36.9,-0.9,-41.0", "34.2,.9,-41.2", 4, HUG2, [f"{GREEN} fists 35,-0.9,-39 0 idle cam"], ["axe"])
CHEF2 = ["0.1 spawn cordonbleugh boss 185 0", "0.2 still cordonbleugh", "0.3 spawn cb_arm_a arm1 180 0 3", "0.4 still cb_arm_a", "0.6 face cb_arm_a -63.0,-0.4,-5.5", "0.7 act cb_arm_a sway 1 1", "0.7 act cordonbleugh idle 1 1", "0.6 aimat cb_arm_a -63.0,-0.4,-5.5 1",
         "r.0 act cb_arm_a tell_slam 1.3 0", "r.0 act cordonbleugh laugh 1", "r.75 act cb_arm_a do_slam 1", "r.70 friend 0 hop -64.9,-0.4,-5.0 .42 .45", "r1.3 act cb_arm_a stuck 1 1", "r1.30 strike side 1", "r1.35 friend 0 strike side 1.2", "r1.70 kill cb_arm_a", "r1.70 act cordonbleugh hurtbig 1", "r2.5 friend 0 does cheer", "r2.5 friend 0 look me"]
act("p-chef2", F2, 12, "-61.6,-0.4,-7.4", "-62.6,2.2,-3.0", 4, CHEF2, [f"{GREEN} axe -63.0,-0.4,-5.5 0 idle cb_arm_a"], ["axe"], fov=80)
act("p-chef2b", F2, 12, "-61.2,-0.4,-8.6", "-62.2,2.6,-3.0", 4, CHEF2, [f"{SPARK} axe -63.0,-0.4,-5.5 0 idle cb_arm_a"], ["axe"], fov=74)
# the thief in the white corridor: the script needs three seconds to carry you there
HUSH2 = ["4.0 hold", "4.1 place 83.5,0,20.6 180", "4.2 clear", "4.3 spawn hush 83.5,0,17.2 0 0", "4.4 still hush", "4.5 act hush idle 1 1", "r.0 act hush taunt 1", "r1.45 act hush tell_shush 1.1", "r2.3 act hush do_shush 1"]
act("p-hush2", F3, 12, "83.5,0,20.6", "hush/head", 4, HUSH2 + ["r.25 friend 0 does point", "r1.5 friend 0 look me"], [f"{GREEN} fists ~-1.25,0,1.5 0 idle hush"], warm=5.2, fov=70)
act("p-hush2-face", F3, 12, "83.5,0,20.6", "hush/head", 4, HUSH2, warm=5.2, cam="foe", who="hush", size=False, eye=[-.45, 2.45, 2.5, -.25, 2.6, 1.9], to=[0, 2.55, 0], fov=46, hide=NOBODY)
# 25 meters of him: he sweeps a friend away beside you
BIG2 = ["4.8 hold", "4.9 place 225,0,-0.4 0", "5.0 clear", "5.1 spawn bighush boss 180 0", "5.2 still bighush", "5.3 act bighush idle 1 1"]
act("p-big2-swipe", F3, 14, "225,0,-0.4", "225,11,20", 4, BIG2 + ["r.0 act bighush tell_swipeR 1", "r1.0 act bighush do_swipeR 1", "r1.24 friend 0 fly 236,4,6 .9 5 0", "r2.4 act bighush tell_clap 1", "r3.3 act bighush do_clap 1"], [f"{GREEN} gun:mp5 ~-1.9,0,2.9 0 shoot 225,14,20", f"{SPARK} gun:m1014 ~2.3,0,3.4 0 shoot 225,14,20"], ["gun:vec"], warm=6.2, fov=86)
act("p-big2-swallow", F3, 14, "225,0,-0.4", "225,11,20", 4, BIG2 + ["r.0 act bighush tell_swallow 1", "r1.2 act bighush do_swallow 1", "r2.4 act bighush tell_swipeL 1", "r3.4 act bighush do_swipeL 1"], [f"{GREEN} gun:mp5 ~-1.9,0,2.9 0 shoot 225,14,20", f"{SPARK} gun:m1014 ~2.3,0,3.4 0 shoot 225,14,20"], ["gun:vec"], warm=6.2, fov=86)
# KING CONGA hears that the band has stopped, comes down to look at you, and your friend thinks better of it
KING = ["0.1 spawn kingconga boss me 0", "0.2 still kingconga", "0.4 act kingconga listen 1 1", "r.55 act kingconga palm 1 1", "r1.75 act kingconga tellb 1 1", "r2.65 act kingconga drumb 1", "r1.2 friend 0 look me", "r1.55 friend 0 run 43.5,11,316 6.5",
        "r3.0 burst Puff 40.5,11,352 30 9 2.2 .7 E8D8FF 2", "r3.0 burst Puff 57.5,11,352 30 9 2.2 .7 E8D8FF 2"]
act("p-conga", L8, 9, "49,11,324.6", "49,17.5,361", 4, KING, [f"{GREEN} fists 47.3,11,327.2 0 idle kingconga"], warm=2.4, fov=74, shake=.8)
act("p-conga-near", L8, 9, "49,11,331", "49,19,361", 4, KING, [f"{SPARK} fists 47.2,11,333.6 0 idle kingconga"], warm=2.4, fov=72, shake=.8)
# four friends run for their lives over the ice, toward you, and the foot comes after them
RUN = ["0.1 spawn misterblister 56.0,0,160.6 285 0 5", "0.2 still misterblister", "0.3 act misterblister charge 1 1"] + [f"r.0 friend {i} run {x},0,{z} {v}" for i, (x, z, v) in enumerate(((40.2, 166.2, 4.6), (40.0, 168.0, 4.2), (40.6, 169.6, 4.4), (39.4, 171.0, 4.0)))] + ["r.0 move misterblister 43.5,0,167.2 3.0"]
act("p-run", L6, 5, "30,0,150", "44,1,168", 3.4, RUN, [f"{o} {t} {p} 0 idle ahead" for o, t, p in ((GREEN, "gun:mp5", "50.0,0,162.6"), (GHOST, "shovel", "49.2,0,164.6"), (SPARK, "pan", "50.0,0,166.0"), (HARE, "axe", "48.6,0,167.8"))], cam="room", eye=[36.4, 1.0, 171.0, 35.6, 1.1, 171.4], to=[46.0, 1.9, 166.0], fov=46, hide=NOBODY, warm=1.0)
# the shovel: the bag jumps at you, and goes back like a ball, straight into a friend
BAG = ["0.1 spawn binbelly 32.6,-0.9,-40.4 90 0 3", "0.2 still binbelly", "0.4 act binbelly taunt 1", "r.25 act binbelly do_belly .8", "r.30 move binbelly 35.6,-0.3,-40.9 .62 1.1", "r.50 strike side 1", "r.92 act binbelly stun 1 1", "r.92 move binbelly 30.6,-0.2,-42.2 .42 1.3",
       "r.92 pop Star 35.6,.5,-41.0 .3 1.5 .18 FFD23F", "r.92 burst Fluff 35.6,.5,-41.0 14 6 .2 .7 FFFFFF 5", "r1.30 friend 0 fly 28.4,-0.9,-43.4 .6 .8 0", "r1.32 kill binbelly"]
act("p-bag", F1, 7, "36.9,-0.9,-40.9", "31.5,.35,-41.3", 3.4, BAG, [f"{HARE} fists 30.4,-0.9,-42.4 0 cheer me"], ["shovel"], fov=74)
# the last joke, cut out for the end card: the glass looks up at the name of the game, and the pan comes down
act("m-glass", L5, 3, "-8,0,94", "cosmonaught", 5, ["0.1 spawn cosmonaught -8,0,95.55 180 0", "0.2 still cosmonaught", "0.3 act cosmonaught idle 1 1", "0.4 aimat cosmonaught -8,0,92.5 5", "r1.6 act cosmonaught laugh 1", "r3.0 aimat cosmonaught me 1.7", "r3.55 strike down 1", "r3.98 act cosmonaught crack 1", "r4.0 pop Star -8,1.75,95.4 .3 1.4 .2 FFD23F"], [], ["pan"], fov=60, shake=0,
    hide="matte:Foe cosmonaught,Tool pan,R23 right glove,Pit bits;" + BODY)
# ---- the third takes
BIG3 = BIG2 + ["r.0 act bighush tell_swipeR 1", "r1.0 act bighush do_swipeR .92", "r.1 friend 0 look me", "r.35 friend 0 does cheer", "r1.98 friend 0 fly 212,5,9 .8 5 0"]
act("p-big3", F3, 14, "225,0,-0.4", "225,10.5,20", 3.2, BIG3, [f"{GREEN} fists ~-1.7,0,2.7 0 wave me", f"{SPARK} gun:m1014 ~1.2,0,4.6 0 shoot 225,14,20"], ["gun:vec"], warm=6.2, fov=84)
act("p-big3-ghost", F3, 14, "225,0,-0.4", "225,10.5,20", 3.2, BIG3, [f"{GHOST} fists ~-1.7,0,2.7 0 wave me", f"{GREEN} gun:m1014 ~1.2,0,4.6 0 shoot 225,14,20"], ["gun:vec"], warm=6.2, fov=84)
CHEF3 = [c.replace("r2.5 ", "r2.35 ") for c in CHEF2] + ["r.40 friend 0 look cb_arm_a", "r.45 friend 0 does idle"]
act("p-chef3", F2, 12, "-61.3,-0.4,-8.2", "-62.2,2.5,-3.0", 4, CHEF3, [f"{GHOST} axe -63.0,-0.4,-5.5 0 wave me"], ["axe"], fov=72)
KING3 = [c for c in KING if "friend 0" not in c] + ["r1.30 friend 0 look kingconga", "r1.30 friend 0 does idle", "r1.95 friend 0 look me", "r2.05 friend 0 run 45.4,11,319 7"]
act("p-conga3", L8, 9, "49,11,324.6", "49,18.6,361", 4, KING3, [f"{GREEN} fists 47.7,11,328.0 0 dance me"], warm=2.4, fov=56, shake=.8, hands="low")
act("p-conga3-wide", L8, 9, "49,11,326.6", "49,18.4,361", 4, KING3, [f"{GREEN} fists 47.8,11,329.6 0 dance me"], warm=2.4, fov=64, shake=.8, hands="low")
RUN3 = ["0.1 spawn misterblister 53.0,0,161.6 285 0 5", "0.2 still misterblister", "0.3 act misterblister charge 1 1"] + [f"r.0 friend {i} run {x},0,{z} {v}" for i, (x, z, v) in enumerate(((36.0, 167.3, 4.3), (35.0, 169.2, 4.2), (35.8, 173.4, 4.3), (35.0, 174.2, 4.4)))] + ["r.0 move misterblister 40.6,0,169.0 3.0 0 0", "r1.9 act misterblister tell_bite 1"]
act("p-run3", L6, 5, "30,0,150", "44,1,168", 3.4, RUN3, [f"{o} {t} {p} 0 idle ahead" for o, t, p in ((GREEN, "gun:mp5", "47.0,0,163.4"), (GHOST, "shovel", "46.0,0,165.4"), (SPARK, "pan", "46.8,0,167.6"), (HARE, "axe", "45.4,0,169.4"))], cam="room", eye=[35.4, 1.0, 171.0, 34.8, 1.1, 171.4], to=[46.0, 2.0, 165.6], fov=50, hide=NOBODY, warm=1.0)
BAG3 = [c.replace("30.6,-0.2,-42.2 .42 1.3", "31.6,0.1,-38.9 .40 .9").replace("28.4,-0.9,-43.4 .6 .8", "28.2,-0.9,-37.4 .6 .9") for c in BAG if "r1.32 kill" not in c] + ["r1.36 move binbelly 31.8,-0.9,-39.9 .4 .5", "r1.45 burst Puff 31.4,-0.5,-38.8 10 4 .5 .5 FFFFFF 2"]
act("p-bag3", F1, 7, "36.9,-0.9,-40.9", "31.5,.35,-40.2", 3.4, BAG3, [f"{HARE} fists 31.2,-0.9,-38.7 0 cheer me"], ["shovel"], fov=70)
act("m-glass2", L5, 3, "-8,0,94", "-8,1.52,95.7", 5, ["0.1 spawn cosmonaught -8,0,95.7 180 0", "0.2 still cosmonaught", "0.3 act cosmonaught idle 1 1", "0.4 aimat cosmonaught -9.2,0,93.2 4", "r1.5 act cosmonaught laugh 1", "r2.95 aimat cosmonaught me 1.7", "r3.55 strike down 1", "r3.94 act cosmonaught crack 1", "r3.95 pop Star -8.02,1.75,95.35 .2 1.15 .22 FFD23F"], [], ["pan"], fov=72, shake=0,
    hide="matte:Foe cosmonaught,Tool pan,R23 right glove,Pit bits;" + BODY)

act("p-conga4", L8, 9, "49,11,324.6", "49,20.6,361", 4, KING3, [f"{GREEN} fists 47.9,11,328.0 0 dance me"], warm=2.4, fov=50, shake=.8, hands="low")
tale("n8-jam2", L8, 5, ["gun:mp5"], 8, prefer="gun:mp5", cues=["r-2.5 place 0.3,11,260 0"])
# "Stop that. Stop that at once!" and what goes on behind his back
act("p-hush4", F3, 12, "83.5,0,20.6", "hush/head", 3, HUSH2[:7] + ["r-.15 act hush taunt .62"], [f"{GREEN} axe ~-1.55,0,5.0 0 guitar me", f"{GHOST} fists ~1.6,0,5.2 0 dance me"], warm=8.4, cam="foe", who="hush", size=False, eye=[-.35, 2.35, 2.7, -.2, 2.4, 2.3], to=[0, 2.25, 0], fov=50, hide=NOBODY)
# all of them, once, short: nobody stands still
GROUP = ((GREEN, "axe", "-1.55,95.9,5.3", "guitar", .10), (GHOST, "shovel", "-0.45,95.9,4.3", "cheer", .28), (SPARK, "pan", "0.65,95.9,5.2", "wave", .19), (BAT, "fists", "1.65,95.9,4.5", "cheer", .37))
HOP = [f"r{a + .75 * k:.2f} friend {i} hop {at} .42 .32" for i, (_, _, at, _, a) in enumerate(GROUP) for k in range(4)]
act("p-group", L0, 9, "0,95.9,-12", "0,96,0", 3, HOP + ["r.2 confetti 0,99.2,6.4 180 5", "r1.2 confetti 0,99.2,6.4 180 5"], [f"{o} {t} {at} 0 {does} cam" for o, t, at, does, _ in GROUP], cam="room", eye=[.2, 96.35, 9.3, .1, 96.45, 8.5], to=[0, 97.05, 4.6], fov=50, hide=NOBODY)

# ================================================================== v3
CUFF = BODY + ",HEAT cuff"  # the ring at your wrist is a display
# the bite, with the lens a step back: the friend is there half a beat earlier, and his shovel goes across the teeth
BITE3 = ["0.1 spawn misterblister 44.8,0,165.6 me 0 3", "0.2 still misterblister", "0.3 act misterblister idle 1 1", "r.0 act misterblister tell_bite 1", "r.0 move misterblister 41.35,0,168.0 .8", "r.8 act misterblister do_bite 1", "r1.0 act misterblister do_bite .05",
         "r.92 friend 0 run 39.75,0,166.55 8", "r.9 friend 0 look 40.3,1.35,168.4", "r1.50 friend 0 strike down 1.2", "r1.85 act misterblister crash 1", "r1.85 move misterblister 46.0,0,171.5 .7 .8", "r2.35 friend 0 look me", "r2.4 friend 0 does cheer"]
for i, how in (("p-bite2", "down"), ("p-bite2s", "side"), ("p-bite2b", "back")):
    act(i, L6, 5, "38.4,0,168.6", "40.9,1.45,168.2", 3.2, [c.replace("strike down", "strike " + how) for c in BITE3], [f"{GHOST} shovel 38.2,0,163.2 0 idle misterblister"], ["fists"], warm=1.2, hide=CUFF)
# the bear: two blows of the guitar and your friend is out; he hangs to the left of the guitar, in a pink jacket, and lands on his feet
HUG3 = ["0.1 spawn sircuddles 34.0,-0.9,-41.7 90 0 9", "0.2 still sircuddles", "0.4 face sircuddles 37.2,-0.9,-41.0", "0.5 act sircuddles squeeze 1 1", "0.6 friend 0 held sircuddles/grab 0 0,-1.30,.42 up",
        "r.72 strike side 1.3", "r1.03 act sircuddles hurt 1.3", "r1.30 act sircuddles squeeze 1 1", "r1.47 strike down 1.3", "r1.78 act sircuddles hurt 1", "r1.80 friend 0 toss 35.5,-0.9,-42.9 .5 .55 0", "r2.05 act sircuddles stun 1 1", "r2.40 friend 0 look me", "r2.45 friend 0 does cheer"]
for i, who in (("p-hug3", SPARK), ("p-hug3g", GREEN), ("p-hug3k", 20)):
    act(i, F1, 7, "36.8,-0.9,-41.0", "34.2,.75,-41.35", 4, HUG3, [f"{who} fists 35,-0.9,-39 0 idle cam"], ["axe"], hide=CUFF, fov=72)
# the bag alone: nobody in the dark at the back wall
act("p-bag4", F1, 7, "36.9,-0.9,-40.9", "31.5,.35,-40.2", 3.4, [c for c in BAG3 if "friend" not in c], [], ["shovel"], fov=70, hide=CUFF)
# KING CONGA: no arm and no display in the picture; more dust, and the friend goes with it
KING5 = [c for c in KING3 if "friend 0 run" not in c] + ["r2.0 friend 0 look kingconga", "r2.45 friend 0 look me", "r3.0 burst Puff 44.5,11,336 24 8 2.6 .8 E8D8FF 2", "r3.0 burst Puff 53.5,11,336 24 8 2.6 .8 E8D8FF 2", "r3.02 friend 0 toss ~-7.5,3.2,4.5 .5 .9 420"]
KING5.sort(key=lambda c: (c[0] == "r", float(c.split()[0].lstrip("r"))))
act("p-conga5", L8, 9, "49,11,324.6", "49,20.6,361", 4.4, KING5, [f"{GREEN} fists 47.9,11,328.0 0 dance me"], warm=2.4, fov=50, shake=.8, hands="low", hide=NOBODY + ",HEAT cuff")
# the spider made of tape: level, it jumps at your face, and the pan
TAPE = ["0.1 spawn tapeworm 4.0,0,57.8 200 0 3", "0.2 still tapeworm", "0.4 act tapeworm idle 1 1", "0.45 face tapeworm me", "r.0 act tapeworm tell_bite 1.2", "r.45 act tapeworm do_bite 1", "r.47 move tapeworm 1.55,.75,54.75 .40 .5", "r.45 strike side 1", "r.87 move tapeworm 6.6,1.2,60.5 .5 1.0", "r.88 act tapeworm hurt 1"]
act("p-tape", F3, 5, "1.0,0,54.0", "2.4,.95,55.8", 2.4, TAPE, [], ["pan"], fov=74, hide=CUFF)
# the thief is beaten: what he swallowed comes out again, he falls, and the audience is back
BACK3 = BIG2 + ["r.0 act bighush open 1 1", "r.35 burst Note bighush/mouth 50 16 1.5 1.8 FFD23F -1", "r.35 burst Note bighush/mouth 40 13 1.3 1.8 FF3D9A -1", "r.35 burst Note bighush/mouth 40 11 1.3 1.8 3DF0FF -1", "r.35 pop Star bighush/mouth 2 13 .28 FFD23F", "r.45 kill bighush", "r.50 tell fall 1", "r.65 friend 0 does cheer", "r.70 friend 1 does cheer", "r1.1 look 225,5.5,18", "r1.15 tell crowd 1"]
BACKS = [f"{GREEN} fists ~-1.7,0,2.4 0 idle bighush", f"{SPARK} axe ~1.75,0,2.7 0 idle bighush"]
act("p-song", F3, 14, "225,0,-0.4", "225,12.5,20", 4.5, BACK3, BACKS, [], warm=6.2, fov=84, hide=CUFF, hands="low")
act("p-song-plain", F3, 14, "225,0,-0.4", "225,12.5,20", 4.5, [c for c in BACK3 if "/mouth" not in c], BACKS, [], warm=6.2, fov=84, hide=CUFF, hands="low")
# the high five: star, confetti and clap are the game's own now (PitFive.cs); then he turns to the others
FIVE3 = ["r.30 five", "r.30 friend 0 does five", "r1.45 friend 0 look friend1", "r1.75 friend 1 does cheer"]
act("p-five2", L0, 9, "0,95.9,8.4", "friend0+0,-.10,0", 3, FIVE3, [f"{GREEN} fists ~0,0,1.12 0 idle me", f"{BAT} fists -1.55,95.9,4.9 0 cheer me", f"{GHOST} axe 1.6,95.9,4.7 0 guitar me"], [], warm=1.6, fov=72, hide=CUFF)

# ------ second takes of round 3
# the bite: your friend comes from the right, his shovel goes across the teeth while they are still in your face
BITE4 = [c for c in BITE3 if "friend" not in c and not c.startswith("r1.85")] + ["r.55 friend 0 does melee", "r.80 friend 0 run 40.0,0,166.75 9", "r.8 friend 0 look 40.35,1.5,168.3", "r1.02 hands low", "r1.30 friend 0 strike down 1.2",
         "r1.63 pop Star 40.3,1.55,168.1 .3 2.2 .2 FFD23F", "r1.66 act misterblister crash 1", "r1.66 move misterblister 46.0,0,171.5 .7 .8", "r2.1 friend 0 does cheer", "r2.1 friend 0 look me"]
def bite(i, where="40.0,0,166.75", how="down", hop="", who=GREEN):
    cues = [c.replace("40.0,0,166.75", where).replace("strike down", "strike " + how) for c in BITE4]
    if hop: cues.append(f"r1.22 friend 0 hop {hop}")
    cues.sort(key=lambda c: (c[0] == "r", float(c.split()[0].lstrip("r"))))
    act(i, L6, 5, "38.4,0,168.6", "40.9,1.45,168.2", 3.2, cues, [f"{who} shovel 38.9,0,163.4 0 idle misterblister"], ["fists"], warm=1.2, hide=CUFF)
bite("p-bite4"); bite("p-bite4s", how="side"); bite("p-bite4h", where="39.9,0,166.3", hop="40.05,0,166.9 .42 .5"); bite("p-bite4n", where="39.75,0,167.0")
# the tape spider: it drops into the picture at once, holds its face there, and gets the pan
TAPE2 = ["0.1 spawn tapeworm 4.0,0,57.8 200 0 3", "0.2 still tapeworm", "0.4 act tapeworm idle 1 1", "0.45 face tapeworm me", "r.0 act tapeworm tell_bite 1.2", "r.05 move tapeworm 2.1,.35,55.35 .32 .5", "r.45 act tapeworm do_bite 1", "r.58 strike side 1", "r1.0 move tapeworm 6.6,1.2,60.5 .5 1.0", "r1.0 act tapeworm hurt 1"]
act("p-tape2", F3, 5, "1.0,0,54.0", "2.4,.95,55.8", 2.4, TAPE2, [], ["pan"], fov=74, hide=CUFF)
act("p-tape2b", F3, 5, "1.0,0,54.0", "2.4,1.15,55.8", 2.4, [c.replace("2.1,.35,55.35", "2.35,.1,55.7") for c in TAPE2], [], ["pan"], fov=74, hide=CUFF)
act("p-conga6", L8, 9, "49,11,324.6", "49,20.6,361", 4.4, KING5, [f"{GREEN} fists 47.9,11,328.0 0 dance me"], warm=2.4, fov=50, shake=.8, hands="low", hide=NOBODY + ",HEAT cuff,wristband")
act("p-song2", F3, 14, "225,0,-0.4", "225,12.5,20", 4.5, BACK3, BACKS, ["fists"], warm=6.2, fov=84, hide=CUFF, hands="low")

# third takes: the bite throws you back two meters, so the foot comes after you; and no gloves of yours in front of it
BITE5 = [c for c in BITE4 if not any(w in c for w in ("friend 0 run", "friend 0 look 40", "hands low", "pop Star", "strike"))] + ["r1.04 move misterblister 39.5,0,168.4 .34", "r.80 friend 0 run WHERE 9.5", "r.8 friend 0 look 38.9,1.5,168.5", "r1.30 friend 0 strike HOW 1.2", "r1.63 pop Star 38.75,1.75,168.35 .25 1.7 .2 FFD23F"]
for i, where, how in (("p-bite5", "38.75,0,166.85", "down"), ("p-bite5s", "38.75,0,166.85", "side"), ("p-bite5n", "38.5,0,167.15", "down"), ("p-bite5r", "38.95,0,166.95", "side")):
    cues = [c.replace("WHERE", where).replace("HOW", how) for c in BITE5]
    cues.sort(key=lambda c: (c[0] == "r", float(c.split()[0].lstrip("r"))))
    act(i, L6, 5, "38.4,0,168.6", "40.9,1.55,168.2", 3.2, cues, [f"{GREEN} shovel 38.9,0,163.4 0 idle misterblister"], ["fists"], warm=1.2, hide=NOBODY + ",HEAT cuff")
act("p-song3", F3, 14, "225,0,-0.4", "225,12.5,20", 4.5, BACK3, BACKS, ["fists"], warm=6.2, fov=78, hide=NOBODY + ",HEAT cuff")
# he jumps for the blow, so that it goes across the teeth
for i, high, how, off in (("p-bite6", ".95", "side", ""), ("p-bite6d", ".95", "down", ""), ("p-bite6h", "1.25", "side", "")):
    cues = [c.replace("WHERE", "38.95,0,166.95").replace("HOW", how).replace("r.80 friend 0 run", "r.70 friend 0 run").replace("38.75,1.75,168.35", "38.75,2.05,168.35") for c in BITE5] + [f"r1.24 friend 0 hop 38.9,0,167.1 .78 {high}"]
    cues.sort(key=lambda c: (c[0] == "r", float(c.split()[0].lstrip("r"))))
    act(i, L6, 5, "38.4,0,168.6", "40.9,1.55,168.2", 3.2, cues, [f"{GREEN} shovel 38.9,0,163.4 0 idle misterblister"], ["fists"], warm=1.2, hide=NOBODY + ",HEAT cuff")
# level 7, the bridge: the troll holds his hand out for the toll; you and a friend pay, and his till flies open
TROLL = ["0.1 spawn tolltroll 4.0,0,17.2 me 0 5", "0.2 still tolltroll", "0.4 act tolltroll toll 1 1", "0.45 face tolltroll me", "r.05 friend 0 does melee", "r.10 friend 0 run 5.35,0,16.6 8", "r.10 friend 0 look 4.2,1.5,17.2", "r.45 strike side 1", "r.52 friend 0 strike down 1.2",
         "r.88 act tolltroll ring 1", "r.88 pop Star tolltroll/drawer .25 2.0 .2 FFD23F", "r.92 burst Star tolltroll/drawer 26 7 .26 1.1 FFD23F 6", "r1.25 act tolltroll open 1 1", "r1.5 friend 0 look me", "r1.55 friend 0 does cheer"]
for i, tool, me in (("p-troll", "axe", "4,0,14.4"), ("p-troll-pan", "pan", "4,0,14.4"), ("p-troll-mic", "micdrop", "3.6,0,14.0")):
    act(i, L7, 0, me, "4.3,1.75,17.4", 3.2, TROLL, [f"{GREEN} shovel 7.2,0,12.6 0 idle tolltroll"], [tool], warm=1.6, fov=74, hide=CUFF)
TROLL2 = [c.replace("5.35,0,16.6 8", "2.45,0,16.55 8").replace("look 4.2,1.5,17.2", "look 3.9,1.3,17.1") for c in TROLL if "cheer" not in c and "look me" not in c and "open 1 1" not in c] + ["r1.2 act tolltroll open 1 1", "r1.18 friend 0 strike side 1.2", "r1.52 pop Star tolltroll/drawer .3 2.4 .2 FF3D9A", "r1.52 kill tolltroll", "r1.7 friend 0 look me", "r1.75 friend 0 does cheer"]
for i, tool, me in (("p-troll2", "fists", "3.8,0,14.5"), ("p-troll2-pan", "pan", "3.8,0,14.4"), ("p-troll2-axe", "axe", "3.8,0,14.3")):
    act(i, L7, 0, me, "3.75,1.7,17.4", 3.2, TROLL2, [f"{GREEN} shovel -0.2,0,12.6 0 idle tolltroll"], [tool], warm=1.6, fov=76, hide=CUFF)

# ================================================================== v5: PLAY TOGETHER
# the band in the bar of level 5: one shouts into the microphone, one plays the guitar, two dance, all of them at you
def sorted_(cues): return sorted(cues, key=lambda c: (c[0] == "r", float(c.split()[0].lstrip("r"))))
BAND = ((GREEN, "axe", "-9.35,0,97.0", "guitar", .10), (SPARK, "micdrop", "-8.05,0,96.3", "cheer", .28), (GHOST, "fists", "-6.75,0,97.1", "dance", .19), (HARE, "pan", "-7.35,0,98.6", "wave", .37), (BAT, "fists", "-8.75,0,98.7", "dance", .05))
def band(spots, x=0, z=0): return [f"{o} {t} {float(at.split(',')[0]) + x:.2f},{at.split(',')[1]},{float(at.split(',')[2]) + z:.2f} 0 {does} me" for o, t, at, does, _ in spots]
act("u-band", L5, 3, "-8,0,94", "-8,1.35,97", 4, ["r.2 confetti -8,2.6,96.5 160 5", "r1.7 confetti -8,2.6,96.5 160 5"], band(BAND), [], fov=74, hands="wave", hide=CUFF, skip=15)
act("u-band2", L5, 3, "-8,0,94", "-8,1.35,97", 4, ["r.2 confetti -8,2.6,96.5 160 5"], band(BAND), [], cam="room", eye=[-8.5, 1.15, 93.6, -7.5, 1.25, 93.9], to=[-8, 1.35, 97.4], fov=62, hide=NOBODY, skip=15)
# the same band before the crowd, on the last stage of level 3
STAGE = [("%d %s ~%s 0 %s me" % (o, t, at, does)) for o, t, at, does in ((GREEN, "axe", "-1.55,0,3.0", "guitar"), (SPARK, "micdrop", "0,0,2.3", "cheer"), (GHOST, "fists", "1.5,0,3.0", "dance"), (HARE, "pan", ".75,0,4.4", "wave"))]
act("u-stage", F3, 14, "225,0,-0.4", "225,1.6,4", 4, BIG2[:3] + ["5.2 tell crowd 1", "r.2 confetti ~0,2.8,3 160 5"], STAGE, [], warm=6.4, fov=74, hands="wave", hide=CUFF, skip=15)
# somebody has something to tell you: at your ear, much too close
TALK = ["r.0 friend 0 run ~-.15,0,.72 5", "r.55 friend 0 does wave", "r1.35 friend 1 run ~.55,0,.85 6", "r1.8 friend 1 does cheer", "r2.6 friend 0 look friend1", "r2.6 friend 1 look friend0"]
act("u-talk", L6, 3, "1.6,0,92", "~0,1.55,4", 4, TALK, [f"{SPARK} micdrop ~-1.2,0,4.6 0 idle me", f"{GHOST} fists ~1.9,0,4.9 0 idle me"], [], fov=70, hide=CUFF, skip=15)
act("u-talk2", L0, 9, "0,95.9,8.4", "~0,1.5,-4", 4, TALK, [f"{SPARK} micdrop ~-1.2,0,4.6 0 idle me", f"{GHOST} fists ~1.9,0,4.9 0 idle me"], [], fov=70, hide=CUFF, skip=15)
# three stand there and look at an empty place; somebody falls into it and is one of them
GAP = ["r.0 friend 3 place 0.62,101.5,5.0", "r1.05 friend 3 hop 0.62,95.9,5.0 .42 .3", "r1.47 burst Puff .62,96.0,5.0 12 3 .5 .5 FFFFFF 2", "r1.5 pop Star .62,97.6,4.9 .3 1.9 .2 FFD23F", "r1.5 friend 0 does cheer", "r1.55 friend 1 does cheer", "r1.6 friend 2 does cheer", "r1.75 friend 3 does wave", "r1.6 friend 3 look cam"]
act("u-gap", L0, 9, "0,95.9,-12", "0,96,0", 3.4, GAP, [f"{GREEN} axe -1.75,95.9,5.0 0 idle .62,97.2,5.0", f"{GHOST} fists -.55,95.9,5.0 0 idle .62,97.2,5.0", f"{HARE} pan 1.8,95.9,5.0 0 idle .62,97.2,5.0", f"{BAT} fists .62,101.5,5.0 0 cheer cam"], cam="room", eye=[.05, 96.75, 9.0, .05, 96.75, 8.6], to=[.05, 97.0, 5.0], fov=50, hide=NOBODY, skip=12)
# they get each other up: one lies there, the other takes the hand (you see it from the side)
act("u-up", L0, 9, "0,95.9,8.4", "friend0", 3.2, [c.replace("52.2,95.9,0", "~.15,0,1.15") for c in UP], [f"{GREEN} fists 1.2,95.9,4.4 0 idle me", f"{BAT} fists -1.6,95.9,3.9 0 cheer me"], ["fists"], warm=1.6, hide=CUFF, skip=12, fov=84)
# second looks: they come running to you, and the gap with their faces to us
def join(x, z): return [f"r.05 friend 0 run {x - 1.0:.2f},0,{z + 2.0:.2f} 6", f"r.0 friend 1 run {x + .15:.2f},0,{z + 1.55:.2f} 6", f"r.2 friend 2 run {x + 1.15:.2f},0,{z + 2.2:.2f} 6", f"r.3 friend 3 run {x + .3:.2f},0,{z + 3.3:.2f} 6", "r.95 friend 1 does cheer", "r1.1 friend 0 does wave", "r1.3 friend 2 does dance", "r1.4 friend 3 does wave", f"r1.0 confetti {x},2.6,{z + 3} 160 5"]
def come(x, z): return [f"{HARE} pan {x - 1.6:.2f},0,{z + 7.0:.2f} 0 idle me", f"{SPARK} micdrop {x + .1:.2f},0,{z + 7.4:.2f} 0 idle me", f"{GHOST} fists {x + 1.7:.2f},0,{z + 7.2:.2f} 0 idle me", f"{GREEN} axe {x + .4:.2f},0,{z + 9.0:.2f} 0 idle me"]
act("u-join5", L5, 3, "-5,0,95", "-4.6,1.4,101", 3.2, join(-4.9, 95), come(-4.9, 95), [], fov=74, hands="wave", hide=CUFF, skip=12)
act("u-join6", L6, 3, "1.6,0,92", "~0,1.45,4", 3.2, join(1.6, 92), come(1.6, 92), [], fov=74, hands="wave", hide=CUFF, skip=12)
act("u-gap2", L0, 9, "0,95.9,-12", "0,96,0", 3.4, GAP, [f"{GREEN} axe -1.75,95.9,5.0 0 idle cam", f"{GHOST} fists -.55,95.9,5.0 0 idle cam", f"{HARE} pan 1.8,95.9,5.0 0 idle cam", f"{BAT} fists .62,101.5,5.0 0 cheer cam"], cam="room", eye=[.05, 96.6, 8.9, .05, 96.6, 8.5], to=[.05, 97.05, 5.0], fov=50, hide=NOBODY)
SHOTS["u-join"] = {**{a: b for a, b in SHOTS["u-join5"].items() if a != "skip"}, "id": "u-join"}
SHOTS["u-stage2"] = {**{a: b for a, b in SHOTS["u-stage"].items() if a != "skip"}, "id": "u-stage2"}
SHOTS["u-up2"] = {**{a: b for a, b in SHOTS["u-up"].items() if a != "skip"}, "id": "u-up2"}


if __name__ == "__main__":
    if sys.argv[1] == "--list":
        for s in SHOTS.values():
            print(f"{s['id']:16} {s['floor']:18} beat {s['beat']:2} {s['cam']:5} {s['seconds']} s")
        print(len(SHOTS), "shots", sum(s["seconds"] for s in SHOTS.values()), "s")
    else:
        ids = pick(sys.argv[2:])
        json.dump(dict(shots=[SHOTS[i] for i in ids]), open(sys.argv[1], "w"), indent=1)
        print(len(ids), "shots:", " ".join(ids))
