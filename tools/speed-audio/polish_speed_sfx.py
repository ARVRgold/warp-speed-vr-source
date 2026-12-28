#!/usr/bin/env python3
"""Wave 2D audio polish for SPEED: punk / realistic sound set, nothing piercing.

Aesthetic rule (author): every sound is realistic gun sound or punk rock; nothing ridiculously high-pitched.

Writes (48 kHz mono PCM16, same sample rate / channel count as the originals):
  MenuAudio/isolated_menu_click_00.wav   dry woody snare rim click (cross-stick)
  MenuAudio/isolated_menu_hover_00.wav   muted stick ghost tap (-9 dB under the click)
  MenuAudio/source.json                  rows for the two rewritten menu cues refreshed
  HandsWeapons/revive-{charge,ready,discharge}.wav   punk revive paddles (frame counts identical to originals)
  SpeedAudio/*.wav                       11 gameplay cues (skyroad_harden.wav is left alone)
  HandsWeapons/{katana-raise,blade-swing,knife-swing}.wav and the noisy/bright Expansion/Audio cues
                                         gently low-passed (frame count, rate, channels unchanged)

Idempotent: originals are copied once to <project>/.audio-backup-wave2d/ (outside Assets, never shipped) and
the tamed files are always re-derived from those backups, so re-running never filters twice.
The CC0 firearm shots and CC0 punk stems, and Construction/ (build sounds), are never written. One CC0 shot
(m60-source-shot-0.wav) is only *read* as the real-gun transient for ground_drone_fire.
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure  # noqa: E402

ROOT = HERE.parents[1]
SA = ROOT / "Assets/StreamingAssets/PlayableR23"
BACKUP = ROOT / ".audio-backup-wave2d"
SR = 48000
TWO_PI = 2.0 * math.pi
WRITTEN: list[Path] = []


# ------------------------------------------------------------------ io
def read_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2
        ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), "<i2").astype(np.float64) / 32768.0
    return sr, x.reshape(-1, ch)


def write_wav(path: Path, x: np.ndarray, sr: int) -> None:
    st = x if x.ndim == 2 else x[:, None]
    assert np.all(np.isfinite(st))
    pcm = np.round(np.clip(st, -1.0, 32767 / 32768) * 32768.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(st.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    WRITTEN.append(path)


def original(path: Path):
    """(sr, samples) of the pre-polish file; first call stores it in the backup folder."""
    rel = path.relative_to(ROOT)
    b = BACKUP / rel
    if not b.exists():
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, b)
    return read_wav(b)


# ------------------------------------------------------------------ dsp
def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "little"))


def filt(x, hp=None, lp=None, order=2, circular=False):
    """Zero-phase Butterworth-magnitude filter through the FFT (smooth, no ringing resonance)."""
    n = len(x)
    N = n if circular else int(2 ** math.ceil(math.log2(n + 16384)))
    X = np.fft.rfft(x, n=N)
    f = np.fft.rfftfreq(N, 1.0 / SR)
    H = np.ones_like(f)
    if lp:
        H *= 1.0 / np.sqrt(1.0 + (f / lp) ** (2 * order))
    if hp:
        H *= 1.0 / np.sqrt(1.0 + (hp / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * H, n=N)[:n]


def band(x, lo, hi, order=2, circular=False):
    return filt(x, hp=lo, lp=hi, order=order, circular=circular)


def mids(x, amt, lo=300.0, hi=1800.0):
    """Speaker-friendly weight: Quest's speakers barely reproduce <120 Hz, so add back the 0.3-1.8 kHz body of the cue."""
    return x + amt * band(x, lo, hi, 2)


def tt(n):
    return np.arange(n) / SR


def env_exp(t, tau, attack=0.002):
    return (1.0 - np.exp(-t / max(attack, 1e-5))) * np.exp(-t / tau)


def noise(n, r):
    return r.standard_normal(n)


def put(buf, s, at, gain=1.0):
    i = int(round(at * SR))
    if i >= len(buf):
        return
    m = min(len(s), len(buf) - i)
    buf[i:i + m] += gain * s[:m]


def norm(x):
    return x / max(1e-9, float(np.max(np.abs(x))))


