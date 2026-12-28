#!/usr/bin/env python3
"""Mixes the sound of the film about THE PIT: the song (music.py), the game's own sounds where the game itself made them (each clip's log says
which sound came when, how far away and from which side), and what edit.py adds by hand. Nothing is ever played: the result is measured.
Writes deliverables/trailer-055/mix.wav at -14 LUFS with the true peak under -1 dBTP.          mix.py --list: what lies where"""
import glob, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import music, edit  # noqa: E402

ROOT = os.path.abspath(HERE + "/../../..")
OUT = ROOT + "/deliverables/trailer-055"
R23 = ROOT + "/Assets/StreamingAssets/PlayableR23/"
SR, BEAT = 48000, .375
GUN = -15.0      # your gun in the arena; the others' are 6 dB softer
ONCE = {"shirtgun": ((0, "shirtgun_fire", -5.0), (.26, "shirtgun_back", -15.0), (.42, "shirtgun_shut", -15.0)), "records": ((0, "records", -6.0),), "drum12": ((0, "drum12", -9.0),), "axe": ()}
_files = {}


def path(name, take=0):
    """A sound of the game by name: the crawl's (Pit/Sound, takes _1.. in turn), its voices, SpeedAudio, a weapon's shot, Branding, or a path."""
    if name not in _files:
        c = sorted(glob.glob(f"{R23}Pit/Sound/{name}_[0-9].ogg"))
        if not c and os.path.isfile(f"{OUT}/voice/{name}.wav"):  # a line made for the film (friend_voice.py)
            c = [f"{OUT}/voice/{name}.wav"]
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
    (r"^highfive", -1),
    (r"_idle|_move|_tick$|_tock$|oddsock_sleep|conveyor|water|carousel|belt|burner|laser|pendulum|lift$|ui_|steam", -27),
    (r"hurt_you|you_|heart|down_you|low_|pickup|checkpoint|room_clear|dry$", None),
    (r"_die|_slam|_split|_crash|boom|shirtgun_burst|_collapse|_fall$", -5),
    (r"_hit|^hit|_whack|_do_|weak_ping|_parry|_stick", -7),
    (r"_tell_|_spawn|_wake|_open|_laugh|_boil", -10),
    (r"_swing|_throw|_fire|_zap|_return", -13),
    (r"_hurt", -13),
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
    rows, held = [], None
    for line in open(log):
        w = line.split()
        if s.get("arena") and len(w) > 1 and w[1] in ("trigger", "release", "foe"):  # an arena clip tells of triggers and of the other player's shots, not of sounds
            at = (float(w[0]) - a) / speed
            if w[1] == "trigger":
                held = at if float(w[0]) < s.get("dry", 1e9) else None  # from "dry" on the gun is still busy: a pull, but no shot in the picture
            elif w[1] == "release" and held is not None:
                if s["arena"] in ONCE:  # a big one: a shot for each pull, and the pump after it
                    rows += [(held + d / speed, name, db, 0.0) for d, name, db in ONCE[s["arena"]] if 0 <= held + d / speed < n - .04]
                else:
                    rows += [(held + .085 * k, s["arena"], GUN, 0.0) for k in range(int((at - held) / .085) + 1) if 0 <= held + .085 * k < n - .04]
                held = None
            elif w[1] == "foe" and 0 <= at < n:
                rows.append((at, "mp5", GUN - 6, .3) if w[2] == "shoots" else (at, "kill_confirm_head_0", -3.0, 0.0))
            continue
        if not w or w[0] not in ("snd", "gun", "fgun"):
            continue
        t = (float(w[1]) - a) / speed
        if not -.06 <= t < n - .04:
            continue
        if w[0] == "gun":
            rows.append((t, w[2], -11.0 + s.get("guns", 0), 0.0))
        elif w[0] == "fgun":  # a friend's shot: softer, from its side
            if path(w[2]):
                rows.append((t, w[2], -17.0 + s.get("guns", 0) - min(10, 5 * np.log2(max(1, float(w[3]) / 3))), float(w[4]) * .7))
        else:
            db = level(w[2])
            if db is None or path(w[2]) is None:
                continue
            far, pan = float(w[3]), float(w[4])
            rows.append((t, w[2], db - min(16, 7 * np.log2(max(1, far / 4))), pan * .7))
    if held is not None and s["arena"] not in ONCE:  # still pressed at the end of the clip
        rows += [(held + .085 * k, s["arena"], GUN, 0.0) for k in range(60) if 0 <= held + .085 * k < n - .04]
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


def even(x):
    """A spoken line, its quiet words lifted: 4:1 above a fifth of its loudest 30 ms."""
    n = int(.03 * SR)
    e = np.sqrt(np.convolve((x ** 2).sum(1), np.ones(n) / n, "same")) + 1e-6
    return x * np.convolve(np.minimum(1, (e.max() * .2 / e)) ** .75, np.ones(n) / n, "same").astype(np.float32)[:, None]


