#!/usr/bin/env python3
"""Mixes the sound of the trailer: the song (music.py), the game's own effects laid on the cuts (edit.py SOUNDS), and the opening of the
logo. Nothing is ever played: the result is measured. Writes deliverables/trailer/mix.wav at -14 LUFS with the true peak under -1 dBTP."""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import music, edit  # noqa: E402

ROOT = os.path.abspath(HERE + "/../..")
OUT = ROOT + "/deliverables/trailer"
R23 = ROOT + "/Assets/StreamingAssets/PlayableR23/"
SR = 48000


def load(name):
    """A sound of the game by name: SpeedAudio, Voice030 (voice/...), Branding or a path under PlayableR23."""
    for p in (R23 + "SpeedAudio/" + name + ".wav", R23 + "Voice030/" + name.replace("voice/", "") + ".ogg", R23 + "Voice030/" + name.replace("voice/", "") + ".wav", R23 + "Branding/" + name + ".wav", R23 + name):
        if os.path.exists(p):
            x, sr = sf.read(p, dtype="float32", always_2d=True)
            if sr != SR:
                x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
            return np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    raise SystemExit("no sound " + name)


def tail(x, at, seconds, wet):
    """What rings after the last hit: the hit itself in a big room of filtered noise."""
    rng = np.random.default_rng(3)
    n = int(seconds * SR)
    room = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / (SR * seconds / 5.5))[:, None]
    room = sosfilt(butter(2, [90, 5200], "bandpass", fs=SR, output="sos"), room, axis=0)
    room /= np.sqrt((room ** 2).sum(0))
    src = x[at - int(1.6 * SR):at]
    size = len(src) + n
    wetx = np.fft.irfft(np.fft.rfft(src, size, axis=0) * np.fft.rfft(room, size, axis=0), size, axis=0)
    return wetx.astype(np.float32) * wet


def loudness(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    part = log[log.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", part).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", part).group(1)), float(re.search(r"LRA:\s+(-?[\d.]+)", part).group(1))


def cues():
    """Every sound with its beat: those written on a cut (fx: beats after the cut) and those of the whole film."""
    at = 0
    for s in edit.EDIT:
        for name, off, db, *more in s.get("fx", ()):
            yield name, at + off, db, dict(more[0]) if more else {}
        at += s["beats"]
    for name, off, db, *more in edit.SOUNDS:
        yield name, off, db, dict(more[0]) if more else {}


def loudest(x):
    """Where the sound hits, in samples: the top of its 20 ms loudness."""
    n = int(.02 * SR)
    e = np.convolve((x ** 2).sum(1), np.ones(n) / n, "same")
    return int(e.argmax())


def main():
    beats = sum(s["beats"] for s in edit.EDIT)
    total = round(beats * .4 * SR)
    song = music.bed(total)
    # the last bar of the song ends in the hit under the logo and rings out
    end = min(total, edit.SONG_END * music.BEAT)
    fade = int(.25 * SR)
    song[end - fade:end] *= np.linspace(1, 0, fade)[:, None] ** .7
    song[end:] = 0
    ring = tail(song, end - fade // 2, 3.2, .5)
    lo = end - int(1.6 * SR) - fade // 2
    song[lo:min(total, lo + len(ring))] += (ring * np.clip((np.arange(len(ring)) / SR - .9) / .6, 0, 1)[:, None])[:total - lo]
    fx, duck = np.zeros_like(song), np.ones(total, np.float32)
    placed = []
    for name, at, db, o in cues():
        x = load(name)
        if "cut" in o:
            x = x[:int(o["cut"] * SR)].copy()
            k = min(len(x), int(.06 * SR))
            x[-k:] *= np.linspace(1, 0, k)[:, None]
        if "skip" in o:
            x = x[int(o["skip"] * SR):]
        if "rate" in o:
            x = resample_poly(x, 100, int(100 * o["rate"]), axis=0).astype(np.float32)
        x = x * (10 ** (db / 20) / max(1e-6, np.abs(x).max()))
        pan = o.get("pan", 0)
        x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
        a = round(at * .4 * SR) - (loudest(x) if o.get("hit") else 0)
        if a < 0:
            x, a = x[-a:], 0
        b = min(total, a + len(x))
        if b <= a:
            continue
        fx[a:b] += x[:b - a]
        if o.get("duck"):
            g = 10 ** (-o["duck"] / 20)
            r = int(.08 * SR)
            env = np.ones(total, np.float32)
            env[max(0, a - r):min(total, b + 2 * r)] = g
            env = np.convolve(env, np.ones(r) / r, "same").astype(np.float32)
            duck = np.minimum(duck, env)
        placed.append((name, at))
    mix = song * duck[:, None] * edit.SONG_GAIN + fx
    # glue: a gentle limiter, then the loudness that is asked for
    raw, out = OUT + "/logs/raw-mix.wav", OUT + "/mix.wav"
    os.makedirs(OUT + "/logs", exist_ok=True)
    sf.write(raw, mix * .5, SR, subtype="FLOAT")
    gain = -14.0 - loudness(raw)[0]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.83:attack=2:release=60:level=0,aresample=48000", "-c:a", "pcm_s24le", out], check=True)
        i, peak, lra = loudness(out)
        if abs(i + 14) < .15:
            break
        gain += -14 - i
    print(f"{len(placed)} effects, {total / SR:.2f} s, {i:.1f} LUFS, true peak {peak:.1f} dBTP, range {lra:.1f} LU")


if __name__ == "__main__":
    main()
