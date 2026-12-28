# SPEED — Audio & Asset Provenance (CC0 1.0 Public Domain & Original Work)

All added third-party audio recordings below are dedicated to the **Public Domain under CC0 1.0 Universal**
(https://creativecommons.org/publicdomain/zero/1.0/) — free to use for any commercial or non-commercial purpose without restriction.

## Real Firearm Gunshot Samples (`Assets/StreamingAssets/PlayableR23/HandsWeapons/`)
- **The Free Firearm Sound Library** (Prepared SFX Library, 96 kHz 24-bit live firearm recordings) —
  Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney (OpenGameArt upload by bart), **CC0 1.0 Universal**:
  https://opengameart.org/content/the-free-firearm-sound-library
  - `AR-15/D_24P.wav` → `audio/mk18-shot-0.wav`
  - `AK-47/C_27P.wav` → `audio/akm-shot-0.wav`
  - `Carl Gustav M45/G_20P.wav` → `audio/cx4-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `Carl Gustav M45/G_22P.wav` → `audio/mp5-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `PPSh/P_16P.wav` → `audio/mp9-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `PPSh/P_22P.wav` → `audio/p90-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `Walther PPQ/X_31P.wav` → `audio/px4-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `1911/A_34P.wav` → `audio/ump-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `Savage 10 .300 Blackout/T_17P.wav` → `audio/spr-shot-0.wav`
  - `Smith & Wesson 642/V_22P.wav` → `audio/magnum-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `1911/A_42P.wav` → `1911-audio-shot-0.wav`
  - `1917/B_16P.wav` → `fal-audio-shot-0.wav`
  - `SKS/U_14P.wav` → `rfb-audio-shot-0.wav`
  - `Arisaka/E_18P.wav` → `s85-audio-shot-0.wav`
  - `Bersa/F_41P.wav` → `tec9-audio-shot-0.wav`
  - `Nova/O_17P.wav` → `m1014-audio-shot-0.wav`
  - `Marlin 336/I_17P.wav` → `m60-source-shot-0.wav`
  - `PPSh/P_30P.wav` → `dual-uzis-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `Mossberg/N_26P.wav` → `dual-matadors-shot-0.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)
  - `Mosin Nagant/M_21P.wav` → `awp-source-shot-0.wav`
  - `Model 12/K_17P.wav` → `dt11-recoil-0631-shot.wav` (no longer shipped: replaced 2026-12-13 by an original procedural cue, see `HandsWeapons/v020-procedural-audio-ATTRIBUTION.txt`)

## Punk Rock Soundtrack (`Soundscape/`, `Branding/`, `UI/Resources/`, `Pit/Music/on-air/`), 0.4.1
All of this music is original work of the Warp Speed project: riffs, melodies, drum parts, arrangements and mixes are written and rendered by `tools/speed-audio/v041/`.
The instruments are single notes and hits from the CC0 recordings listed under "0.3.0 sound" below (guitars, bass, drums, shouts, choir), played through amplifiers, cabinets and mixing written for this project.
- Title hook `Branding/startup-sting.wav` (`title.py`).
- Race songs `Soundscape/Encore/`: SOUNDHOLE (`club`, `drive`, `rafters`), TAPE DECK, GHOST TRAIN, UNDERPASS, SCRAPHEAP, STATIC, CEASEFIRE, WINDFALL (`songs_a.py`, `songs_b.py`). STAR JAR is the 0.3.0 recording. SUNKEN COST, CONGA LINE and KNIGHT SHIFT (0.5.5) come from `tools/speed-audio/v055/`, played on the same instruments.
- Match songs `Soundscape/Playlist/`: Tower Block, Knuckle Dust, Pawn Shop Hero, Teeth, Dirty Laundry, Grease Trap, No Refunds, Last Bus, Night Shift, Bottle Rocket, Tin Soldiers (`songs_c.py`, `songs_d.py`). The band names in `playlist.json` are invented.
- Match-start stings `R26MatchStart.wav`, `R28MatchStart_1..8.wav` (`starts.py`; the count-in clicks are our own from Wave 7).
- THE PIT, floor 4 ON AIR (`floor4.py`).
- THE PIT, floor 5 DEEP CUTS, 0.5.0 (`Pit/Music/deep-cuts/`, `tools/speed-audio/v050/floor5.py`): the same instruments, plus anvil, brake drum, ratchet and flexatone from VCSL (listed below). The whale, the diva, the voice in the dark, the wub, the heart and the steam are synthesized by `sea.py`.
- THE PIT, floor 6 SPACE BAR, 0.5.0 (`Pit/Music/space-bar/`, `tools/speed-audio/v050/floor6.py`): the same instruments without any reverb, plus cowbell and claps from VCSL (listed below). The theremin, the fuzz organ, the diva in three sizes, the breath, the solar wind, the whispering plants, the rocket and the wub are synthesized by `space.py` and `sea.py`.
- THE PIT, floor 7 DEAD ON TOUR, 0.5.0 (`Pit/Music/dead-on-tour/`, `tools/speed-audio/v050/floor7.py`): the same instruments, plus pipe organ, brake drum, ratchet and claps from VCSL (listed below). The dead throats and the stadium are the listed choir recordings, resampled. The music box, car horns, bones, bells, breaking glass, wipers, shovel, chain guitar engine, whistle and wub are synthesized.
- THE PIT, floor 8 HEAVY MEDIEVAL, 0.5.0 (`Pit/Music/heavy-medieval/`, `tools/speed-audio/v050/floor8.py`): the same instruments, plus bass drum, gong, anvil, brake drum, ratchet, cowbells and pipe organ from VCSL (CC0 1.0, https://github.com/sgossner/VCSL). The lutes, harpsichord, theorbo, great harp, hurdy gurdy, shawms, coins, the snore and the falling dust are synthesized by `realm.py`.
- THE PIT, floor 9 BLOCK PARTY, 0.5.0 (`Pit/Music/block-party/`, `tools/speed-audio/v050/floor9.py`): the same instruments, plus brake drum and cowbells from VCSL and tambourine and claps from Frankensnare (listed below). The street choir is the listed choir recording. The congas in two sizes, washing machines, car horns, sirens, train, helicopter, windows, footsteps, brass and wub are synthesized by `city.py`.
- THE PIT, floor 10, 0.5.0 (`tools/speed-audio/v050/floor10.py`): the instruments of floors 4 to 9 and no new recordings, among them pipe organ, gong, brake drum and cowbells from VCSL and tambourine and claps from Frankensnare (both listed below). Everything else is synthesized by `kit10.py`.
- The CC0 recordings used here until 0.4.0 (Rock Music Pack by Ragnar Random, Punk (Hardcore) by Pro Sensory, Crate Punks OST by Shuhei Yasuda) are no longer shipped.

## Original SPEED Synthesis & Art
- The three ring wind sounds of ENCORE are synthesized by `tools/speed-audio/encore_band.py`. No third-party samples are used in them.
- `tools/speed-audio/encore_foley.py` synthesizes the jump, pad, pickup, kill rush, kill confirmation, streak ready, track surge and glider cues. Run it last when regenerating effects.
- Wave 7 SFX: remote boost (`SpeedAudio/boost_remote_*`), remote flight wind and incoming-fire ricochets (`TraversalAudio/Wave7/`), build placement variants (`Construction/Audio/build_place_t*`): original deterministic synthesis (`tools/speed-audio/build_wave7_audio.py`).
- SPEED gameplay SFX (`Assets/StreamingAssets/PlayableR23/SpeedAudio/`), ambience (`wind_00`, `turbine_00`, `creak_00..02`), and `smaw-launch.wav`: original deterministic synthesis (`tools/speed-audio/`).
- SPEED logo, icons, splash screen, and punk barricade build panel (`Assets/Ashfall/Branding/`, `Construction/build_panel_user.png`): original deterministic art (`tools/speed-branding/build_branding.py`).
- Maps: 8 original Forge maps (`forge-starwell`, `forge-demo-arena`, `forge-stonewood`, `forge-lullaby`, `forge-last-berth`, `forge-windseam`, `forge-cloudweir`, `forge-shaft`).
- Character skins: 24 original procedural bodies (indices 0–23).

## THE PIT sound

- All music (floors 1 to 3, “TAKE IT BACK” in four parts; floor 4 is listed above) and all effects are original work of the Warp Speed project, synthesized by `tools/speed-audio/pit/`.
- They also use the CC0 samples already listed under "0.3.0 sound" below, and cymbal, gong, ratchet and anvil samples from the Versilian Community Sample Library (VCSL, CC0 1.0, https://github.com/sgossner/VCSL).
- The voices of ROADIE and MISTER HUSH are synthetic: Kokoro-82M (Apache License 2.0, https://huggingface.co/hexgrad/Kokoro-82M), pitched and processed. No real person was recorded or imitated.
- All models, textures and animations of THE PIT are original, made by `tools/speed-pit/`.

## 0.3.0 sound
The race song STAR JAR (`Soundscape/Encore/star_jar/`), 152 effects (`SpeedAudio/`, names and rebuild commands in `tools/speed-audio/v030/sfx30_report.json` and `sfx30.py`)
and 155 voice lines (`Voice030/`). All riffs, drum parts, lines and mixes are original, made by `tools/speed-audio/v030/`. The instruments are single notes and hits
from the **CC0 1.0 Universal (Public Domain)** recordings below, played through amplifiers, cabinets, reverbs and mixing written for this project.
- **Big Rusty Drums** (Karoryfer): drum kit in all songs and most effects. https://github.com/sfzinstruments/karoryfer.big-rusty-drums
- **Black And Green Guitars** (Karoryfer): all guitars. https://github.com/sfzinstruments/karoryfer.black-and-green-guitars
- **Growlybass** (Karoryfer): all bass guitar. https://github.com/sfzinstruments/karoryfer.growlybass
- **Frankensnare** (Karoryfer): tambourine and claps on floor 9 of THE PIT. https://github.com/sfzinstruments/karoryfer.frankensnare
- **272 Merry Orks** (Karoryfer): shouts, gang vocals, crowd and monster voices. https://github.com/sfzinstruments/karoryfer.272-merry-orks
- **Legato Vocal Tutorial** (sfzinstruments): choir "aah". https://github.com/sfzinstruments/legato_vocal_tutorial
- **Versilian Community Sample Library** (Versilian Studios): pipe organ, anvil, brake drums, ratchet, flexatone, cowbells, claps. https://github.com/sgossner/VCSL
- Voices: original characters spoken by the stock voices of **Kokoro-82M v1.0** (hexgrad, **Apache-2.0**), then pitched and treated. No real person is imitated.
  https://huggingface.co/hexgrad/Kokoro-82M
