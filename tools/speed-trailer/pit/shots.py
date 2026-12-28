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
BODY = "Jacket,ChestPlate,LThigh,LShin,LBoot,RThigh,RShin,RBoot,Belt"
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
trio("a-shark", "loanshark", 5, **E, beat=6, me="1,0,72.5", bag=["gun:vec"], cues=["0.1 spawn loanshark foe1 me 0"], face_wait="act:loanshark:tell", most=10)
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

def pick(names):
    out = []
    for n in names:
        got = list(SHOTS) if n == "all" else fnmatch.filter(SHOTS, n)
        if not got:
            raise SystemExit("no shot " + n)
        out += [g for g in got if g not in out]
    return sorted(out, key=list(SHOTS).index)


if __name__ == "__main__":
    if sys.argv[1] == "--list":
        for s in SHOTS.values():
            print(f"{s['id']:16} {s['floor']:18} beat {s['beat']:2} {s['cam']:5} {s['seconds']} s")
        print(len(SHOTS), "shots", sum(s["seconds"] for s in SHOTS.values()), "s")
    else:
        ids = pick(sys.argv[2:])
        json.dump(dict(shots=[SHOTS[i] for i in ids]), open(sys.argv[1], "w"), indent=1)
        print(len(ids), "shots:", " ".join(ids))
