#!/usr/bin/env python3
"""Mixes the sound of the film about THE PIT: the song (music.py), the game's own sounds where the game itself made them (each clip's log says
which sound came when, how far away and from which side), and what edit.py adds by hand. Nothing is ever played: the result is measured.
Writes deliverables/trailer-040/mix.wav at -14 LUFS with the true peak under -1 dBTP.          mix.py --list: what lies where"""
import glob, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import music, edit  # noqa: E402

ROOT = os.path.abspath(HERE + "/../../..")
OUT = ROOT + "/deliverables/trailer-040"
R23 = ROOT + "/Assets/StreamingAssets/PlayableR23/"
SR, BEAT = 48000, .375
_files = {}


def path(name, take=0):
    """A sound of the game by name: the crawl's (Pit/Sound, takes _1.. in turn), its voices, SpeedAudio, a weapon's shot, Branding, or a path."""
    if name not in _files:
        c = sorted(glob.glob(f"{R23}Pit/Sound/{name}_[0-9].ogg"))
        for p in (f"Pit/Sound/{name}.ogg", f"Pit/Voice/{name}.ogg", f"SpeedAudio/{name}.wav", f"Voice030/{name}.ogg", f"HandsWeapons/audio/{name}-shot-0.wav", f"HandsWeapons/{name}-audio-shot-0.wav",
                  f"HandsWeapons/{name}-source-shot-0.wav", f"HandsWeapons/dual-{name}-shot-0.wav", f"HandsWeapons/{name}-shot-0.wav", f"Branding/{name}.wav", name):
            if not c and os.path.isfile(R23 + p):
                c = [R23 + p]
        _files[name] = c
    c = _files[name]
    return c[take % len(c)] if c else None


_sounds = {}


def load(name, take=0):
    p = path(name, take)
    if p is None:
        raise SystemExit("no sound " + name)
    if p not in _sounds:
        x, sr = sf.read(p, dtype="float32", always_2d=True)
        if sr != SR:
            x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
        _sounds[p] = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return _sounds[p]


def loudness(p):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    part = log[log.rindex("Summary:"):]
    return tuple(float(re.search(k + r":\s+(-?[\d.]+)", part).group(1)) for k in ("I", "Peak", "LRA"))


# how loud what the game says is laid under the song, by the kind of sound (first match counts); None: left out
LOUD = [
    (r"_idle|_move|_tick$|_tock$|oddsock_sleep|conveyor|water|carousel|belt|burner|laser|pendulum|lift$|ui_|steam", -27),
    (r"hurt_you|you_|heart|down_you|low_|pickup|checkpoint|room_clear|dry$", None),
    (r"_die|_slam|_split|_crash|boom|shirtgun_burst|_collapse|_fall$", -7),
    (r"_hit|^hit|_whack|_do_|weak_ping|_parry|_stick", -10),
    (r"_tell_|_spawn|_wake|_open|_laugh|_boil", -13),
    (r"_swing|_throw|_fire|_zap|_return", -13),
    (r"_hurt", -15),
    (r"glint|armor|dissolve|shot_wall|thump", -20),
]


def level(name):
    for k, db in LOUD:
        if re.search(k, name):
            return db
    return -18


def logged(s, start):
    """The sounds of one cut out of its clip's log: (name, take, second of the film, dB, pan, latest second)."""
    log = f"{OUT}/clips/{s['clip']}.log.txt"
    if not os.path.exists(log) or s.get("mute"):
        return
    speed, a, n = s.get("speed", 1.0), s["at_s"], s["beats"] * BEAT
    end, per, last = start + n, {}, {}
    rows = []
    for line in open(log):
        w = line.split()
        if not w or w[0] not in ("snd", "gun"):
            continue
        t = (float(w[1]) - a) / speed
        if not -.06 <= t < n - .04:
            continue
        if w[0] == "gun":
            rows.append((t, w[2], -11.0, 0.0))
        else:
            db = level(w[2])
            if db is None or path(w[2]) is None:
                continue
            far, pan = float(w[3]), float(w[4])
            rows.append((t, w[2], db - min(16, 7 * np.log2(max(1, far / 4))), pan * .7))
    rows.sort(key=lambda r: r[0])
    for t, name, db, pan in rows:
        if t - last.get(name, -9) < .07:  # the same sound twice at once
            continue
        last[name] = t
        k = int(t / .09)
        per.setdefault(k, 0)
        if per[k] >= 3:  # not more than three at once
            continue
        per[k] += 1
        yield name, int(t * 1000) + len(rows), start + max(0, t), db + s.get("gain", 0), pan, end