def tail(x, secs=0.05):
    k = int(secs * SR)
    y = x.copy()
    y[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    return y


def release(x, secs):
    """Cosine release over the last `secs` so no building block ever ends with a click."""
    k = min(len(x), max(2, int(secs * SR)))
    y = x.copy()
    y[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    return y


def head(x, secs=0.002):
    k = max(1, int(secs * SR))
    y = x.copy()
    y[:k] *= np.sin(np.linspace(0, math.pi / 2, k)) ** 2
    return y


def room(x, rt=0.5, mix=0.2, lp=1800.0, hp=120.0, name="room"):
    """Tiny dark room tail: exponentially decaying filtered noise convolved with x (non-circular)."""
    r = rng("room:" + name)
    n = int(rt * 1.2 * SR)
    ir = filt(noise(n, r), hp=hp, lp=lp) * np.exp(-6.9 * np.arange(n) / (rt * SR))
    ir /= np.sqrt(np.sum(ir ** 2))
    N = int(2 ** math.ceil(math.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x + mix * wet * (np.std(x) / max(1e-9, np.std(wet)))


def modes(t, parts):
    """Damped sinusoid bank: (freq Hz, amp, tau s)."""
    y = np.zeros_like(t)
    for f, a, tau in parts:
        y += a * np.sin(TWO_PI * f * t) * np.exp(-t / tau)
    return y


# ------------------------------------------------------------------ punk building blocks
def guitar(freqs, dur, tau, drive=6.0, mute=False, cab_lp=3200.0, detune_cents=4.0, name="g", nh=14):
    """Overdriven guitar chord: additive plucked voices -> pre-HPF -> tanh -> cabinet low-pass."""
    r = rng("guitar:" + name)
    n = int(dur * SR)
    t = tt(n)
    x = np.zeros(n)
    for f in freqs:
        for dc in (-detune_cents, detune_cents):
            ff = f * 2 ** (dc / 1200.0)
            ph0 = r.uniform(0, TWO_PI)
            for k in range(1, nh + 1):
                if ff * k > cab_lp * 2.2:
                    break
                # pick position / pluck brightness: upper partials die faster, palm mute kills them quicker still
                dk = tau / (1.0 + (0.9 if mute else 0.35) * (k - 1))
                x += (1.0 / k) * np.sin(TWO_PI * ff * k * t * (1 + 0.0003 * k * k * 0.0) + ph0 * k) * np.exp(-t / dk)
    x *= (1.0 - np.exp(-t / 0.0012))
    x = release(x, min(0.05, 0.4 * dur))
    x = filt(x, hp=70, order=2)
    x = np.tanh(drive * x / max(1e-9, np.max(np.abs(x))))
    x = filt(x, hp=80, lp=cab_lp, order=3)
    x = x + 0.55 * band(x, 600, min(2600.0, cab_lp), 2)      # cab presence: crunch lives at 0.6-2.6 kHz, not in the sub
    return release(norm(x), min(0.04, 0.3 * dur))


def kick(dur=0.35, f0=48.0, f1=130.0, tau=0.13, click=0.25, name="kick"):
    n = int(dur * SR)
    t = tt(n)
    f = f0 + (f1 - f0) * np.exp(-t / 0.018)
    body = np.sin(TWO_PI * np.cumsum(f) / SR) * env_exp(t, tau, 0.001)
    cl = filt(noise(n, rng("kick:" + name)), lp=2200) * np.exp(-t / 0.004)
    return release(norm(body + click * norm(cl)), 0.06)


def snare(dur=0.3, tight=1.0, lp=4000.0, name="snare", body_f=190.0):
    n = int(dur * SR)
    t = tt(n)
    r = rng("snare:" + name)
    body = np.sin(TWO_PI * np.cumsum(body_f * (1 + 0.5 * np.exp(-t / 0.02))) / SR) * env_exp(t, 0.06 * tight, 0.0008)
    wires = band(noise(n, r), 1100, lp, 2) * env_exp(t, 0.085 * tight, 0.0006)
    crack = band(noise(n, r), 700, lp, 2) * np.exp(-t / 0.0035)
    x = 0.8 * norm(body) + 0.9 * norm(wires) + 0.7 * norm(crack)
    return release(norm(filt(x, hp=90, lp=lp, order=2)), 0.06)


# ------------------------------------------------------------------ loudness finishing
def finish(x, ref=None, peak_db=-2.0, lufs_trim=0.0, max_gain_db=24.0, lp=None, circular=False):
    """Match the original cue's integrated loudness (+trim) when measurable. Peaks that would exceed the ceiling are
    rounded by a soft tanh limiter (re-low-passed so it adds nothing above the cue's ceiling), then hard-scaled to peak_db."""
    x = x - np.mean(x)
    cap = 10 ** (peak_db / 20.0)
    matched = False
    if ref is not None and len(ref) > int(0.5 * SR):
        lt = measure.integrated_lufs(ref, SR) + lufs_trim
        lc = measure.integrated_lufs(x, SR)
        if lt > -69 and lc > -69:
            g = min(10 ** ((lt - lc) / 20.0), 10 ** (max_gain_db / 20.0))
            y = x * g
            if np.max(np.abs(y)) > cap:
                for _ in range(4):              # soft-limit, then top the gain up so loudness survives the rounding
                    z = cap * 1.15 * np.tanh(y / (cap * 1.15))
                    if lp:
                        z = filt(z, lp=lp, order=3, circular=circular)
                    d = lt - measure.integrated_lufs(z, SR)
                    if d < 0.3:
                        break
                    y = y * 10 ** (min(d, 3.0) / 20.0)
                x = z
            else:
                x = y
            matched = True
    pk = float(np.max(np.abs(x)))
    if (not matched) or pk > cap:
        x = x * (cap / max(pk, 1e-9))
    return x


# ================================================================ MENU
def menu_click():
    n = int(0.14 * SR)
    t = tt(n)
    r = rng("menu:click")
    # stick-on-hoop transient: ~1.5 ms of band-limited noise (wood "tock"), no content above ~3.5 kHz
    tick = band(noise(n, r), 500, 3200, 2) * np.exp(-t / 0.0012)
    # wooden hoop + shell body modes in the 420-1450 Hz warm region (cross-stick pitch around 520/870)
    body = modes(t, [(436.0, 1.0, 0.020), (523.0, 1.0, 0.030), (871.0, 0.75, 0.020), (1127.0, 0.35, 0.014),
                     (1442.0, 0.22, 0.010), (214.0, 0.55, 0.030)])
    # faint snare-wire sympathetic rattle under the click (kept <3.4 kHz, ~75 ms natural decay)
    wires = band(noise(n, r), 1300, 3400, 2) * env_exp(t, 0.026, 0.0008)
    x = 1.0 * norm(tick) + 0.95 * norm(body) * (1 - np.exp(-t / 0.0006)) + 0.22 * norm(wires)
    x = filt(x, hp=140, lp=3300, order=2)
    x = tail(head(x, 0.0004), 0.03)
    return finish(norm(x), None, peak_db=-4.0)


def menu_hover(click_peak_db=-4.0):
    n = int(0.075 * SR)
    t = tt(n)
    r = rng("menu:hover")
    tap = band(noise(n, r), 300, 1800, 2) * np.exp(-t / 0.0016)
    body = modes(t, [(318.0, 1.0, 0.010), (470.0, 0.8, 0.008), (700.0, 0.4, 0.006), (176.0, 0.6, 0.014)])
    x = 0.7 * norm(tap) + norm(body) * (1 - np.exp(-t / 0.0007))
    x = filt(x, hp=130, lp=1700, order=2)
    x = tail(head(x, 0.0008), 0.025)
    return norm(x) * 10 ** ((click_peak_db - 9.0) / 20.0)


# ================================================================ REVIVE
POWER_D = [73.42, 110.0, 146.83]          # drop-D power chord D2 A2 D3
POWER_B = [61.74, 92.50, 123.47, 185.0]   # baritone B1 F#2 B2 F#3


def revive_charge(frames):
    n = frames
    T = n / SR
    t = tt(n)
    r = rng("revive:charge")
    I = 0.12 + 0.88 * (t / T) ** 1.6                       # intensity 0.12 -> 1.0
    # transformer hum: 60 Hz family, even harmonics strong, gets angrier as it charges
    hum = np.zeros(n)
    for k, a in ((1, 0.55), (2, 1.0), (3, 0.5), (4, 0.55), (5, 0.28), (6, 0.22), (8, 0.12), (10, 0.07)):
        hum += a * np.sin(TWO_PI * 60.0 * k * t + r.uniform(0, TWO_PI)) * (1 + 0.05 * np.sin(TWO_PI * 0.7 * t + k))
    hum = np.tanh((1.2 + 3.0 * I) * hum / np.max(np.abs(hum)))
    hum = filt(hum, hp=55, lp=900 + 700 * I.mean(), order=2) * (0.18 + 0.55 * I)
    # sustained overdriven power chord swell, darker at the start, opening up as it charges
    swell = guitar(POWER_D, T, 40.0, drive=5.0, cab_lp=2000.0, name="chargeswell")
    swell *= np.exp(-t / 40.0)
    dark = filt(swell, lp=420, order=2)
    swell = (1 - I) * dark + I * swell
    swell *= 0.05 + 0.55 * I ** 2
    # palm-muted chug accelerating from ~1.5/s to ~8/s
    rate = 1.5 * (8.0 / 1.5) ** (t / T)
    phase = np.cumsum(rate) / SR
    ev = np.where(np.diff(np.floor(phase)) > 0)[0]
    chugs = np.zeros(n)
    chug_len = 0.17
    for j, i in enumerate(ev):
        at = i / SR
        if at > T - 0.08:
            break
        fr = POWER_D if j % 4 != 3 else [82.41, 123.47, 164.81]
        s = guitar(fr, chug_len, 0.05, drive=7.0, mute=True, cab_lp=1900.0, name=f"chug{j % 4}")
        put(chugs, s, at, 0.12 + 0.88 * float(I[min(i, n - 1)]))
    # low tension sub rising 52 -> 84 Hz
    sub = np.sin(TWO_PI * np.cumsum(52 + 32 * (t / T) ** 2) / SR) * (0.05 + 0.5 * I ** 2)
    x = 0.7 * hum + 0.55 * norm(swell) * (0.2 + 0.8 * I ** 1.5) + 0.75 * chugs + 0.15 * sub
    x = mids(filt(x, hp=60, lp=1900, order=3), 0.5)
    x = x * (0.55 + 0.45 * I)
    x = tail(head(x, 0.01), 0.04)
    return x


def revive_ready(frames):
    n = frames
    T = n / SR
    t = tt(n)
    hum = np.zeros(n)
    for k, a in ((2, 1.0), (1, 0.4), (3, 0.35), (4, 0.3)):
        hum += a * np.sin(TWO_PI * 60.0 * k * t + k)
    hum = np.tanh(2.2 * hum / np.max(np.abs(hum)))
    hum = filt(hum, hp=55, lp=700, order=2) * 0.28
    beats = np.zeros(n)
    at = 0.04
    j = 0
    while at < T - 0.3:
        period = 0.98 - 0.36 * (at / T)                    # quickens as the shock window runs out
        lub = guitar([98.0, 147.0], 0.3, 0.075, drive=5.0, mute=True, cab_lp=1400.0, name="lub")
        dub = guitar([82.41, 123.47], 0.3, 0.065, drive=5.0, mute=True, cab_lp=1300.0, name="dub")
        thump = np.sin(TWO_PI * np.cumsum(60 + 70 * np.exp(-tt(int(0.3 * SR)) / 0.03)) / SR) * env_exp(tt(int(0.3 * SR)), 0.1, 0.002)
        thump = release(thump, 0.1)
        put(beats, lub + 0.8 * thump, at, 1.0)
        put(beats, 0.72 * dub + 0.55 * thump, at + 0.19 + 0.01 * (j % 2), 1.0)
        at += period
        j += 1
    x = 0.95 * beats + hum
    x = mids(filt(x, hp=60, lp=1300, order=3), 0.4)
    x = tail(head(x, 0.02), 0.12)
    return x


def revive_discharge(frames):
    n = frames
    t = tt(n)
    r = rng("revive:discharge")
    # capacitor sub thump: 55 Hz chest punch with a quick pitch fall
    sub = np.sin(TWO_PI * np.cumsum(46 + 70 * np.exp(-t / 0.045) + 10) / SR) * env_exp(t, 0.16, 0.001)
    # baritone power chord slam
    chord = guitar(POWER_B, n / SR, 0.30, drive=9.0, cab_lp=3200.0, name="slam")
    # capacitor snap / bass-drum beater, kept below the 3.2 kHz ceiling
    snap = band(noise(n, r), 150, 3000, 2) * np.exp(-t / 0.006)
    kk = np.zeros(n)
    put(kk, kick(0.3, 42.0, 120.0, 0.12, 0.3, "dis"), 0.0, 1.0)
    x = 0.75 * norm(sub) + 1.1 * chord + 0.55 * norm(snap) + 0.4 * kk
    x = mids(filt(x, hp=35, lp=3200, order=2), 0.6)
    x = tail(head(x, 0.0006), 0.12)
    return x


# ================================================================ SPEED SFX
def sfx_boost_pad(n):
    t = tt(n)
    r = rng("polish:boost_pad")
    chord = guitar([73.42, 110.0, 146.83, 220.0], n / SR, 0.40, drive=9.0, cab_lp=3200.0, name="boostpad")
    # turbo air rush: low-mid noise swelling then draining (150-1400 Hz sweep), no hiss
    rush = noise(n, r)
    fc = 300 * 4.5 ** np.clip(t / 0.5, 0, 1)
    rs = np.zeros(n)
    lo = band(rush, 120, 500, 2)
    mid = band(rush, 250, 1000, 2)
    hi = band(rush, 450, 1500, 2)
    w = np.clip((fc - 300) / 1050, 0, 1)
    rs = (1 - w) * lo + w * (0.6 * mid + 0.7 * hi)
    rs = norm(rs) * (np.clip(t / 0.06, 0, 1) ** 2) * np.exp(-np.maximum(t - 0.28, 0) / 0.4)
    thump = np.sin(TWO_PI * np.cumsum(52 + 90 * np.exp(-t / 0.03)) / SR) * env_exp(t, 0.14, 0.001)
    x = 0.95 * chord * np.exp(-t / 0.55) + 0.8 * rs + 0.6 * thump
    x = room(x, 0.35, 0.12, 1500, 120, "bp")
    return tail(head(filt(x, hp=35, lp=3200, order=3), 0.0008), 0.12)


def sfx_boost_pickup(n):
    t = tt(n)
    sn = snare(0.3, 0.8, 3600, "pickup")
    chug = guitar([110.0, 164.81, 220.0], 0.22, 0.06, drive=7.0, mute=True, cab_lp=3000.0, name="pickup")
    pop = np.sin(TWO_PI * np.cumsum(64 + 90 * np.exp(-tt(int(0.3 * SR)) / 0.025)) / SR) * env_exp(tt(int(0.3 * SR)), 0.09, 0.001)
    pop = release(pop, 0.1)
    x = np.zeros(n)
    put(x, sn, 0.0, 1.0)
    put(x, chug, 0.075, 1.25)
    put(x, pop, 0.0, 0.4)
    x = room(x, 0.3, 0.12, 1400, 120, "pk")
    return tail(mids(filt(x, hp=40, lp=3400, order=3), 0.9), 0.1)


def sfx_kill_rush(n):
    t = tt(n)
    r = rng("polish:kill_rush")
    # overdriven bass slide A1 -> E2 -> back down a fourth (punk bass gliss), saw-ish via harmonic sum
    f = np.where(t < 0.62, 55.0 * (82.41 / 55.0) ** np.clip(t / 0.5, 0, 1), 82.41 * 2 ** (-np.clip((t - 0.62) / 0.6, 0, 1) * 5 / 12))
    ph = np.cumsum(f) / SR
    bass = np.zeros(n)
    for k in range(1, 12):
        bass += np.sin(TWO_PI * k * ph) / k
    bass = np.tanh(5.0 * norm(bass))
    bass = filt(bass, hp=40, lp=1300, order=3) * (np.clip(t / 0.01, 0, 1)) * np.exp(-np.maximum(t - 0.62, 0) / 0.35)
    # gritty double kick then a power chord punch
    kk = np.zeros(n)
    put(kk, kick(0.3, 46, 120, 0.12, 0.35, "kr1"), 0.0, 1.0)
    put(kk, kick(0.3, 46, 125, 0.12, 0.35, "kr2"), 0.11, 0.9)
    ch = guitar([73.42, 110.0, 146.83], 0.7, 0.28, drive=8.0, cab_lp=3000.0, name="krchord")
    x = np.zeros(n)
    put(x, ch, 0.24, 1.3)
    x = x + 0.7 * norm(bass) + 0.5 * kk
    x = room(x, 0.4, 0.12, 1400, 120, "kr")
    return tail(mids(filt(x, hp=35, lp=3000, order=3), 0.9), 0.2)


def sfx_killstreak_ready(n):
    t = tt(n)
    r = rng("polish:killstreak")
    # analog radio squelch: gated band-limited noise burst, 400-2800 Hz, ends with a soft click (no beep)
    sq = band(noise(n, r), 400, 2800, 2) * ((t < 0.12) * np.exp(-t / 0.05))
    sq = np.tanh(2.5 * norm(sq))
    pre = band(noise(n, r), 300, 2000, 2) * np.exp(-np.maximum(t - 0.12, 0) / 0.005) * (t >= 0.12) * (t < 0.14) * 0.5
    # two-chord punk stab riff: D5 power chord then F5 power chord, ring out
    c1 = guitar([146.83, 220.0, 293.66], 0.55, 0.20, drive=7.0, cab_lp=3200.0, name="ks1")
    c2 = guitar([174.61, 261.63, 349.23], 1.5, 0.55, drive=7.0, cab_lp=3200.0, name="ks2")
    x = np.zeros(n)
    put(x, c1, 0.2, 0.9)
    put(x, c2, 0.55, 1.0)
    x = x + 0.5 * norm(sq) + pre
    x = room(x, 0.5, 0.12, 1500, 120, "ks")
    return tail(filt(x, hp=60, lp=3400, order=3), 0.3)


def sfx_uav_launch(n):
    t = tt(n)
    T = n / SR
    r = rng("polish:uav_launch")
    # turboprop spool-up: blade-passing harmonics on a rising fundamental 62 -> 98 Hz, amplitude pulsing at blade rate
    f0 = 62 + 36 * (1 - np.exp(-t / 0.7))
    ph = np.cumsum(f0) / SR
    prop = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.9), (3, 0.75), (4, 0.6), (5, 0.45), (6, 0.35), (8, 0.22), (10, 0.12), (12, 0.07)):
        prop += a * np.sin(TWO_PI * k * ph + k)
    am = 0.82 + 0.18 * np.sin(TWO_PI * np.cumsum(f0 * 0.5) / SR)
    prop = np.tanh(1.8 * norm(prop * am))
    rum = band(noise(n, r), 80, 700, 2)
    swish = band(noise(n, r), 300, 1200, 2) * (0.6 + 0.4 * np.sin(TWO_PI * np.cumsum(f0 * 1.5) / SR))
    ramp = np.clip(t / 0.9, 0, 1) ** 1.3
    x = (0.9 * norm(prop) + 0.8 * norm(rum) + 0.35 * norm(swish)) * (0.25 + 0.75 * ramp)
    x = filt(x, hp=60, lp=1300, order=3)
    return tail(head(x, 0.02), 0.5)


def sfx_uav_ping(n):
    t = tt(n)
    # sonar / radar pulse, dark and soft: 390 Hz with a slower 340 Hz echo and a quiet 440 Hz second echo
    def ping(f, tau, a):
        return a * np.sin(TWO_PI * f * t) * (1 - np.exp(-t / 0.012)) * np.exp(-t / tau)
    x = np.zeros(n)
    for at, f, g in ((0.0, 390.0, 1.0), (0.78, 340.0, 0.38), (1.44, 440.0, 0.16)):
        s = ping(f, 0.20, 1.0) + 0.12 * ping(f * 2, 0.12, 1.0)
        put(x, s, at, g)
    x = room(x, 0.9, 0.35, 900, 150, "uav")
    return tail(filt(x, hp=120, lp=1000, order=2), 0.3)


def sfx_fpv_launch(n):
    t = tt(n)
    r = rng("polish:fpv_launch")
    # spool 140 -> 250 Hz fundamental across the four motors, with a throw-clack at the start
    sweep = (0.62 + 0.38 * (1 - np.exp(-t / 0.55)))
    x = np.zeros(n)
    for i, b in enumerate([232.0, 238.0, 245.0, 252.0]):
        ph = TWO_PI * np.cumsum(b * sweep * (1 + 0.004 * np.sin(TWO_PI * (5 + i) * t))) / SR
        for k, a in ((1, 0.9), (2, 1.0), (3, 0.8), (4, 0.55), (5, 0.4), (6, 0.28), (8, 0.15)):
            x += a * np.sin(k * ph + 0.9 * i * k)
    x = np.tanh(1.1 * norm(x))
    wash = band(noise(n, r), 140, 1100, 2)
    clack = band(noise(n, r), 300, 2600, 2) * np.exp(-t / 0.012)
    thump = np.sin(TWO_PI * np.cumsum(70 + 80 * np.exp(-t / 0.02)) / SR) * env_exp(t, 0.1, 0.001)
    amp = np.clip(t / 0.35, 0, 1) ** 1.5
    y = (0.9 * norm(x) + 0.45 * norm(wash)) * (0.2 + 0.8 * amp) + 0.5 * norm(clack) + 0.5 * thump
    y = filt(y, hp=100, lp=2400, order=3)
    return tail(head(y, 0.004), 0.2)


def sfx_fpv_buzz(n):
    """Exactly periodic over n samples: every tone has an integer number of cycles in the loop."""
    t = tt(n)
    T = n / SR                                  # 2.000 s
    r = rng("polish:fpv_buzz")
    x = np.zeros(n)
    for i, b in enumerate([230.0, 237.5, 244.0, 251.5]):   # all multiples of 0.5 Hz
        wob = 0.30 * np.sin(TWO_PI * (2 + i) * t / T * 1.0 * (T / T)) if False else 0.30 * np.sin(TWO_PI * (2.0 + i) * t)
        ph = TWO_PI * b * t + wob
        for k, a in ((1, 0.9), (2, 1.0), (3, 0.8), (4, 0.55), (5, 0.4), (6, 0.28), (8, 0.15)):
            x += a * np.sin(k * ph + 0.9 * i * k)
    x = np.tanh(1.1 * norm(x))
    wash = filt(noise(n, r), hp=140, lp=1100, order=2, circular=True)
    am = 1.0 + 0.10 * np.sin(TWO_PI * 5.0 * t) + 0.06 * np.sin(TWO_PI * 1.0 * t + 1.0)
    y = (0.9 * norm(x) + 0.5 * norm(wash)) * am
    y = filt(y, hp=100, lp=2400, order=3, circular=True)
    return y


def sfx_ground_drone_deploy(n):
    t = tt(n)
    r = rng("polish:gdd")
    # heavy metallic clunk: low iron modes + latch tick
    clunk = modes(t, [(118.0, 1.0, 0.12), (173.0, 0.9, 0.10), (231.0, 0.7, 0.08), (352.0, 0.55, 0.07),
                      (517.0, 0.4, 0.05), (771.0, 0.25, 0.04), (1090.0, 0.15, 0.03)])
    clunk = clunk * (1 - np.exp(-t / 0.0007))
    tick = band(noise(n, r), 250, 3000, 2) * np.exp(-t / 0.006)
    # low engine spooling underneath: 38 -> 62 Hz firing rate harmonic stack + rumble
    rpm = 34 + 30 * (1 - np.exp(-np.maximum(t - 0.1, 0) / 0.55))
    ph = np.cumsum(rpm) / SR
    eng = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.9), (3, 0.7), (4, 0.5), (5, 0.35), (6, 0.25), (8, 0.12)):
        eng += a * np.sin(TWO_PI * k * ph)
    eng = np.tanh(1.8 * norm(eng)) * (t > 0.1) * np.clip((t - 0.1) / 0.3, 0, 1)
    eng = filt(eng, hp=30, lp=450, order=2) + 0.7 * band(noise(n, r), 40, 220, 2) * np.clip((t - 0.1) / 0.4, 0, 1) * 0.1
    # punk snare thud as the legs lock out
    sn = snare(0.3, 1.2, 2600, "gdd", 140.0)
    x = np.zeros(n)
    put(x, 0.9 * norm(clunk) + 0.35 * norm(tick), 0.0, 1.0)
    put(x, sn, 0.42, 0.8)
    x = x + 0.5 * norm(eng) * np.exp(-np.maximum(t - 1.0, 0) / 0.3)
    x = room(x, 0.4, 0.1, 1200, 80, "gdd")
    return tail(mids(filt(x, hp=28, lp=3000, order=3), 0.8), 0.25)


