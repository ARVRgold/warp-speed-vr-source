#!/usr/bin/env python3
"""Films one lap of STAR JAR in the real game, silently, and lays its song under it.

  star_jar_film.py film <test copy> [clip...]   one Unity run: the lap from behind the racer, through the racer's eyes, and the star from the side
  star_jar_film.py cut                  cuts between the two by metres along the course, adds the song, writes star-jar-lap.mp4

Uses the trailer's camera (Editor/Playable/V030Trailer*.cs) and film clock (speed-trailer/clock.c) without changing either.
Nothing is ever played: the sound is only written to the file.
"""
import json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRAILER = os.path.join(HERE, "..", "speed-trailer")
LANE = "/home/you/ashfall/campaign/speed/star-jar"
OUT = LANE + "/film"
FPS, SR = 60, 48000
LAP, BEFORE, SECONDS = 4070.0, 3.0, 96.0
# metres along the lap where the picture changes: from here on, this camera
CUTS = [(0, "chase"), (150, "fp"), (470, "chase"), (640, "fp"), (790, "star"), (1090, "chase"), (1345, "fp"), (1640, "chase"), (1930, "fp"), (2130, "chase"), (2330, "fp"), (2560, "chase"), (3150, "fp"), (3420, "chase"), (3800, "fp"), (3990, "chase")]


def film(copy):
    sys.path.insert(0, TRAILER)
    import shots
    run = OUT + "/run"; os.makedirs(run, exist_ok=True)
    k = dict(place="race:star-jar", s=-BEFORE, fresh=True, warm=1.0, seconds=SECONDS, body="pilot", cruise=50, hide="Pedal in your hand,Flight controls", style=shots.HERO, glider=1)
    shots.shot("lap-chase", **k, cam="chase", fov=66, eye=[1.2, 1.0, -4.8])
    shots.shot("lap-fp", **k, cam="fp", fov=88)
    k.update(s=700.0, fresh=False, seconds=16.0); shots.shot("lap-star", **k, cam="chase", fov=74, eye=[-4.4, 0.4, -4.0])     # from outside the curve: the star behind the racer
    want = [a for a in sys.argv[3:]] or ["lap-chase", "lap-fp", "lap-star"]; json.dump({"shots": [shots.SHOTS[a] for a in want]}, open(run + "/shots.json", "w"))
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", run + "/clock.so", TRAILER + "/clock.c", "-ldl", "-lpthread"], check=True)
    r = subprocess.run(["timeout", "3600", copy + "/tools/unity.sh", "-force-glcore", "-buildTarget", "Android", "-executeMethod", "Ashfall.Editor.Playable.V030Trailer.Run", "-trailerShots", run + "/shots.json", "-trailerOut", run, "-logFile", run + "/unity.log"], cwd=copy, env=dict(os.environ, LD_PRELOAD=run + "/clock.so"))
    print(open(run + "/result.txt").read() if os.path.exists(run + "/result.txt") else "no result"); print("exit", r.returncode); sys.exit(r.returncode)


def places(clip):
    """Seconds into the clip -> metres flown since the start line (laps added up), from the clip's log."""
    t, s = [], []
    for line in open(f"{OUT}/run/{clip}.log.txt"):
        m = re.match(r"(-?[\d.]+) eye .* s (-?\d+) ring", line)
        if m:
            t.append(float(m[1])); s.append(float(m[2]))
    return np.array(t) - t[0], np.maximum.accumulate(np.array(s))


def cut():
    import soundfile as sf                                                   # run this step with the audio kit's Python (speed-audio/v030/run.sh shows which)
    P = {c: places("lap-" + c) for c in ("chase", "fp", "star")}
    for c, (t, s) in P.items():
        print(c, "%.1f s, %.0f m, passes %.0f m at %.1f s" % (t[-1], s[-1], LAP, np.interp(LAP, s, t) if s[-1] > LAP else -1))
    when = lambda c, m: float(np.interp(m, *(lambda t, s: (s + np.arange(len(s)) * 1e-4, t))(*P[c])))  # noqa: E731
    beat = 60 / 155.0; parts, at = [], 0.0
    for i, (m, c) in enumerate(CUTS):
        a = 0.0 if i == 0 else when(c, m); b = when(c, CUTS[i + 1][0]) if i + 1 < len(CUTS) else when(c, LAP + 60)
        n = max(2, round((b - a) / beat)); d = n * beat                     # every cut falls on a beat
        parts.append((c, a, d)); at += d
    total = at; print("%d pieces, %.1f s" % (len(parts), total))
    x = sum(sf.read(f"{LANE}/song/star_jar/{k}.ogg", dtype="float64", always_2d=True)[0] for k in ("base", "drive", "lead")); sr = sf.info(f"{LANE}/song/star_jar/base.ogg").samplerate
    n = int(total * sr); x = np.concatenate([x] * (n // len(x) + 1))[:n]; f = int(2.2 * sr); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    sf.write(OUT + "/run/song.wav", x * 0.7, sr, subtype="PCM_24")
    cmd = ["ffmpeg", "-y", "-v", "error"]; f = []
    for i, (c, a, d) in enumerate(parts):
        cmd += ["-ss", "%.4f" % a, "-t", "%.4f" % (d + 0.2), "-i", f"{OUT}/run/lap-{c}.mp4"]
        f.append(f"[{i}:v]trim=duration={d:.5f},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    f.append("".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,fade=t=out:st={total - 1.2:.3f}:d=1.2[v]")
    f.append(f"[{len(parts)}:a]loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000[a]")
    cmd += ["-i", OUT + "/run/song.wav", "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-r", "60", "-c:v", "libx264", "-preset", "fast", "-crf", "25", "-threads", "8", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT + "/star-jar-lap.mp4"]
    subprocess.run(cmd, check=True); print(OUT + "/star-jar-lap.mp4", "%.1f MB" % (os.path.getsize(OUT + "/star-jar-lap.mp4") / 1e6))


if __name__ == "__main__":
    film(sys.argv[2]) if sys.argv[1] == "film" else cut()
