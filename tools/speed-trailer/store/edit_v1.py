"""The edit of the film about THE PIT. A beat is .375 s = 22.5 frames; song and beats: music.py, plan: deliverables/trailer-055/LOG.md.
c(clip, second, beats, ...) starts a clip at that second; on(clip, second, beats, before) puts that second of the clip (a blow) onto a beat, `before` beats after the cut."""


def c(clip, at_s, beats, **k):
    return dict(clip=clip, at_s=at_s, beats=beats, **k)


def on(clip, hit_s, beats, before=1, **k):
    return c(clip, max(0, hit_s - before * .375 * k.get("speed", 1)), beats, **k)


VERSION = "v1"
SONG_GAIN = .8
OPEN = [  # 0-16: a hit in the first half second, a friend beside you, then what it is about
    c("v-bar", .08, 5),
    c("f-bridge", 2.2, 4),
    c("f-tower", 1.0, 7),
]
PIT = [  # 16-80: THE PIT, levels 0 to 8, one joke each: it threatens, you do something, it reacts
    c("f-run", 3.72, 6),
    on("t-shovel", .98, 6, 2),                   # 22: level 1, the trash is alive, and so are the socks in it
    on("l-bside-fp", 1.37, 5, 1),                # 28: the toad in the jukebox gets the guitar; on the gang's shout
    on("g-c-cold-fp", 1.33, 6, 2),               # 33: level 2, the fridge opens its door and comes for you
    c("f-chef", 4.25, 6),                        # 39: "Tonight's special is you!", four friends, and the cleaver comes down
    c("h-a-shark-fp", 1.86, 4),                  # 45: level 3
    c("n4-angler", 1.0, 5),                      # 49: level 4, under water, a friend on either side
    on("n5-bar", 3.4, 5, 4),                   # 54: level 5, the cocktails run at you, the pan with the pig's face answers
    c("n5-nova", 2.0, 3),                        # 59: level 5
    c("n6-rink", 2.05, 7),                       # 62: level 6, a friend shoots beside you, the foot turns round and comes
    c("n7-ride", 6.0, 5),                        # 69: level 7
    c("i-n8-jam", 2.25, 6),                      # 74: level 8, into the taxi's mouth until its tongue hangs out
]
BREATH = [c("f-conga", 2.3, 8)]  # 80-88
RACES = [  # 88-112: nobody shoots; you overtake
    c("o-side", 2.72, 6),
    c("o-boots-fp", 1.4, 5),
    c("o-bomber", 1.7, 5),
    c("o-cows", .5, 4),
    c("o-cage-fp", 2.2, 4),
]
ARENAS = [  # 112-128
    c("k-fly-spillway", 1.7, 5, fx=[("uzis", 2, -14), ("uzis", 2.25, -14), ("uzis", 2.5, -14)]),
    c("k-face-quarry", 4.5, 3),
    on("k-night-quarry", 1.87, 5, 4, fx=[("m1014", 3.95, -8), ("m1014", 4.75, -9)]),  # on the gang's shout
    c("k-night-no-vacancy", .72, 3, fx=[("tec9", 1.3, -12), ("tec9", 1.55, -12), ("tec9", 1.8, -12), ("tec9", 2.05, -12)]),
]
BUILD = [  # 128-144: all of it, faster; from 140 the band is gone
    c("c-dog-fp", .7, 2), c("o-dam-fp", 3.2, 2), c("i-n8-conga", 1.9, 2), c("k-chase-screamline", .8, 2), c("h-a-tick-fp", 4.05, 2), c("o-flowers", 2.6, 2),
    c("a-tape-fp", 3.2, 2), c("c-wok-fp", 3.75, 2),
]
FRIENDS = [c("f-end0", 3.5, 6), c("v-end", 1.9, 6)]  # 144-156
END = [c("LOGO", 0, 12)]  # 156-168
EDIT = OPEN + PIT + BREATH + RACES + ARENAS + BUILD + FRIENDS + END
TITLES = [("stole", 9.5, 6), ("pit", 16, 6), ("race", 88, 5), ("arena", 112, 5), ("endcard", 156, 12)]
DUCK = dict(duck=6)
SOUNDS = [
    ("h_04_song", 8.2, -4, DUCK),               # "Your song was too loud. I cut it up."
    ("fan_cheer", 16.1, -15),
    ("b_cordonbleugh_in", 39.2, -2, dict(duck=8, dip=11)),  # "Tonight's special is you!"
    ("glider_open", 87.6, -10), ("boost_ring", 93.6, -14), ("boost_ring", 98.6, -14), ("boost_ring", 103.6, -14), ("boost_ring", 107.6, -14),
    ("hz_gust", 88.2, -15), ("momentum_hit", 91, -16), ("warp_go_1", 94, -15), ("hz_gust", 99.1, -15), ("crowd_cheer_3", 104, -17), ("hz_gust", 108.2, -15), ("momentum_hit_1", 110, -16),
    ("boost_ring_1", 130.1, -14), ("boost_ring_2", 138.1, -15),
    ("wave_start_1", 112, -14),
    ("h_12_stop", 137.4, -2, dict(duck=9, dip=12)),            # "Stop that. Stop that at once." The band stops; the gang does not.
    ("crowd_cheer_1", 144, -11), ("fan_cheer", 145.5, -12), ("crowd_cheer_2", 150, -11), ("crowd_roar", 155.6, -13),
    ("h_f8_12_bye", 160.4, -4, DUCK),           # "Come back. Bring more noise."
]
if __name__ == "__main__":
    b = 0
    for e in EDIT:
        print(f"{b:5.1f}  {b * .375:6.2f} s  {e['clip']:16} {e['at_s']:.2f} s, {e['beats']} beats")
        b += e["beats"]
    print(b)
