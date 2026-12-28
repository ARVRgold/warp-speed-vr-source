# roomkit: how to build an indoor map

`roomkit.py` turns letters on a grid into a finished building, checks the rules of `BRIEF-closequarters.md`, bakes the
light, draws pictures and installs the map. `build_no_vacancy.py` is the worked example; copy its shape, not its rooms.
The kit imports nothing from other maps and uses mapforge read-only.

```python
import roomkit as rk
from roomkit import mf, rgb, rod, octa, unit
K = rk.Kit("hot-wax", "HOT WAX", __file__, grid=(-20.0, -15.0, 16, 14))   # x of column 0, z of the southern row, columns, rows
s = K.s                                                                  # the mapforge scene (starts, loot, preset, env)
if __name__ == "__main__":
    materials(K); environment(K)
    rk.run(K, plan, assemble, gameplay, shots, set_sky)
```

`run` calls your five functions in this order: `plan(k)`, `assemble(k)`, `gameplay(k)`, `set_sky(path)`, `shots(k)`.

## Commands

Heavy runs hold the lock `campaign/speed/v030/track.lock` and stay under 6 GB:
`flock <lock> systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 build_x.py <flags>`.

| flags | what you get | time |
|---|---|---|
| `--plan` | shell, props, all plan and marker checks, `plan.png`, bot cells. No light, no folder. About 250 MB, no lock needed | 6 s |
| `--fast` | the whole map with coarse light, pictures at half size | 1 to 2 min |
| (none) | final light, pictures at 1600 x 900 | 3 to 6 min |
| `--shots=20,31` / `--no-preview` | only pictures whose names start so / none | |
| `--bots` or `--bots=1` | the game's own bots, seeds 1 to 3, goals 12 m away (see Bots) | 1 min |
| `--careful` | with `--bots`: also apply `PILOT_PATCH` to the private simulator copy | |
| `--check` | `mapforge.check` | 1 min |
| `--install` | copy to StreamingAssets, `.meta` files, one row in `forge-index.json` (other rows keep their exact bytes) | 1 s |

Output: `tools/speed-maps/build/<slug>/`. Evidence: `campaign/speed/v030/maps/<slug>/` (`plan.png`, `not-a-maze.txt`,
`markers.txt`, `pads.txt`, `previews/`, `bots-*.txt`).

## The plan

- `k.space(key, title, kind, light, hero, wall, floor, ceil, node)`: one named space. `wall`, `floor`, `ceil` are
  `(material, tint)`. Kinds: `room`; `anchor` (the big middle, all its spaces share `node="hall"`); `hall` (corridor);
  `nook` (part of its neighbor, not counted as a room); `outside` (balcony, alley: no ceiling, no light rule).
- `k.level(y, rows, legend)`: one floor, rows from north to south, one letter per 2.5 m cell, `#` solid, `.` air.
- `k.void(level, key)`: no floor there (the hall seen from an upper floor). `k.join(level, a, b)`: no wall between them.
  `k.open_top = ("hall",)`: no ceiling. `k.heavy_lines = {("x", -12.5), ...}`: grid lines whose walls are 0.5 m thick
  (others are 0.25 m).
- `k.open(level, x, z, kind, w, h, sill, seed, walk)`: `door`, `arch` (`rise=`), `breach` (kicked-in brick), `window`,
  `grille`. **The center must lie on a cell's center line** (…, -1.25, 1.25, 3.75, …) or the bots' route finder does not see it.
  A window counts as a way only with `walk=True` (sill 0.5 or less).
- `k.hole(level, x, z, rx, rz, "ragged" | "rect", seed)`: hole in this floor and the ceiling below. Your own shape: `field=f(x, z)`,
  above 0 keeps the floor. A field covers the whole floor of the level, so make it return a large number away from the hole;
  the check "every floor is there" catches it if you forget. Holes for people sit on grid **corners** (bots then walk past them).
- `k.link(a, b, "stair" | "pad", level_a, (x, z), level_b, (x, z))`: other ways between floors.
- `k.skin = dict(rim=, fascia=, reveal=)`: broken edges, slab fronts, door reveals.

## Placing things

```python
k.on(LOBBY)                                  # props belong to this floor (and are drawn with it); k.on(None) = seen everywhere
with k.here(x, z, yaw=90):                   # origin on the floor, +z is the front, blocks nest (pitch, roll, up, scale)
    k.sofa(1.9, (0.36, 0.18, 0.52)); k.block((0, 0.4, 0), (1.9, 0.8, 0.8), "cloth sofa")
```

`k.block(center, size, name)` is the solid part. The first word of its name picks sound and spark: wood, metal, stone, cloth,
glass, ceramic, tile, snow. Furniture methods with `solid=True` bring their own.

| | |
|---|---|
| Building parts | `stair`, `balustrade(infill="turned"/"brass"/"bars"/None)`, `column`, `frame`, `door_leaf`, `panes`, `arch_trim`, `breach_dress`, `hole_dress`, `rubble` |
| Furniture | `chair stool table round_table sofa bed pillow nightstand dresser wardrobe shelf folding_screen rug drape night_window picture_frame bathtub toilet sink palm balloon` |
| Music | `amp drum drum_kit cymbal guitar mic keg bottle tv` |
| Lamps | `pendant chandelier table_lamp floor_lamp sconce shade_lamp bulb candle` (each adds its baked light) |
| Skeletons | `bones(pose, hat, hands, look, coat)`: poses stand and sit (a lying one is a standing one inside a pitched `here`); hats bell, top, chef, crown, party, hair, shades |
| Raw | `T(strip, mesh, tint)` trim sheet, `bx(strip, w, h, d, ...)` box, `boxed(w, h, d, cell)` box with a picture on every side, `card(cell, ...)`, `P(mesh, color)` plain paint, `glow(mesh, color, energy)`, `decal(center, normal, size, cell)`, `halo`, `light_beam` |