def load_gun():
    p = SA / "HandsWeapons/m60-source-shot-0.wav"      # CC0 recording, read-only here
    sr, x = read_wav(p)
    assert sr == SR and x.shape[1] == 1
    return x[:, 0]


def sfx_ground_drone_fire(n):
    gun = load_gun()[: int(0.5 * SR)]
    gun = gun / max(1e-9, np.max(np.abs(gun)))
    x = np.zeros(n)
    r = rng("polish:gdf")
    # 3-round burst, ~600 rpm, each round a slightly different resampling of the real shot (heavier = lower pitch)
    for j, (at, rate, g) in enumerate(((0.0, 0.88, 1.0), (0.105, 0.84, 0.88), (0.212, 0.80, 0.84))):
        idx = np.arange(0, len(gun) - 1, rate)
        s = np.interp(idx, np.arange(len(gun)), gun)
        s = filt(s, hp=45, lp=4200, order=3)
        s = s * np.cos(np.linspace(0, math.pi / 2, len(s))) ** 0.5
        put(x, s, at, g)
        tt_ = tt(int(0.3 * SR))
        thump = release(np.sin(TWO_PI * np.cumsum(60 + 70 * np.exp(-tt_ / 0.02)) / SR) * env_exp(tt_, 0.07, 0.001), 0.1)
        put(x, thump, at, 0.55 * g)
    x = room(x, 0.55, 0.16, 1500, 120, "gdf")
    return tail(filt(x, hp=40, lp=4200, order=3), 0.25)


