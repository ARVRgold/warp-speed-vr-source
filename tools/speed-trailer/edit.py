"""The edit of the trailer, as data. A beat is .4 s = 24 frames; the song's bars start on beats 0, 4, 8 ...

EDIT    pictures in order: clip, at_s (second of the clip the cut starts on), beats (how long it stays; quarters are allowed)
        punch: jump in on the cut and settle    flash: white on the cut    tear: frames of torn-paper wipe over the last picture
        speed: 1.25 = faster than life           zoom=(from, to), pan=(-1..1, -1..1)   flip: mirrored (never with words in view)
TITLES  name (titles.py), beat it starts on, beats it stays
SOUNDS  name (SpeedAudio, voice/..., Branding), beat, peak in dB, options: cut (s), skip (s), pan, rate, duck (dB off the song), hit (its loudest
        moment lands on the beat). A cut carries its own sounds in fx, with beats counted from the cut, so they move with it.
"""
import os, re


def c(clip, at_s, beats, **k):
    return dict(clip=clip, at_s=at_s, beats=beats, **k)


LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "deliverables", "trailer", "clips")


def g(clip, at_s, beats, fx=(), shots=-15, **k):
    """A cut with a gun in it: the clip's log says when the trigger went and when somebody fell, and that is where the sounds go."""
    fx, was, log, n = list(fx), None, os.path.join(LOGS, clip + ".log.txt"), 0
    for line in open(log) if os.path.exists(log) else ():
        at = float(line.split()[0]) if re.match(r"-?[\d.]+ ", line) else None
        if at is None or not at_s <= at < at_s + beats * .4 - .05:
            continue
        off = (at - at_s) / .4
        if " trigger" in line:
            fx += [(f"pedal_fuzz_shot_{(n + i) % 3 + 1}", off + i * .25, shots - i, dict(cut=.16)) for i in range(4 if off < beats - 1 else 2)]
            n += 1
        dead = re.search(r"deaths (\d+)", line)
        if dead:
            if was is not None and int(dead.group(1)) > was:
                fx.append((f"kill_confirm_{n % 4}", max(0, off - .15), -8))
            was = int(dead.group(1))
    return dict(clip=clip, at_s=at_s, beats=beats, fx=fx, **k)


SONG_GAIN, SONG_END = 1.0, 144
P = dict(punch=.05)
WARP, BY, RING, HIT = (lambda b=0, db=-10: ("warp_go_1", b, db, dict(cut=1.0))), (lambda b=0, db=-13, pan=0: ("jet_burst_1", b, db, dict(cut=.7, pan=pan))), (lambda b=0, db=-13: ("boost_ring_1", b, db)), (lambda b=0, db=-9: ("riff_landing_1", b, db, dict(cut=1.0)))

