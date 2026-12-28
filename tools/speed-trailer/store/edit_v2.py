"""The edit of the store film, version 2. A beat is .375 s = 22.5 frames (TAKE IT BACK, 160 bpm); the races are cut on the beats of CONGA LINE (132 bpm), each C = 1.2121 beats of the film.
c(clip, second, beats, ...) starts a clip at that second; on(clip, second, beats, before) puts that second of the clip (a blow) onto a beat, `before` beats after the cut.
Plan and what each review asked for: deliverables/trailer-055/LOG.md."""
import music

C = music.CONGA


def c(clip, at_s, beats, **k):
    return dict(clip=clip, at_s=at_s, beats=beats, **k)


def on(clip, hit_s, beats, before=1, **k):
    return c(clip, max(0, hit_s - before * .375 * k.get("speed", 1)), beats, **k)


VERSION = "v2"
SONG_GAIN = .8
OPEN = [  # 0-16: a hit in the first half second; the boss swats a friend beside you; then his face: he has the song
    c("v-bar", .08, 5),
    c("p-big3", .98, 2.68), c("p-big3", 2.10, 2.32),   # the pictures in which the arm goes through your head are out
    c("p-hush2-face", 1.42, 6),
]
PIT = [  # 16-80: the campaign, one joke each, a friend in every second one
    c("p-run3", .35, 8),                         # 16: four friends run away from a foot
    on("p-bag3", .867, 4, 2),                    # 24: level 1, the bag jumps at you and is hit like a ball
    on("l-bside-fp", 1.37, 5, 1),                # 28: the toad in the jukebox gets the guitar; on the gang's shout
    on("s-twoimps-fp", 3.13, 6, 3, guns=5),      # 33: level 2, the fridge
    on("p-chef3", .967, 7, 2),                   # 39: the cleaver misses a friend, you cut the same arm off
    on("p-hug2", 1.117, 7, 3),                   # 46: the bear has him, you get him out
    c("a-tape-fp", 3.17, 4),                     # 53: level 3, a spider in your face
    c("n4-angler", .55, 3, guns=2, light=1.25),  # 57: level 4
    c("p-bite", .22, 9),                         # 60: level 6, the foot has you; a friend and his shovel
    c("n7-ride", 4.85, 4, fx=[("bell_ring", 1.4, -7), ("bell_ring", 3.2, -13)]),  # 69: level 7
    c("n8-jam2", 2.17, 7, guns=1, fx=[("car_crash", 3.72, -9), ("HandsWeapons/dual-uzis-mag_insert-1.wav", 5.1, -10), ("HandsWeapons/dual-uzis-mag_insert-0.wav", 6.2, -8)]),   # 73: level 8: into the taxi's mouth, it spits a car at you, a new magazine
]
BREATH = [on("p-conga4", 3.0, 8, 8)]  # 80-88: silence. He listens, bends down to you, and his fists land on the cut
R = 88
RACES = [  # nobody shoots; one rival all the way
    c("r-mouth-fp", 1.54, 5 * C),                # the teeth on beat 3
    c("r-car", .55, 4 * C),                      # she passes you: 4th
    c("r-dragon2", .12, 4 * C),                  # neck and neck
    c("r-cut", .21, 4 * C),                      # you cut her down on beat 2: 3rd
    c("r-king2", 1.0, 3 * C),
]
A = R + 20 * C                                   # 112.24
ARENAS = [  # one opponent, who shoots back, in the air; the last shot lands on the gang's shout
    c("a3-in", .05, 7, arena="uzis"),
    c("a3-bot", .25, 6, arena="uzis"),
    on("a5-win", 1.12, 7, 3, arena="uzis"),
]
H = A + 20                                       # 132.24
END = [
    c("p-hush4", .2, 5),                         # "Stop that!", and two go on playing behind his back
    c("p-up", .36, 5),
    on("p-five", .80, 7, 2, zoom=(1.0, 1.07), pan=(0, -.3)),                     # the high five: on the first beat of the last chorus
    c("p-group", 1.45, 3),
    c("LOGO", 0, 10.66),
]
F = H + 12                                       # 144.24: the high five
L = H + 20                                       # 152.24: the name
EDIT = OPEN + PIT + BREATH + RACES + ARENAS + END
GAP1 = dict(gap=1)
TITLES = [("stole", 10.4, 5.6, GAP1), ("pit", 16, 6, GAP1), ("race", R + 1.6 * C, 3.4 * C, GAP1), ("place4", R + 5 * C + 1.0, 3.4), ("place3", R + 13 * C + 3.5, 2.4), ("arena", A, 6, GAP1), ("endcard", L, 10.66)]

music.PLAN[:] = [
    (0, "back", 20, 16, 1.0, 1.0, .9, .9),       # the end of the verse runs into
    (16, "back", 24, 32, 1.0, 1.0, 1.0, 1.0),    # the chorus: CO-OP CAMPAIGN; the gang shouts on beat 28
    (48, "back", 40, 32, 1.0, 1.05, .95, .8),    # riff and second verse: room for the jokes
    (R, "conga", 44, 20, 1.0, 1.0, 1.0),         # the drums of KING CONGA's own race
    (A, "back", 51, 20, 1.0, 1.0, 1.0, 1.0),     # one bar of run-up, then the second chorus; the shout on A + 16
    (H, "back", 72, 8, 1.0, 1.0, 1.0, .8),
    (H + 8, "back", 73, 4, .9, 1.0, .9, 0), (H + 8, "back", 74, 4, 0, 0, 0, 1.0),  # the gang alone, with the band left under it
    (F, "back", 76, 16, 1.0, 1.0, 1.0, 1.0),     # the last chorus, on the high five
]
music.END_BEAT = L + 8
music.quiet[:] = [(R + 2.5 * C, R + 3 * C, -6), (R + 14.5 * C, R + 15 * C, -6), (A + 15.5, A + 16, -7), (F - .5, F, -7)]