def sfx_fpv_explode(n):
    t = tt(n)
    r = rng("polish:fpv_explode")
    # concussive blast: Friedlander-like overpressure through a warm low-pass + deep chest thump
    blast = band(noise(n, r), 40, 2200, 2) * (1 - np.exp(-t / 0.0006)) * np.exp(-t / 0.075)
    boom = np.sin(TWO_PI * np.cumsum(32 + 78 * np.exp(-t / 0.09)) / SR) * env_exp(t, 0.45, 0.002)
    # debris and rumble: low band noise that decays over ~2.5 s, plus sparse low-mid clatter
    rum = band(noise(n, r), 35, 380, 2) * (1 - np.exp(-t / 0.02)) * np.exp(-t / 0.95)
    deb = np.zeros(n)
    for _ in range(46):
        at = 0.08 + r.exponential(0.55)
        if at > 2.6:
            continue
        m = int(0.03 * SR)
        d = band(noise(m, r), 250, 2400, 2) * np.exp(-tt(m) / 0.007)
        put(deb, d, at, r.uniform(0.04, 0.2) * math.exp(-at / 1.0))
    x = 0.9 * norm(blast) + 1.0 * norm(boom) + 0.9 * norm(rum) + 0.7 * deb / max(1e-9, np.max(np.abs(deb)))
    x = room(x, 1.1, 0.14, 700, 40, "fe")
    return tail(filt(x, hp=22, lp=2400, order=3), 0.5)


