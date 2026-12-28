"""The edit of the store film, version 5 (0.5.6): version 4 with more flying (eight tracks), five arenas with five weapons, and a part of its own for who you play with. A beat is .375 s = 22.5 frames (TAKE IT BACK, 160 bpm); the races are cut on the beats of CONGA LINE (132 bpm), each C = 1.2121 beats of the film.
c(clip, second, beats, ...) starts a clip at that second; on(clip, second, beats, before) puts that second of the clip (a blow) onto a beat, `before` beats after the cut.
What was asked for and what was done: deliverables/trailer-056/v5/LOG.md. The cuts before: edit_v1.py to edit_v4.py."""
import music

C = music.CONGA


def c(clip, at_s, beats, **k):
    return dict(clip=clip, at_s=at_s, beats=beats, **k)


def on(clip, hit_s, beats, before=1, **k):
    return c(clip, max(0, hit_s - before * .375 * k.get("speed", 1)), beats, **k)


VERSION = "v5"
FOLDER = "trailer-056"    # deliverables/<FOLDER>/<VERSION>; clips and mix stay in deliverables/trailer-055
SONG_GAIN = .8
OPEN = [  # 0-16: a hit in the first half second; the boss swats a friend beside you; then his face: he has the song
    c("v-bar", .08, 5),
    c("p-big3", .98, 2.68), c("p-big3", 2.118, 2.32),   # the pictures in which the arm goes through your head are out
    c("p-hush2-face", 1.42, 6),
]
PIT = [  # 16-80: the campaign, one joke each, a friend in nearly every one
    c("p-run3", .35, 9),                         # 16: four friends run away from a foot; the name on beat 22
    on("p-bag4", .867, 3, 1),                    # 25: level 1, the bag jumps at you and is hit like a ball
    on("l-bside-fp", 1.37, 5, 1),                # 28: the toad in the jukebox gets the guitar; on the gang's shout
    on("s-twoimps-fp", 3.13, 6, 3, guns=5),      # 33: level 2, the fridge
    on("p-chef3", .967, 6, 2, zoom=(1.2, 1.24), pan=(-1, .1)),   # 39: the cleaver misses a friend, you cut the same arm off
    on("p-hug3", 1.783, 8, 4),                   # 45: the bear has him; two blows of the guitar and he is out, on his feet
    on("p-tape2", 1.0, 3, 2),                    # 53: level 3, a spider in your face, and the pan
    on("p-bite6h", 1.66, 6, 4),                  # 56: level 6, the foot bites you; a friend and his shovel
    on("p-troll2-axe", .88, 6, 2),                   # 62: level 7, the toll
    c("n7-ride", .3, 4),                         # 68: the way there: on the dragon's back
    c("n8-jam2", 2.17, 8, guns=1, fx=[("car_crash", 3.72, -9), ("HandsWeapons/dual-uzis-mag_insert-1.wav", 5.1, -10), ("HandsWeapons/dual-uzis-mag_insert-0.wav", 6.2, -8)]),   # 72: level 8: into the taxi's mouth, it spits a car at you, a new magazine
]
K = 80
BREATH = [on("p-conga6", 3.0, 9, 8)]             # 80-89: silence. He listens, bends down to you, and his fists land on the drop: dust, and your friend is gone
R = 88
RACES = [  # nobody shoots, the sword is in every hand; eight tracks
    c("q-mouth", 1.915, 5 * C - 1),              # 0: the teeth on beat 3
    c("f-dive4", 1.0, 4 * C),                      # 5: CEASEFIRE: out of the bomber, and the ground comes up
    c("q-car", .55, 4 * C),                      # 9: she passes you: 4th
    c("f-four", .75, 4 * C),                     # 13: SOUNDHOLE: four of you, wing to wing, down the neck of a guitar
    c("f-faces", 1.62, 3 * C),                   # 17: and from the front
    c("f-bank", .35, 3 * C),                      # 20: STAR JAR: the horizon stands on its side
    c("q-dragon8", .9, 3 * C, zoom=(1.08, 1.14), pan=(.3, 0)),                  # 23: your own wings, he beside you, the jaws ahead
    c("f-wings2", .55, 4 * C),                   # 26: TAPE DECK, from the front, much too close
    c("f-under", .2, 4 * C),                     # 30: UNDERPASS: the jets, and into the eye
    on("q-cut-j", 1.235, 6 * C, 2 * C),          # 34: you cut him on beat 2, he spins out: two rolls in a second and a half: 3rd
    c("q-king", .915, 2 * C),                    # 40
]
A = R + 42 * C                                   # 138.9
ARENAS = [  # on your own feet: five arenas, five weapons. The gang shouts on A + 16 and A + 32
    on("b-quarry11", 1.5, 8, 4, arena="vec", zoom=(1.05, 1.05), pan=(1, 0)),   # 0: THE QUARRY
    on("b-rec2", 1.5, 7, 2, arena="records", light=1.5),    # 8: NO VACANCY: records; hits on 10, 12, 14
    on("b-axe3", 1.5, 6, 1, arena="axe", light=1.35),       # 15: GREEN ROOM: the guitar; 16, 18, 20
    on("b-mate5", 1.5, 7, 2, arena="drum12"),    # 21: AMP SKY: a friend beside you takes the first; 23, 25, 27
    on("b-shirt9", 1.6, 8, 2, arena="shirtgun", light=1.6, dry=3.7),           # 28: HOT WAX; 30, 34
]
P = A + 36                                       # 174.9
PLAY = [  # who you play with
    c("u-stage2", .2, 5, light=1.3),                     # 0: PLAY TOGETHER
    c("u-join", .25, 7, light=1.15),                      # 5: they come running
    c("u-up2", 1.05, 5),                         # 12: your friend gets you up and shouts into your face
    on("u-gap2", 1.47, 7, 3),                    # 17: an empty place, and somebody falls into it on 20
]
H = P + 24                                       # 198.9
END = [
    c("p-hush4", .2, 5),                         # "Stop that!", and two go on playing behind his back
    on("p-song3", .53, 5, 1),                    # what he stole comes out of him again
    on("p-five2", .80, 6, 2),                    # the high five, the game's own: on the first beat of the last chorus
    c("LOGO", 0, 10.66),
]
F = H + 12                                       # 210.9: the high five
L = F + 4                                        # 214.9: the name
EDIT = OPEN + PIT + BREATH + RACES + ARENAS + PLAY + END
TITLES = [("say_song", 6.7, 3.27), ("stole", 10.4, 5.6), ("pit", 16, 5.7), ("name", 22, 3), ("say_chef", 39.15, 3.7), ("race", R + 1.4 * C, 3.6 * C), ("place4", R + 9 * C + 1.0, 3.4), ("friends", R + 13 * C, 7 * C), ("place3", R + 36 * C + 1.2, 4 * C - 1.4), ("fight", A, 7),
          ("together", P, 5), ("rooms", P + 5, 7), ("voice", P + 12, 5), ("say_friend", P + 13.6, 3.2), ("bots", P + 17, 7),
          ("say_stop", H + .15, 4.6), ("endcard", L, 10.66), ("say_bye", L + 1.4, 5.4)]


