# TRACKKIT in one page

A Warp Speed race track is data: a line in the air, rings on it, scenery, moving things on the beat of the song. You write one Python file
`build_<slug>.py` (underscores), run it, look at the pictures, repeat. Unity is not needed until the end. Read `example_track.py` first: it uses
every feature once and passes the check. Every function has a docstring in `trackkit.py`.

    ./run.sh build_tape_deck.py --fast --fly     coarse light, pictures along the line: seconds. Use it for everything until the art settles
    ./run.sh build_tape_deck.py --fly            full light bake and pictures (build/<slug>/shots/)
    ./run.sh build_tape_deck.py --install        copy into the game (only after CHECK CLEAN)
    ../track-smoke.sh /home/you/ashfall/speed/deliverables/v030/track-<slug> <slug> --photos
                                                 the real engine: loads it, 28 pictures, three pilots race three laps. One run, near the end

`run.sh` takes the track lock, 6 GB and 10 threads. Never run a builder without it.

## Space
Unity axes: x east, y up, z north, left handed. `s` = meters along the line from the lap line. `lat` = meters to the right, `vert` = up in the
track's frame (it leans with the line). `t.off(s, lat, vert)` gives a world point, `t.s("name")` the s of a pen mark. Rings stand every
`t.gate_spacing` (100 m), or where you say with `t.gates = [s, ...]` (uneven rings make a shortcut possible). Lap line at s = 0 with the start
gate and grandstand set by the game: leave s -190 to +60 straight, level and open.

## Order of work
1. **Line** (`t.pen`, `straight`, `arc`, `go`, `home`, `mark`). 2,600 to 3,400 m. Bend radius 44 m at the very least, 60 to 110 feels good.
   Pitch 60 degrees at most. Two pieces of the line stay 30 m apart. `t.plan()` draws it. Get this right first with gray shapes.
2. **Space round it**: `t.radius` (ring size), `t.loft` tubes and floors, `t.wall` for each tunnel, floor and ceiling (scenery has no collision; the
   soft wall is what stops a flyer).
3. **Hazards** (`t.hazard`, `t.part`): 7 to 12. Moves: swing, strike, turn, shoot, hammer, pump, spin, path, hold. All run on the beat
   (`period` in beats, `phase`), so a player can learn them. A hazard always leaves a gap of 6 m or more at every beat, is visible for 1.5 s before
   you reach it, and stands between rings, not in one.
4. **Toys**: 4 to 7 `gold` rings off the easy line, 4 to 6 `pedals` rows, one `warp` straight of 180 m or more, `moment` at each big reveal.
5. **Light**: choose it early. Bake = `lamp`, `sun`, `sky`, glow meshes, two bounces, into vertex colors.
6. **Art**: `ring_art` and `gold_art` of your own, materials, props, movers.

## Materials (24 at most, 64 MB of textures)
`t.mat(name, gen, kind, tile, size)`. kind "paint" (baked light, no lighting in the game) for almost everything; "gloss" for two or three wet or
chrome things; "glow" shines and lights the bake; "beam" = see-through with vertex alpha; "cut" = holes; "halo" = see-through texture.
`gen` may be your own function returning `tg.out(...)`: paint real pictures into textures (labels, posters, tapes: abstract, no words).

## Budgets the check enforces
150,000 triangles and 110 draw calls in any view, geometry 16 MB, textures 64 MB, 24 materials. See-through surfaces are the most
expensive thing on Quest: thin, few, never full-screen.

## Sound names you can use
hz_reel hz_tonearm hz_roller hz_animatronic hz_coaster hz_wheel hz_sluice hz_waterfall hz_train_horn hz_train hz_magnet hz_crusher hz_shredder
hz_lightning hz_dish hz_gust. `hazard(cue=..., cue_beat=...)` plays a warning before it strikes.

## Pitfalls
- Magenta in a picture = the back of a one-sided surface.
- `m.center()` is a method. Seed random numbers from constants, never from `hash()`.
- A contact sheet hides faults: open single pictures at full size.
- The engine and the preview agree closely. If a picture is dark here, it is dark on the headset.
- Do not edit `trackkit.py` to suit one track. If it has a bug, fix it, rebuild `example_track.py` and say so in your log.
