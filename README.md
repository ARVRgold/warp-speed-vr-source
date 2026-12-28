# Warp Speed VR

Monsters stole your song. Go and take it back. A loud, hand-printed punk rock action game for Meta Quest: a campaign for one player or friends, glider races and arena fights. Made by Ingold Records.

Website: https://arvrgold.github.io/warp-speed-vr/

This is the complete game: program, models, textures, maps, music, voices, and the scripts that made them. It is version 0.5.6.

**Spoiler warning.** Every level is in here, including the last one. Play it first if you want to be surprised.

## What you may do

Use it, change it, and sell what you make from it.

- The program is under the [MIT license](LICENSE). Keep the license text with it.
- The original art, music and sound are in the public domain under [CC0 1.0](LICENSE-ASSETS.md).
- A few parts come from other people and keep their own terms. One grenade model is CC BY 4.0 and needs its maker's name, some shader code is under Unity's companion license, and the fonts are under open font licenses. Everything is listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and [CREDITS-ASSETS.md](CREDITS-ASSETS.md).

If you publish your own version, please give it its own name, logo and package name, so that players can tell the two apart.

## Open it

1. Install Unity **6000.6.8f1** with Android Build Support (SDK, NDK and OpenJDK).
2. Clone this repository. It is about 3.7 GB.
3. Open the folder in Unity. The first import takes a while.
4. The one scene is `Assets/Ashfall/Scenes/PlayableR23.unity`.

## Build it

The scripts in `tools/` were written for one Linux computer. Paths that start with `/home/you/` have to be changed to yours, or set with the variables below.

```sh
export SPEED_UNITY=/path/to/6000.6.8f1/Editor/Unity
tools/build-quest.sh                      # the app and its content packs, in deliverables/quest/
SPEED_ONE_FILE=1 tools/build-quest.sh     # one APK with everything inside
tools/build-desktop.sh                    # a Linux build for testing with a PC headset
tools/install-quest.sh <the .apk>         # puts the app and the packs on a connected Quest
```

`tools/unity.sh` starts Unity without sound and without network, inside a sandbox (needs `bwrap` and `systemd-run`).

## Online rooms

Rooms over the internet use Unity's Authentication, Lobby and Relay, and player reports use Cloud Save. The project ID is left empty here. Link your own Unity project under Edit, Project Settings, Services. Without one, everything else works, including rooms in the same Wi-Fi network.

## Before you publish your own version

- Package names: `AndroidAppId` and `StoreAppId` in `Assets/Ashfall/Editor/Playable/R23PlayableBuild.cs`. The store name in there belongs to the original game.
- Your own signing key: `tools/store-key.sh` makes one.
- Your own privacy policy.

## Where things are

| Folder | What |
| --- | --- |
| `Assets/Ashfall/Integration/Playable` | the game |
| `Assets/Ashfall/Modules` | movement, combat and other parts without Unity scenes |
| `Assets/Ashfall/Editor` | builds, tests and film cameras |
| `Assets/StreamingAssets/PlayableR23` | maps, tracks, levels, guns, outfits, music, sound |
| `tools/speed-*` | the scripts that made the art, the maps and the music |