def cut_beats():
    b, out = 0, []
    for e in EDIT:
        out.append(b)
        b += e["beats"]
    return out + [b]


music.PLAN[:] = [
    (0, "back", 20, 16, 1.0, 1.0, .9, .9),       # the end of the verse runs into
    (16, "back", 24, 32, 1.0, 1.0, 1.0, 1.0),    # the chorus: CO-OP CAMPAIGN; the gang shouts on beat 28
    (48, "back", 40, 32, 1.0, 1.05, .95, .8),    # riff and second verse: room for the jokes
    (R, "conga", 20, 42, 1.0, 1.0, 1.0),         # the drums of KING CONGA's own race, in one piece
    (A, "back", 51, 36, 1.0, 1.0, 1.0, 1.0),     # one bar of run-up, then the second chorus; the shouts on A + 16 and A + 32
    (P, "back", 66, 24, 1.0, 1.0, 1.0, 1.0),     # the drums build for two bars, then the gang sings, straight into
    (H, "back", 72, 8, 1.0, 1.0, 1.0, .8),
    (H + 8, "back", 73, 4, .9, 1.0, .9, 0), (H + 8, "back", 74, 4, 0, 0, 0, 1.0),  # the gang alone, with the band left under it
    (F, "back", 76, 12, 1.0, 1.0, 1.0, 1.0),     # the last chorus, on the high five
]
music.END_BEAT = L + 8
music.TAILS[:] = [(K, -1.5)]                     # song 1 ends on its last chord, which rings into the silence
music.LIFT[:] = [(49.3, 57.3, 3), (P, P + 4, 3.5), (P + 4, P + 8, 2), (P + 8, H - .5, 1.5), (H + 6, H + 8, 1.5)]
music.quiet[:] = [(R + 2.5 * C, R + 3 * C, -6), (R + 35.5 * C, R + 36 * C, -7), (A - .5, A, -7), (A + 15.5, A + 16, -8), (A + 33.5, A + 34, -9), (P - .5, P, -9), (H + 5.4, H + 6, -9), (F - .5, F, -7)]