Trim strips: wood, brass, white, black, steel, ply, leather, cloth. A strip is 0.5 m high and repeats every 4 m along the part; `scale` stretches it.

## Materials

`k.material(key, generator, meters, pixels, params)`. Generators: `rk_wall` (paper, ink, motif damask/leaves/stripe/deco,
dado, wear), `rk_tilewall`, `rk_tiles`, `rk_brick`, `rk_plaster`, `rk_tin`, `rk_carpet`, `rk_boards`, `rk_checker`, `rk_concrete`,
`rk_trim`, `rk_atlas`. Wall textures cover 5 m x 5 m, so one repeat is exactly one floor.
An atlas is a `layout` of named cells `{name: (column, row, w, h)}` on an 8 x 8 grid; every picture is a function
`_p_<name>(brush, random)` marked `@picture("name")`. `name:1`, `name:2` are other seeds of the same picture. New pictures for your
map can live in your own script with the same decorator.
Cost: 1024 px = 5.3 MB, 512 px = 1.3 MB decoded. NO VACANCY uses 23 materials and 60 MB; there is no room for a second set of maps,
so textures are color only.

## Light

- `k.lamp(pos, color, power, reach, aim, half)`; without `aim` it shines everywhere. Give every room one color nobody else on
  its floor has. Good powers: pendant 5 to 10, table lamp 2 to 3, candle 1.5. Rooms with red or violet lamps need about twice that.
- Baked per vertex: lamps with shadows, sky through openings (`k.sky_radiance`), ambient (`k.amb`), two bounces. `k.grade` then takes a part
  of the lamp color out (`k.chroma`), deepens shadows (`k.contrast`) and rolls off the top (`k.shoulder`).
- **Colored lamp on colored paper goes flat.** Color the wallpaper or the lamp, not both.
- `k.tri_budget`: the baker splits triangles at shadow edges until the map has this many. This is the knob for `geometry.bytes`
  (72 bytes a vertex, 12 a triangle; 150,000 triangles were 12.0 MiB).
- Nothing flickers. There are no realtime lights.

## Starts, guns, health, pads

- `k.pick_starts(keys, n, k.bvh, taken, apart, hidden, avoid)`: the n places in these rooms that are farthest apart, out of each
  other's sight, with room for a body and facing a doorway. `k.stand_points`, `k.clear_points` are its parts.
- Guns lie on furniture: collect `(x, y, z)` while you furnish (see `goods()` in the example), then `s.loot(p)`.
- `k.heal_pad(pos)`: plate, ring of light and health station. Keep its middle clear.
- `k.jump_pad(pos, velocity, note)`, with `k.throw(p0, p1, apex)`: every pad is flown against the built collision and reported in `pads.txt`.
- `run` writes the `closeQuarters` block into `gameplay.json`. No C# is needed.

## What is checked

`--plan` prints PASS or FAIL for: one anchor; every room at most 2 doors from it; no dead ends; corridors; one hero prop and one
own light per room; a third of shared walls open; loops; 18 to 26 rooms; another floor within 5 s; every floor is there; from the
middle of a room you see two others; no sight line over 40 m; nobody gets out of the building (floods the air from the warm-up point in 0.4 m steps). Then every start, gun and health pad: floor below, headroom, body
width, not in sight of another start. Then bot cells: which cells of the 2.5 m grid the game's route finder can enter, and rooms where
furniture stands in the way. Long diagonals through three doors are the usual failure: put something 2 m high (`folding_screen`,
`wardrobe`, a stack of trunks) beside the corridor's center line, never on it.

## Bots

The stock `bots.sh` picks goals 70 m away. No indoor map has any, so its bots stand still and the numbers look perfect.
`--bots` builds a private copy of the simulator under `build/botsim/` with goals 12 m away. Compare with BACKSTAGE under the same rule
(1.2 to 1.3 stuck per bot-minute), not with outdoor maps.

## Traps we fell into

- A door leaf that swings 90 degrees covers the picture beside it and half of a small room. Leave some leaves out.
- Props within 1.7 m of an opening block it for bots even if a player squeezes past.
- Thin bars (under 0.16 m) are drawn with 2 or 3 faces. If you see a bar from an odd side, make it thicker.
- Two faces in one plane flicker. `settle` moves small ones apart; the log lists what is left over 1 m2.
- A wall face is one triangle thick. Bots pushed themselves through corners and flew round the outside of the hotel. The kit now puts player-only
  boxes behind every outer wall, inside the slabs and over the roof (`_backing`). What your map closes itself (rain curtain, balcony ends, glass
  roof) must be a box with `layer="player"`, at least 0.4 m thick, and must not end in a ledge somebody can climb.
- Any change to a texture function changes its hash and paints that texture again. Pictures are cached otherwise.
- The game shader adds `1 - uvScale` to v, the kit's own pictures do not: a 5 m wall pattern (wallpaper, tile band, painted base) sits 1 m too high in the
  game. Set `k.plain_v = True` in `materials()` and both agree. Off by default, because it changes `map.json` of maps that already exist.
- `cull="off"` alone is ignored for opaque materials: `ShapeMaterial` (R26PlayableMap.FalseShapes.cs) draws each opaque chunk without collision from one
  side only. Lamp discs, horns, flags vanish. Give two-sided materials `cull="off", transparency="cutout", alpha_cutoff=0.5` (see `build_hot_wax.py`).
- Play bounds must reach 25 m beyond the places bots should visit: the simulator takes goals only from the bounds minus 25 m.
- Always look at an in-game capture before you call the look done. The kit's pictures showed none of the first two.