SFX_LP = {"boost_pad": 3200.0, "boost_pickup": 3400.0, "kill_rush": 3000.0, "killstreak_ready": 3400.0, "uav_launch": 1300.0,
          "uav_ping": 1000.0, "fpv_launch": 2400.0, "fpv_explode": 2400.0, "ground_drone_deploy": 3000.0, "ground_drone_fire": 4200.0}

SPEED_SFX = [
    ("boost_pad", sfx_boost_pad), ("boost_pickup", sfx_boost_pickup), ("kill_rush", sfx_kill_rush),
    ("killstreak_ready", sfx_killstreak_ready), ("uav_launch", sfx_uav_launch), ("uav_ping", sfx_uav_ping),
    ("fpv_launch", sfx_fpv_launch), ("fpv_buzz", sfx_fpv_buzz), ("fpv_explode", sfx_fpv_explode),
    ("ground_drone_deploy", sfx_ground_drone_deploy), ("ground_drone_fire", sfx_ground_drone_fire),
]


# ================================================================ taming existing bright clips
TAME = [   # (file, low-pass corner Hz, loop?, filter order, max make-up gain)
    ("HandsWeapons/katana-raise.wav", 3200, False, 3, 4.0), ("HandsWeapons/blade-swing.wav", 3500, False, 3, 4.0),
    ("HandsWeapons/knife-swing.wav", 3500, False, 3, 4.0),
    ("Expansion/Audio/grapple/tug.wav", 3800, False, 3, 4.0),
    ("Expansion/Audio/jetpack/ignite.wav", 3800, False, 3, 4.0), ("Expansion/Audio/jetpack/sputter.wav", 3800, False, 3, 4.0),
    ("Expansion/Audio/melee/clash.wav", 3600, False, 3, 4.0), ("Expansion/Audio/melee/parry.wav", 3600, False, 3, 4.0),
    ("Expansion/Audio/melee/swish-heavy.wav", 3500, False, 3, 4.0), ("Expansion/Audio/melee/swish-light.wav", 3500, False, 3, 4.0),
    ("Expansion/Audio/smoke/fade.wav", 3800, False, 3, 4.0), ("Expansion/Audio/smoke/hiss-loop.wav", 3800, True, 3, 4.0),
    ("Expansion/Audio/smoke/pop.wav", 3600, False, 3, 4.0),
    ("Expansion/Audio/vehicle/boost.wav", 3800, False, 3, 4.0), ("Expansion/Audio/vehicle/enter.wav", 3600, False, 3, 4.0),
    ("Expansion/Audio/vehicle/exit.wav", 3600, False, 3, 4.0), ("Expansion/Audio/vehicle/skid.wav", 3800, True, 3, 4.0),
    ("Expansion/Audio/web/attach.wav", 3600, False, 3, 4.0), ("Expansion/Audio/web/creak.wav", 3600, False, 3, 4.0),
]