DUCK = dict(duck=6)
LOW = dict(lp=5200)                              # wind without its hiss
HIT = dict(hit=1)
SOUNDS = [
    ("pan_hit", 1.03, -3, dict(hit=1, rate=1.7)), ("armor_tink", 1.03, -9, HIT), ("pan_return", 1.05, -9, HIT),   # the first pan rings
    ("volume_up", 6.7, -16),
    ("h_04_song", 6.7, -.5, dict(duck=6, dip=9)),                # "Your song was too loud. I cut it up."
    *[(f"sticker_slap_{1 + k % 3}", at, db) for k, (at, db) in enumerate(((10.4, -9), (16, -11), (22, -8), (R + 1.4 * C, -11), (R + 9 * C + 1, -9), (R + 13 * C, -8), (R + 36 * C + 1.2, -9), (A, -10), (L + .1, -9)))],   # a card arrives
    ("riff_landing_1", 22, -11), ("star_1", 22.1, -14),          # the name
    ("boom", 7.68, -7),                           # the arm hits a friend
    ("fan_cheer", 16.1, -17),
    ("shovel_hit", 26, -5, HIT),
    ("boom", 41, -3, HIT), ("cb_arm_do_slam", 41, -3, HIT),      # the cleaver has weight
    ("b_cordonbleugh_in", 39.15, -1, dict(duck=8, dip=11)),      # "Tonight's special is you!"
    ("axe_hit", 43, 1.5, dict(hit=1, press=8)), ("axe_slam", 43, 0, HIT), ("car_crash", 43, -3, HIT), ("boom", 43, -5, HIT), ("cb_arm_hurt", 43, -5, HIT),
    ("axe_hit", 47, -1, dict(hit=1, press=6)), ("boom", 47, -7, HIT), ("sircuddles_hurt", 47.1, -7),
    ("axe_hit", 49, 1.5, dict(hit=1, press=8)), ("axe_slam", 49, 0, HIT), ("boom", 49, -3, HIT), ("wokstar_do_cut3", 49, -5, HIT), ("sircuddles_hurt", 49.1, -5), ("crowd_cheer_3", 50.9, -14),
    ("pan_hit", 55, 0, dict(hit=1, rate=1.5, press=5)), ("pan_hit", 55, -2, dict(hit=1, take=1)), ("tapeworm_hurt", 55.1, -9),
    ("angler_snap", 58.25, -8), ("boom", 58.25, -10, HIT),
    ("shovel_hit", 60, -1, dict(hit=1, press=6)), ("boom", 60, -7, HIT), ("blister_squeak", 60.1, -7),
    ("axe_hit", 64, -4, HIT), ("counter_bell", 64.05, -5), ("boom", 64, -8, HIT), ("counter_bell", 65.75, -4), ("crowd_cheer_3", 66.2, -14),
    ("kit_crash", K, -5, HIT),                                   # song 1 ends
    ("cold_wind", K + 1, -28, dict(cut=2.6)), ("kingconga_tell", K + .6, -14, dict(take=0)), ("stone_land", K + 2.1, -12, HIT),      # no music: he listens, his hand comes down beside you,
    ("kingconga_hurt", K + 3.3, -7, dict(take=0, rate=1.45)),    # "hm?"
    ("drum_rise", K + 4.3, -12, dict(skip=1.35, cut=1.2)), ("kingconga_tell", K + 4.8, -9, dict(take=1, cut=1.05)),                                     # his arms go up, the drums roll
    ("boom", R, 1, HIT), ("stone_land", R, -2, HIT), ("fpv_explode", R, -6, HIT),
    # RACE ON WINGS
    ("boost_ring", R + 2 * C, -8), ("hz_gust", R + 2.2 * C, -11, LOW), ("angler_snap", R + 3 * C, -8), ("boom", R + 3 * C, -9), ("boost_ring_1", R + 4.6 * C, -13),
    ("hz_gust", R + 5.1 * C, -9, LOW), ("moptop_do_whirl", R + 5.4 * C, -17, dict(rate=.6, lp=3000)), ("boost_ring", R + 5.9 * C, -10),                                                   # the dive
    ("hz_gust", R + 9.3 * C, -13, LOW), ("groove_rival_1", R + 9.6 * C, -19, dict(lp=4200)), ("boost_ring_1", R + 11 * C, -9), ("warp_go_1", R + 11.6 * C, -13, LOW),
    ("jet_burst_1", R + 13 * C, -11, LOW), ("crowd_cheer_1", R + 13.3 * C, -15), ("groove_rival_1", R + 14.2 * C, -17, dict(lp=4200)), ("boost_ring_1", R + 15 * C, -11), ("hz_gust", R + 17 * C, -10, LOW), ("jet_burst_1", R + 18.5 * C, -13, LOW),   # four of you
    ("hz_gust", R + 20 * C, -8, LOW), ("boost_ring", R + 21.6 * C, -10),
    ("jet_burst_1", R + 23 * C, -13, LOW), ("alleygator_tell", R + 24 * C, -12), ("angler_growl", R + 25 * C, -13),
    ("hz_gust", R + 26 * C, -11, LOW), ("groove_rival_1", R + 27 * C, -16, dict(lp=4200)), ("boost_ring_1", R + 28 * C, -13),
    ("warp_go_1", R + 30.55 * C, -5, LOW), ("jet_burst_1", R + 30.6 * C, -7, LOW), ("boom", R + 30.6 * C, -7), ("hz_gust", R + 32 * C, -8, LOW),                                      # the jets, and into the eye
    ("cleaver_swing_hard", R + 35.7 * C, -8), ("nigiri_do_cut2", R + 36 * C, 0, dict(hit=1, press=6)), ("discjockey_do_slice", R + 36 * C, -5, HIT), ("braid_cut", R + 36 * C, -7, HIT), ("warp_smash_1", R + 36 * C, -9, HIT), ("crowd_cheer_1", R + 36.5 * C, -11),
    ("moptop_do_whirl", R + 36 * C + .4, -8, dict(rate=1.25)), ("moptop_do_whirl", R + 36 * C + 1.5, -9, dict(rate=1.05)), ("moptop_do_whirl", R + 36 * C + 2.9, -11, dict(rate=.85)),   # he spins
    ("conga_slap", R + 40.1 * C, -7), ("hz_gust", R + 40.6 * C, -10, LOW), ("conga_slap", R + 41.4 * C, -6), ("boom", R + 41.4 * C, -8),
    # FIGHT YOUR FRIENDS
    ("kit_crash", A, -5, HIT), ("riff_landing_2", A, -10), ("boom", A, -5, HIT), ("wave_start_1", A, -14), ("boom", A + 4, -6, HIT), ("star_1", A + 4.1, -11), ("boom", A + 7, -7, HIT), ("star_1", A + 7.1, -13),
    *[x for k, at in enumerate((10, 12, 14)) for x in (("boom", A + at, -6, HIT), ("discjockey_do_slice", A + at, -6, dict(hit=1, take=k)), (f"star_{1 + k % 2}", A + at + .1, -12))],                     # the records
    *[x for k, at in enumerate((16, 18, 20)) for x in (("axe_swing_hard", A + at - .7, -11, dict(take=k)), ("axe_hit", A + at, -2 if k == 0 else -4, dict(hit=1, press=4, take=k)), ("axe_slam", A + at, -7, dict(hit=1, take=k)), ("boom", A + at, -8, HIT))],   # the guitar
    ("star_2", A + 16.1, -10), ("crowd_cheer_1", A + 16.6, -13),
    *[x for k, at in enumerate((23, 25, 27)) for x in (("boom", A + at, -5, HIT), (f"star_{1 + k % 2}", A + at + .1, -12))], ("crowd_cheer_3", A + 25.4, -14),                                            # you and your friend
    ("boom", A + 30, -4, HIT), ("shirtgun_burst", A + 30, -5), ("star_1", A + 30.1, -11), ("shirtgun_burst", A + 34, -2),
    ("boom", A + 34, 2, dict(hit=1, press=4)), ("kill_confirm_head_0", A + 34, -3), ("fpv_explode", A + 34, -3, HIT), ("star_2", A + 34.1, -8), ("pedal_hit_2", A + 34, -4, HIT),
    # PLAY TOGETHER
    ("sticker_slap_1", P, -7), ("riff_landing_1", P, -9), ("fan_cheer", P + .2, -10), ("crowd_cheer_2", P + 1, -12),
    ("sticker_slap_2", P + 5, -8), ("sticker_slap_3", P + 5.22, -10), ("crowd_cheer_3", P + 7.6, -10), ("fan_cheer", P + 8, -14),
    ("sticker_slap_1", P + 12, -8), ("sticker_slap_2", P + 12.22, -10), ("pan_return", P + 12.4, -12, HIT), ("friend_up", P + 13.6, -7.5, dict(duck=4, dip=9)), ("crowd_cheer_1", P + 16.2, -13),   # "Get up! One more!"
    ("sticker_slap_3", P + 17, -8), ("sticker_slap_1", P + 17.22, -10), ("boom", P + 20, -5, HIT), ("stone_land", P + 20, -9, HIT), ("star_2", P + 20.1, -10), ("crowd_cheer_2", P + 20.3, -9),
    # the end
    ("h_12_stop", H + .15, -2, dict(duck=5, dip=10)),          # "Stop that. Stop that at once."
    ("boom", H + 6, 0, HIT), ("kit_crash", H + 6, -7, HIT), ("riff_landing_2", H + 6, -7), ("crowd_cheer_2", H + 6.6, -10), ("fan_cheer", H + 8.2, -13),
    ("boom", F, -9, HIT), ("star_2", F + .1, -12), ("crowd_cheer_1", F + .4, -11), ("fan_cheer", F + 2, -14),
    ("riff_landing_1", L, -9), ("h_f8_12_bye", L + 1.3, -3, DUCK),                    # "Come back. Bring more noise."
    ("pan_hit", L + 8, -1, dict(hit=1, press=5)), ("hit", L + 8, -4, HIT), ("glass_crack", L + 8.3, -9),
]


if __name__ == "__main__":
    b = 0
    for e in EDIT:
        print(f"{b:6.2f}  {b * .375:6.2f} s  {e['clip']:16} {e['at_s']:.2f} s to {e['at_s'] + e['beats'] * .375:.2f}, {e['beats']:.2f} beats")
        b += e["beats"]
    print(round(b, 2), round(b * .375, 2), "s")