EDIT = [
    # 0-16 the hook: into a mouth with a gun, at a kraken, past a golden skull, and wings
    g("f-hull-fp", 1.05, 4, fx=[WARP(0, -8), ("boss_open", 2, -12, dict(cut=1.0))]), c("r-kraken", 1.9, 2, fx=[BY()], **P), c("f-shaft-chase", 1.95, 2, fx=[BY(0, -13, .3)], **P),
    c("w-open", 1.4, 4, fx=[BY(0, -11, -.3), ("warp_go_2", 2, -15, dict(cut=.8))], **P), c("r-ready-side", .37, 6, zoom=(1.0, 1.07), fx=[("boss_rev", 0, -14, dict(cut=1.2)), ("tally_rim_1", 2, -9), ("tally_rim_2", 3, -9), ("tally_kick", 4, -6), ("glider_open", 4, -8, dict(hit=True)), WARP(4, -8)], **P),
    # 12-48 RACE: the wings open and the race is on, on beat 16
    c("r-start", 2.1, 2, fx=[RING(1)]), c("r-mouth", 1.95, 2, tear=8, fx=[BY()]), c("r-tenor", 1.65, 2, fx=[("jet_lock", 0, -13, dict(cut=.8))], **P),
    c("r-eye", 2.3, 2, fx=[RING(1)], **P), c("r-duel", .3, 2, fx=[("track_surge_1", 0, -13, dict(cut=.8))], **P), c("r-horn", .8, 2, flash=.4, fx=[WARP(0, -7), ("warp_loop", .5, -17, dict(cut=.7))]),
    c("r-horn-chase", 2.35, 2, fx=[("warp_smash_1", 1, -8, dict(cut=.9))]), c("r-band-2", 0, 2, fx=[("crowd_cheer_1", 0, -15, dict(cut=.9))], **P), c("r-storm", .5, 2, fx=[("hz_lightning_1", 0, -9, dict(cut=1.0))], **P), c("r-furnace", 2.8, 2, fx=[BY(1)], **P),
    c("r-vu", 2.6, 2, fx=[BY(1, -13, -.3)], **P), c("r-hands", 2.15, 2, fx=[RING(1.5)], **P), c("r-conductor", 2.95, 2, fx=[("sting_conductor", 0, -13, dict(cut=.8))], **P), c("r-airliner", 1.95, 2, fx=[RING(1)], **P), c("r-feedback", 0, 2, fx=[("pedal_screamer", 0, -14, dict(cut=.8))], **P),
    # 48-80 FIGHT
    g("f-last-berth-fp", .2, 4, tear=8), c("f-multistorey-chase", .5, 3, fx=[BY(1)]), g("f-amp-sky-fp", 2.05, 2, **P), g("f-spillway-fp", 3.1, 3), c("v-courier", 1.4, 2, fx=[("bike_loop", 0, -12, dict(cut=.8))], **P), g("v-ride", .8, 2, **P),
    g("f-hot-wax-fp", .3, 2, **P), g("f-backstage-fp", .3, 3, **P), c("f-relay-chase", 1.45, 3, fx=[WARP()], **P), c("f-cloudweir-chase", 1.0, 3, fx=[BY(1)]), g("f-shaft-fp", 1.6, 2, **P), c("f-screamline-chase", 1.5, 3, fx=[WARP(0, -9)]),
    # 80-96 home: posters go up on the beat; then one flyer, somebody else on every beat
    c("h-street", 2.0, 4, tear=10, fx=[("crowd_cheer_2", 0, -14, dict(cut=1.8))]), c("h-wall", 2.4, 4), c("r-cast", .4, 8, tear=8),
    # 96-112 the night: whoever falls, falls on the beat
    g("n-grave-shift-fp", .62, 6, tear=10, fx=[("wave_start_1", 0, -8, dict(hit=True))]), g("n-quarry-fp", 1.82, 4, **P), g("n-no-vacancy-fp", 2.32, 3, **P), g("n-amp-sky-fp", 2.72, 3, **P),
    # 112-120 the boss
    c("b-vandal-close", 1.75, 2, flash=.5, fx=[("sting_vandal", 0, -6, dict(hit=True)), HIT()]), c("b-riot-close", 1.25, 2, fx=[("boss_rev", 0, -10, dict(cut=.8))], **P), g("b-riot-fp", .15, 2, **P), c("b-riot", .3, 2, fx=[("boss_hurt_1", 0, -9, dict(cut=.8)), HIT(1, -10)], **P),
    # 120-140 everything, faster
    c("b-riot-over", 3.9, 1, fx=[("boss_lunge", 0, -10, dict(cut=.5))], **P), c("r-spiral", .2, 1, fx=[BY()]), c("r-wheel", .3, 1, **P), c("b-splitlip-close", 4.6, 1, **P), c("r-tenor-2", .9, 1, **P), g("f-starwell-fp", 2.6, 1, **P), c("r-crusher", 1.7, 1, fx=[("hz_crusher", 0, -10, dict(cut=.5))], **P),
    c("f-lullaby-chase", 3.6, 1, **P), c("r-duel", 1.9, 1, **P), c("f-hull-chase", 3.15, 1, **P), c("r-storm-fp", 1.5, 1, fx=[("hz_lightning_2", 0, -10, dict(cut=.6))], **P), g("f-relay-fp", .75, 1, **P), c("s-gate", 1.0, 1, fx=[BY()], **P),
    c("r-band-2", 1.8, 1, **P), c("r-cast-2", 4.8, 2, **P), c("r-kraken", 3.1, 2, fx=[BY(.5, -10)]), c("w-open-fp", 1.2, 2, fx=[WARP(0, -7)]),
    # 140-149 the name
    c("LOGO", 0, 9, flash=.8),
]
TITLES = [("fly", 8, 4), ("race", 16, 4), ("fight", 48, 4), ("wall", 80, 4.5), ("cast", 88, 8), ("night", 96, 4), ("boss", 112, 4), ("logo", 140, 9)]
V = lambda duck=6: dict(duck=duck)  # the song steps back under a voice
SOUNDS = [
    ("voice/mc_arms_out", 5.0, -5, V()), ("voice/mc_race", 12.4, -5, V()), ("voice/mc_wave_swarm", 97.5, -4, V()), ("voice/vandal_taunt_4", 112.8, -5, V()), ("voice/mc_final_lap", 119.6, -4, V()),
    ("sticker_slap_1", 16, -7), ("sticker_slap_2", 48, -7), ("sticker_slap_3", 112, -7), ("startup-sting", 141, -3, dict(hit=True)),
] + [(f"sticker_slap_{i % 3 + 1}", 80 + i, -9) for i in range(8)] + [(f"pick_slap_{i % 3 + 1}", 88 + i, -10) for i in range(8)]

if __name__ == "__main__":
    at = 0
    for s in EDIT:
        print(f"{at:6.2f}  {at * .4:5.1f} s  {s['clip']:20} {s['beats']}")
        at += s["beats"]
    print(at, "beats", at * .4, "s")