def flash_ring():
    """The flashbang ring was a pure 3.32 kHz sine (peak of ear sensitivity = the most piercing thing in the game).
    Keep its exact level envelope but ring at ~1.2 kHz with a slow beat, which reads as muffled ears instead of a whistle."""
    p = SA / "Expansion/Audio/flash/ring.wav"
    sr, x0 = original(p)
    x0 = x0[:, 0]
    k = int(0.02 * SR)
    env = np.sqrt(np.convolve(x0 ** 2, np.ones(k) / k, "same")) * math.sqrt(2.0)
    t = tt(len(x0))
    tone = 0.5 * np.sin(TWO_PI * 1183.0 * t) + 0.5 * np.sin(TWO_PI * 1196.0 * t + 0.7) + 0.12 * np.sin(TWO_PI * 2379.0 * t)
    y = tone * env
    y *= np.max(np.abs(x0)) / max(1e-9, np.max(np.abs(y)))
    y = head(y, 0.003)
    write_wav(p, y, sr)


def tame(rel, lp, loop, order, max_gain):
    p = SA / rel
    sr, x0 = original(p)
    ch = x0.shape[1]
    y = np.stack([filt(x0[:, c], lp=lp, order=order, circular=loop) for c in range(ch)], axis=1)
    pk0, pk1 = np.max(np.abs(x0)), np.max(np.abs(y))
    r0, r1 = np.sqrt(np.mean(x0 ** 2)), np.sqrt(np.mean(y ** 2))
    g = min(r0 / max(r1, 1e-9), pk0 / max(pk1, 1e-9), max_gain)          # keep rms, never exceed the original peak
    y = y * g
    cap = 10 ** (-2.0 / 20)
    if np.max(np.abs(y)) > cap:
        y *= cap / np.max(np.abs(y))
    assert len(y) == len(x0)
    write_wav(p, y, sr)