def cues():
    """Every sound: name, take, second, dB, options."""
    at = 0
    for s in edit.EDIT:
        for name, take, t, db, pan, end in logged(s, at * BEAT):
            yield name, take, t, db, dict(pan=pan, until=end + .22)
        for name, off, db, *more in s.get("fx", ()):
            yield name, 0, (at + off) * BEAT, db, dict(more[0]) if more else {}
        at += s["beats"]
    for name, off, db, *more in edit.SOUNDS:
        yield name, 0, off * BEAT, db, dict(more[0]) if more else {}


def loudest(x):
    """Where the sound hits, in samples: the top of its 20 ms loudness."""
    n = int(.02 * SR)
    return int(np.convolve((x ** 2).sum(1), np.ones(n) / n, "same").argmax())


def main():
    total = round(sum(s["beats"] for s in edit.EDIT) * BEAT * SR)
    song = music.bed(total)
    fx, duck, count = np.zeros_like(song), np.ones(total, np.float32), 0
    for name, take, at, db, o in cues():
        if "--list" in sys.argv:
            print(f"{at:7.2f} s  beat {at / BEAT:6.2f}  {db:6.1f} dB  {name}")
        x = load(name, o.get("take", take))
        if "skip" in o:
            x = x[int(o["skip"] * SR):]
        if "rate" in o:
            x = resample_poly(x, 100, int(100 * o["rate"]), axis=0).astype(np.float32)
        a = round(at * SR) - (loudest(x) if o.get("hit") else 0)
        cut = o.get("cut", 99)
        if "until" in o:
            cut = min(cut, o["until"] - at)
        if cut * SR < len(x):
            x = x[:max(64, int(cut * SR))].copy()
            k = min(len(x), int(.12 * SR))
            x[-k:] *= np.linspace(1, 0, k)[:, None]
        x = x * (10 ** (db / 20) / max(1e-6, np.abs(x).max()))
        pan = o.get("pan", 0)
        x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
        if a < 0:
            x, a = x[-a:], 0
        b = min(total, a + len(x))
        if b <= a:
            continue
        fx[a:b] += x[:b - a]
        if o.get("duck"):
            g, r = 10 ** (-o["duck"] / 20), int(.08 * SR)
            env = np.ones(total, np.float32)
            env[max(0, a - r):min(total, b + r)] = g
            duck = np.minimum(duck, np.convolve(env, np.ones(r) / r, "same").astype(np.float32))
        count += 1
    if "--list" in sys.argv:
        return
    os.makedirs(OUT + "/logs", exist_ok=True)
    raw, out = OUT + "/logs/raw-mix.wav", OUT + "/mix.wav"
    mix = song * duck[:, None] * edit.SONG_GAIN + fx
    sf.write(raw, mix * .5, SR, subtype="FLOAT")
    r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print(f"song {r(song * edit.SONG_GAIN):.1f} dB, effects {r(fx):.1f} dB")
    gain = -14.0 - loudness(raw)[0]
    for _ in range(5):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.83:attack=2:release=60:level=0,aresample=48000", "-c:a", "pcm_s24le", out], check=True)
        i, peak, lra = loudness(out)
        if abs(i + 14) < .1:
            break
        gain += -14 - i
    print(f"{count} effects, {total / SR:.2f} s, {i:.1f} LUFS, true peak {peak:.1f} dBTP, range {lra:.1f} LU")


if __name__ == "__main__":
    main()