SPEECH = butter(2, [350, 3600], "band", fs=SR, output="sos")


def main():
    total = round(sum(s["beats"] for s in edit.EDIT) * BEAT * SR)
    song = music.bed(total)
    fx, said, duck, dip, press, count = np.zeros_like(song), np.zeros_like(song), np.ones(total, np.float32), np.zeros(total, np.float32), np.ones(total, np.float32), 0
    for name, take, at, db, o in cues():
        if "--list" in sys.argv:
            print(f"{at:7.2f} s  beat {at / BEAT:6.2f}  {db:6.1f} dB  {name}")
        x = load(name, o.get("take", take))
        if "skip" in o:
            x = x[int(o["skip"] * SR):]
        if "rate" in o:
            x = resample_poly(x, 100, int(100 * o["rate"]), axis=0).astype(np.float32)
        if "lp" in o:  # wind without its hiss
            x = sosfiltfilt(butter(3, o["lp"], "low", fs=SR, output="sos"), x, axis=0).astype(np.float32)
        a = round(at * SR) - (loudest(x) if o.get("hit") else 0)
        cut = o.get("cut", 99)
        if "until" in o:
            cut = min(cut, o["until"] - at)
        if cut * SR < len(x):
            x = x[:max(64, int(cut * SR))].copy()
            k = min(len(x), int(.12 * SR))
            x[-k:] *= np.linspace(1, 0, k)[:, None]
        if o.get("duck"):
            loud = np.convolve((x ** 2).sum(1), np.ones(1440) / 1440, "same") ** .5
            x = even(x[:min(len(x), int(np.nonzero(loud > .04 * loud.max())[0][-1]) + 2400)])  # the song comes back with the last word, not with the end of the file
        x = x * (10 ** (db / 20) / max(1e-6, np.abs(x).max()))
        if o.get("press"):  # the song steps back for a blow: at once, and back within .3 s
            h, k = max(0, round(at * SR) - 480), int(.32 * SR)
            low = 10 ** (-o["press"] / 20)
            env = np.concatenate([np.full(int(.06 * SR), low), low + (1 - low) * np.linspace(0, 1, k - int(.06 * SR)) ** 1.5]).astype(np.float32)[:total - h]
            press[h:h + len(env)] = np.minimum(press[h:h + len(env)], env)
        pan = o.get("pan", 0)
        x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
        if a < 0:
            x, a = x[-a:], 0
        b = min(total, a + len(x))
        if b <= a:
            continue
        (said if o.get("duck") else fx)[a:b] += x[:b - a]
        if o.get("duck"):
            g, r = 10 ** (-o["duck"] / 20), int(.08 * SR)
            env = np.ones(total, np.float32)
            env[max(0, a - r):min(total, b + r)] = g
            duck = np.minimum(duck, np.convolve(env, np.ones(r) / r, "same").astype(np.float32))
            dip = np.maximum(dip, np.convolve((env < 1) * (1 - 10 ** (-o.get("dip", 8) / 20)), np.ones(r) / r, "same").astype(np.float32))
        count += 1
    if "--list" in sys.argv:
        return
    os.makedirs(OUT + "/logs", exist_ok=True)
    raw, out = OUT + "/logs/raw-mix.wav", OUT + "/mix.wav"
    song = song * (duck * press)[:, None]
    song = (song - sosfiltfilt(SPEECH, song, axis=0) * dip[:, None]).astype(np.float32)  # room for the words, not only less of everything
    fx = fx * (1 - .5 * dip[:, None] / max(1e-6, dip.max()))
    if "--voice" in sys.argv:
        for name, take, at, db, o in cues():
            if o.get("duck"):
                a, b, w = max(0, round(at * SR)), min(total, round(at * SR) + len(load(name))), int(.05 * SR); b = max(a + w, a + int(np.nonzero(np.abs(said[a:b]).sum(1) > 1e-5)[0][-1]))
                e = lambda y: np.sqrt((sosfiltfilt(SPEECH, y[a:b], axis=0)[:(b - a) // w * w] ** 2).sum(1).reshape(-1, w).mean(1) + 1e-12)
                v, m = e(said), e(song * edit.SONG_GAIN + fx)
                d = 20 * np.log10(v / m)[v > v.max() * .18]
                print(f"{name:22} {a / SR:6.2f} to {b / SR:5.2f} s, over everything else in the speech band: median {np.median(d):.1f} dB, worst quarter {np.percentile(d, 25):.1f} dB")
    fx = fx + said
    mix = song * edit.SONG_GAIN + fx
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
