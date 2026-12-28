"""The edit of the film about THE PIT. A beat is .375 s = 22.5 frames; song and beats: music.py, plan: deliverables/trailer-040/LOG.md.
c(clip, second, beats, ...) starts a clip at that second; on(clip, second, beats, before) puts that second of the clip (a blow) onto a beat, `before` beats after the cut."""


def c(clip, at_s, beats, **k):
    return dict(clip=clip, at_s=at_s, beats=beats, **k)


def on(clip, hit_s, beats, before=1, **k):
    return c(clip, max(0, hit_s - before * .375 * k.get("speed", 1)), beats, **k)


SONG_GAIN = .8
CHUTE = [  # 0-16
    c("l-fall", 1.7, 8, up=2),
    c("l-hands", .3, 3, zoom=(1.0, 1.06)),
    c("l-first-face", .2, 3),
    on("l-first-fp", 3.967, 2, 2),
]
FLOOR1 = [  # 16-48; since the guns came (Dec 24, 10:40): about as many beats with a gun in the hand as with something swung
    c("l-first-duel", 3.86, 2, punch=.1, zoom=(1.12, 1.12), pan=(.8, .1)),
    on("l-dryer-room", 4.35, 2),
    c("l-bat-fp", 2.65, 2),
    on("l-bin-fp", 4.517, 2),
    c("l-klepto-face", .1, 2),
    c("s-slobber-fp", 1.55, 2),
    c("l-shorts-face", 2.75, 1, punch=.08), c("l-coat-face", .2, 1, punch=.08), c("l-stomp-face", 1.4, 2, punch=.05),
    c("l-bull-face", .6, 1),
    c("s-gator-fp", 3.6, 2),
    c("l-mop-face", .55, 1), c("l-bear-face", .55, 1),
    c("s-dustdevil-fp", 3.4, 2, light=1.3),
    c("l-rat-face", .2, 1), c("l-suck-face", .75, 1, flip=True),
    on("l-mosh-fp", 1.583, 2),
    c("l-mama-face", .2, 1),
    c("s-mammoth-fp", .8, 2), c("s-chrome-fp", 4.62, 2),  # too many bullets: she turns to chrome, cut her open
]
FLOOR2 = [  # 48-80
    on("c-sushi-fp", .883, 3, 1),
    on("c-toast-fp", 4.267, 2),
    c("c-cold-face", .55, 1),
    c("s-twoimps-fp", 2.25, 2),
    on("c-wobble-face", 1.067, 2),
    c("c-smooth-fp", 1.65, 2),
    c("c-hot-face", .85, 1, flip=True), c("c-dog-face", 1.5, 1),
    c("c-disc-face", .45, 2),
    c("s-bouncer-fp", 3.15, 2),
    c("c-silver-face", .4, 2), c("c-pinch-face", .5, 2),
    on("c-wok-fp", 2.983, 3, 2),
    c("c-chef-face", .95, 2, punch=.08), c("c-chef-room", 2.02, 2),
    c("s-bloodmoon-fp", 2.65, 3),
]
FLOOR3 = [  # 80-112; the song stops for two beats
    c("a-hush-room", 3.9, 2, light=1.3), c("a-hush-face", 1.15, 2),
    c("a-yes-face", .5, 1),
    c("s-snakeoil-fp", 0, 2),
    c("a-gator-face", 2.42, 2),
    c("a-dolls-room", 6.3, 2, light=1.4),
    c("a-doc-face", .35, 1), c("a-head-face", .15, 1),
    c("a-tape-face", 1.65, 2, light=1.2),
    c("s-jelly-fp", 1.42, 2),
    c("a-shark-face", .2, 1),
    c("a-boys-near", 1.15, 2),
    c("a-tick-duel", 2.35, 2),
    c("s-sharkbait-fp", 3.1, 2),
    c("a-dog-face", .75, 1), c("a-cease-face", .75, 1),
    on("a-hush-fp", 5.233, 3),
    c("a-sky-fp", 2.55, 3),
]
NEW = [  # 112-136: worlds with your eyes, gliders from behind, one room, the new weapons
    c("w-bomber", 1.5, 3), c("g-case", 2.9, 2, zoom=(1.2, 1.25)),
    c("w-cows", .5, 3), c("g-silver", 2.3, 2, zoom=(1.2, 1.25)),
    c("w-jar", 1.1, 3), c("g-web", 2.6, 2, zoom=(1.2, 1.25)),
    c("m-croc", 4.2, 3, zoom=(1.0, 1.15), pan=(.2, .3)),
    c("x-shirt-fp", .03, 2),  # the shirt cannon: the hit at .4 is on the beat
    c("a-dolls-fp", 1.4, 1), c("x-rec-fp", 4.96, 1),  # the saw record in the hand, then thrown
    c("g-brollies", 1.9, 2, zoom=(1.2, 1.25)),
]
FRIENDS = [  # 136-152
    c("p-fp", .3, 2, light=1.3), c("p-ring", 4.55, 5, light=1.6), c("p-hall-ring", 6.8, 3, light=1.15), c("p-front", 4.85, 6, light=1.35),
]
END = [c("LOGO", 0, 16)]  # 152-168
EDIT = CHUTE + FLOOR1 + FLOOR2 + FLOOR3 + NEW + FRIENDS + END
TITLES = [("stole", 3, 5), ("take", 28, 1), ("it", 29, 1), ("back", 30, 2), ("endcard", 152, 16)]
SOUNDS = [("h_04_song", 2.5, -5, dict(duck=5)), ("b_mamahoard_in", 43, -8, dict(duck=3)), ("b_cordonbleugh_in", 73, -7, dict(duck=3)), ("h_12_stop", 80.3, -5)]
if __name__ == "__main__":
    b = 0
    for e in EDIT:
        print(f"{b:5.1f}  {b * .375:6.2f} s  {e['clip']:16} {e['at_s']:.2f} s, {e['beats']} beats")
        b += e["beats"]
    print(b)