DUCK = dict(duck=6)
LOW = dict(lp=5200)                              # wind without its hiss
SOUNDS = [
    ("volume_up", 6.7, -16),
    ("h_04_song", 6.7, -.5, dict(duck=6, dip=9)),                # "Your song was too loud. I cut it up."
    *[(f"sticker_slap_{1 + k % 3}", at + .22 * k, db) for at, n, db in ((10.4, 6, -11), (16, 4, -13), (16.6, 1, -11), (17, 1, -11), (R + 1.6 * C, 4, -13), (R + 5 * C + 1, 1, -9), (R + 13 * C + 3.5, 1, -9), (A, 4, -13), (L + .1, 1, -9), (L + .35, 1, -9), (L + .6, 1, -9)) for k in range(n)],   # the letters
    ("boom", 7.68, -7),                           # the arm hits a friend
    ("fan_cheer", 16.1, -17),
    ("shovel_hit", 26, -6, dict(hit=1)),
    ("boom", 41, -3, dict(hit=1)), ("cb_arm_do_slam", 41, -3, dict(hit=1)),       # the cleaver has weight
    ("b_cordonbleugh_in", 39.15, -1, dict(duck=8, dip=11)),  # "Tonight's special is you!"
    ("axe_hit", 43, 0, dict(hit=1)), ("axe_slam", 43, -3, dict(hit=1)), ("boom", 43, -9, dict(hit=1)),
    ("shovel_hit", 65.3, -4, dict(hit=1)), ("boom", 65.3, -10, dict(hit=1)), ("crowd_cheer_3", 66.2, -14),
    ("cold_wind", 80, -27, dict(cut=3.0)), ("kingconga_tell", 80.4, -13, dict(take=0)), ("stone_land", 82.1, -12, dict(hit=1)),      # no music: he listens, his hand comes down beside you,
    ("drum_rise", 84.3, -12, dict(skip=1.35)), ("kingconga_tell", 84.8, -9, dict(take=1)),                                         # his arms go up, the drums roll
    ("boom", R, 0, dict(hit=1)), ("stone_land", R, -5, dict(hit=1)),
    # RACE ON WINGS
    ("boost_ring", R + 2 * C, -8), ("hz_gust", R + 2.2 * C, -11, LOW), ("angler_snap", R + 3 * C, -8), ("boom", R + 3 * C, -9), ("boost_ring_1", R + 4.6 * C, -13),
    ("hz_gust", R + 5.3 * C, -9, LOW), ("groove_rival_1", R + 5.6 * C, -12), ("boost_ring_1", R + 7 * C, -8), ("warp_go_1", R + 7.6 * C, -13, LOW),
    ("jet_burst_1", R + 9 * C, -13, LOW), ("alleygator_tell", R + 9.5 * C, -14), ("hz_gust", R + 11.4 * C, -11, LOW),
    ("cleaver_swing_hard", R + 14.7 * C, -7), ("warp_smash_1", R + 15 * C, -5, dict(hit=1)), ("pedal_hit_1", R + 15 * C, -8, dict(hit=1)), ("crowd_cheer_1", R + 15.4 * C, -11), ("boost_ring_2", R + 16.4 * C, -9),
    ("conga_slap", R + 17 * C, -8), ("hz_gust", R + 18.2 * C, -9, LOW), ("conga_slap", R + 18.5 * C, -6), ("boom", R + 18.5 * C, -8), ("boost_ring", R + 19.5 * C, -9),
    # ARENA FIGHTS
    ("wave_start_1", A, -14),
    # the end
    ("h_12_stop", H + .15, -2, dict(duck=5, dip=10)),          # "Stop that. Stop that at once."
    ("hz_gust", H + 7.2, -15, LOW), ("grab", H + 7.3, -9), ("fan_cheer", H + 8.6, -14),
    ("pedal_hit_2", F, -4, dict(hit=1)), ("hit", F, -3, dict(hit=1)), ("star_2", F + .1, -10), ("boom", F, -8, dict(hit=1)), ("crowd_cheer_2", F + .2, -10), ("crowd_cheer_1", F + 5, -12),
    ("riff_landing_1", L, -9), ("h_f8_12_bye", L + 1.3, -3, DUCK),                    # "Come back. Bring more noise."
    ("pan_hit", L + 8, -1, dict(hit=1)), ("hit", L + 8, -4, dict(hit=1)), ("glass_crack", L + 8.3, -9),
]


if __name__ == "__main__":
    b = 0
    for e in EDIT:
        print(f"{b:6.2f}  {b * .375:6.2f} s  {e['clip']:16} {e['at_s']:.2f} s, {e['beats']:.2f} beats")
        b += e["beats"]
    print(b, b * .375)