# ================================================================ main
def update_menu_manifest():
    path = SA / "MenuAudio/source.json"
    data = json.loads(path.read_text())
    for row in data["cues"]:
        if row["file"] in ("isolated_menu_click_00.wav", "isolated_menu_hover_00.wav"):
            p = SA / "MenuAudio" / row["file"]
            b = p.read_bytes()
            sr, x = read_wav(p)
            row.update({"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "sample_rate": sr,
                        "channels": x.shape[1], "frames": len(x), "seconds": round(len(x) / sr, 3),
                        "source": "tools/speed-audio/polish_speed_sfx.py (punk rim click, wave 2D)"})
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    BACKUP.mkdir(exist_ok=True)
    # --- menu
    for f in ("isolated_menu_click_00.wav", "isolated_menu_hover_00.wav"):
        p = SA / "MenuAudio" / f
        sr, x0 = original(p)
        assert sr == SR and x0.shape[1] == 1
    write_wav(SA / "MenuAudio/isolated_menu_click_00.wav", menu_click(), SR)
    write_wav(SA / "MenuAudio/isolated_menu_hover_00.wav", menu_hover(), SR)
    update_menu_manifest()
    # --- revive paddles (frame counts identical to the originals; charge is scrubbed by charge fraction)
    lps = {"revive-charge": 1900.0, "revive-ready": 1300.0, "revive-discharge": 3200.0}
    for name, fn, peak, trim in (("revive-charge", revive_charge, -4.0, 4.0), ("revive-ready", revive_ready, -3.0, 3.0),
                                 ("revive-discharge", revive_discharge, -2.5, 5.0)):
        p = SA / "HandsWeapons" / f"{name}.wav"
        sr, x0 = original(p)
        assert sr == SR and x0.shape[1] == 1
        y = fn(len(x0))
        y = finish(y, x0[:, 0], peak_db=peak, lufs_trim=trim, lp=lps[name])
        write_wav(p, y, SR)
    # --- SPEED gameplay cues
    for name, fn in SPEED_SFX:
        p = SA / "SpeedAudio" / f"{name}.wav"
        sr, x0 = original(p)
        assert sr == SR and x0.shape[1] == 1
        y = fn(len(x0))
        if name != "fpv_buzz":
            y = head(y, 0.0015)                                    # one-shots start from silence: no onset click
        if name == "fpv_buzz":
            y = finish(y, x0[:, 0], peak_db=-3.0, lp=2400.0, circular=True)    # keeps the exact periodicity
        else:
            y = finish(y, x0[:, 0], peak_db=-2.0, lp=SFX_LP[name])
        write_wav(p, y, SR)
    # --- tame bright clips
    for rel, lp, loop, order, max_gain in TAME:
        tame(rel, lp, loop, order, max_gain)
    flash_ring()
    print("wrote", len(WRITTEN), "files")
    for p in WRITTEN:
        print("  ", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
