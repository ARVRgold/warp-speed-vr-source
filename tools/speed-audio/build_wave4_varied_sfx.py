#!/usr/bin/env python3
"""Generate SPEED Wave 4 varied & envelope-filtered gameplay SFX pack.

Creates 20 rich, punchy, non-shrill 48 kHz mono 16-bit WAV cues in
Assets/StreamingAssets/PlayableR23/SpeedAudio/ with matching deterministic Unity .meta files:
  - boost_pad_1, boost_pad_2           (varied turbine-punch + envelope-filtered air boosts)
  - boost_ring, boost_ring_1, boost_ring_2 (resonant sky-gate harmonic whooshes)
  - boost_pickup_1, boost_pickup_2     (tactile canister snap + warm power swell)
  - kill_rush_1, kill_rush_2           (punk power-chord stabs in F & Ab complementary keys)
  - killstreak_ready_1, killstreak_ready_2 (crisp amp/radio tactical lock riffs)
  - glider_open, glider_open_1         (canvas/carbon wing snap + pneumatic sweep)
  - glider_fold                        (compact folding latch + downward air tuck)
  - momentum_hit, momentum_hit_1       (kinetic sub-crack + resonant crunch for high-speed hits)
  - track_surge, track_surge_1         (magnetic rail-catch envelope-filtered zip)
  - jump_pad_0, jump_pad_1, jump_pad_2 (deep resonant air-cannon vertical launch booms)

All cues are strictly band-shaped (<= -2.0 dBFS peak, < 5% energy above 4 kHz, zero NaNs,
clean fade-out to digital silence).
"""
from __future__ import annotations

import hashlib
import os
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path("/home/you/ashfall/speed")
OUT_DIR = ROOT / "Assets/StreamingAssets/PlayableR23/SpeedAudio"

META_TEMPLATE = """fileFormatVersion: 2
guid: {guid}
AudioImporter:
  externalObjects: {{}}
  serializedVersion: 6
  defaultSettings:
    loadType: 0
    sampleRateSetting: 0
    sampleRateOverride: 44100
    compressionFormat: 1
    quality: 1
    conversionMode: 0
  platformSettingOverrides: {{}}
  forceToMono: 0
  normalize: 1
  preloadAudioData: 1
  loadInBackground: 0
  ambisonic: 0
  3D: 1
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def deterministic_guid(rel: str) -> str:
    return hashlib.md5(("speed-wave4-sfx:" + rel).encode("utf-8")).hexdigest()


def svf_bandpass(x: np.ndarray, freq_hz: np.ndarray, q: float | np.ndarray) -> np.ndarray:
    """Time-varying state-variable resonant bandpass filter (envelope filter!)."""
    n = len(x)
    out = np.zeros(n, dtype=np.float64)
    low = 0.0
    band = 0.0
    q_arr = np.full(n, float(q)) if np.isscalar(q) else q
    f_arr = np.minimum(0.85, 2.0 * np.sin(np.pi * np.clip(freq_hz, 40.0, 9000.0) / SR))
    d_arr = 1.0 / np.maximum(0.6, q_arr)
    for i in range(n):
        f = f_arr[i]
        high = x[i] - low - d_arr[i] * band
        band += f * high
        low += f * band
        out[i] = band
    return out


def svf_lowpass(x: np.ndarray, freq_hz: np.ndarray, q: float = 0.9) -> np.ndarray:
    n = len(x)
    out = np.zeros(n, dtype=np.float64)
    low = 0.0
    band = 0.0
    f_arr = np.minimum(0.85, 2.0 * np.sin(np.pi * np.clip(freq_hz, 40.0, 9000.0) / SR))
    d = 1.0 / max(0.6, q)
    for i in range(n):
        f = f_arr[i]
        high = x[i] - low - d * band
        band += f * high
        low += f * band
        out[i] = low
    return out


def pink_noise(rng: np.random.Generator, n: int) -> np.ndarray:
    w = rng.standard_normal(n)
    b0 = b1 = b2 = 0.0
    out = np.empty(n, dtype=np.float64)
    for i in range(n):
        wi = w[i]
        b0 = 0.996 * b0 + wi * 0.055
        b1 = 0.982 * b1 + wi * 0.11
        b2 = 0.920 * b2 + wi * 0.22
        out[i] = b0 + b1 + b2 + wi * 0.12
    return out / (np.std(out) + 1e-9)


def warm_finish(x: np.ndarray, target_db: float = -2.2, lp_hz: float = 3800.0) -> np.ndarray:
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    x = x - np.mean(x)
    x = svf_lowpass(x, np.full(len(x), lp_hz), q=0.75)
    x = np.tanh(x * 1.15)
    # Clean 12 ms tail fade to digital zero
    fade = min(len(x) // 6, int(0.014 * SR))
    if fade > 0:
        x[-fade:] *= np.linspace(1.0, 0.0, fade) ** 2
    peak = float(np.max(np.abs(x))) + 1e-12
    gain = (10.0 ** (target_db / 20.0)) / peak
    return np.clip(x * gain, -0.98, 0.98)


def save_wav(name: str, samples: np.ndarray) -> dict:
    path = OUT_DIR / f"{name}.wav"
    pcm = np.round(samples * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    meta = OUT_DIR / f"{name}.wav.meta"
    if not meta.exists():
        meta.write_text(META_TEMPLATE.format(guid=deterministic_guid(f"{name}.wav")))
    # Audit metrics
    peak_db = 20.0 * np.log10(float(np.max(np.abs(samples))) + 1e-12)
    spec = np.abs(np.fft.rfft(samples)) ** 2
    freqs = np.fft.rfftfreq(len(samples), 1.0 / SR)
    hi_pct = 100.0 * float(np.sum(spec[freqs >= 4000.0])) / (float(np.sum(spec)) + 1e-12)
    return dict(name=name, frames=len(samples), peak_db=peak_db, hi4k_pct=hi_pct)


def gen_boost_pad(seed: int, base_hz: float, sweep_hi: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.95
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / 0.28)
    f_sweep = base_hz + (sweep_hi - base_hz) * (1.0 - np.exp(-t / 0.16)) * np.exp(-t / 0.65)
    whoosh = svf_bandpass(noise, f_sweep, q=3.2) * env
    # Sub turbine thump
    sub_f = 135.0 * np.exp(-t / 0.07) + 54.0
    sub = np.sin(2.0 * np.pi * np.cumsum(sub_f) / SR) * np.exp(-t / 0.14) * 0.72
    # Warm harmonic overdrive chime
    chime_f = base_hz * 0.85 * (1.0 + 0.55 * (1.0 - np.exp(-t / 0.12)))
    chime = np.tanh(np.sin(2.0 * np.pi * np.cumsum(chime_f) / SR) * 2.2) * np.exp(-t / 0.22) * 0.28
    return warm_finish(whoosh * 0.95 + sub + chime, target_db=-2.4, lp_hz=3500.0)


def gen_boost_ring(seed: int, root_hz: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.85
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / 0.24)
    # Dual resonant envelope filter gate whoosh
    f1 = 360.0 + 1750.0 * np.sin(np.minimum(np.pi, t / 0.34 * np.pi))
    f2 = 740.0 + 1400.0 * np.exp(-t / 0.14)
    air = svf_bandpass(noise, f1, q=4.5) * 0.7 + svf_bandpass(noise, f2, q=3.8) * 0.45
    # Warm resonant chordal ring (root + fifth + octave)
    tone = (
        0.50 * np.sin(2 * np.pi * root_hz * (1 + 0.12 * t) * t)
        + 0.35 * np.sin(2 * np.pi * root_hz * 1.498 * (1 + 0.10 * t) * t)
        + 0.20 * np.sin(2 * np.pi * root_hz * 2.0 * t)
    ) * np.exp(-t / 0.22)
    return warm_finish((air * env) * 0.88 + tone * 0.52, target_db=-2.5, lp_hz=3600.0)


def gen_boost_pickup(seed: int, root_hz: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.65
    t = np.arange(int(dur * SR)) / SR
    # Canister latch pop + warm rising charge chord
    pop_f = 290.0 * np.exp(-t / 0.018) + 85.0
    pop = np.sin(2 * np.pi * np.cumsum(pop_f) / SR) * np.exp(-t / 0.045) * 0.85
    hiss = svf_bandpass(pink_noise(rng, len(t)), 620.0 + 1650.0 * (1 - np.exp(-t / 0.14)), q=4.0) * np.exp(-t / 0.16) * 0.65
    ch = (np.sin(2 * np.pi * root_hz * t) + 0.6 * np.sin(2 * np.pi * root_hz * 1.5 * t)) * (1 - np.exp(-t / 0.02)) * np.exp(-t / 0.20) * 0.45
    return warm_finish(pop + hiss + ch, target_db=-2.6, lp_hz=3400.0)


def gen_kill_rush(seed: int, root_hz: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.90
    t = np.arange(int(dur * SR)) / SR
    # Punk distorted power-chord stab (root + fifth + octave) through a cab envelope filter!
    chord = np.zeros_like(t)
    for ratio, det in ((1.0, 0.997), (1.0, 1.003), (1.498, 0.998), (1.498, 1.002), (2.0, 1.0)):
        f = root_hz * ratio * det
        chord += np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t)
    chord = np.tanh(chord * 2.4) * (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.28)
    cab = svf_lowpass(chord, 680.0 + 2100.0 * np.exp(-t / 0.14), q=1.4)
    # Kick + snare snap on downbeat
    kick_f = 150.0 * np.exp(-t / 0.032) + 52.0
    kick = np.sin(2 * np.pi * np.cumsum(kick_f) / SR) * np.exp(-t / 0.11) * 0.85
    snare = svf_bandpass(pink_noise(rng, len(t)), np.full(len(t), 1150.0), q=1.6) * np.exp(-t / 0.06) * 0.45
    return warm_finish(cab * 0.85 + kick + snare, target_db=-2.8, lp_hz=3400.0)


def gen_killstreak_ready(seed: int, f1: float, f2: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.95
    t = np.arange(int(dur * SR)) / SR
    # Two-note tactical punk amp lock-in (punchy warm fifth jump)
    s1 = (t < 0.22).astype(np.float64)
    s2 = (t >= 0.20).astype(np.float64)
    env1 = s1 * (1 - np.exp(-t / 0.008)) * np.exp(-t / 0.11)
    t2 = np.maximum(0.0, t - 0.20)
    env2 = s2 * (1 - np.exp(-t2 / 0.008)) * np.exp(-t2 / 0.28)
    g1 = np.tanh((np.sin(2 * np.pi * f1 * t) + 0.5 * np.sin(2 * np.pi * f1 * 1.5 * t)) * 2.0) * env1
    g2 = np.tanh((np.sin(2 * np.pi * f2 * t) + 0.55 * np.sin(2 * np.pi * f2 * 1.5 * t)) * 2.1) * env2
    air = svf_bandpass(pink_noise(rng, len(t)), 500.0 + 1400.0 * np.exp(-t2 / 0.18), q=3.2) * env2 * 0.35
    return warm_finish(g1 * 0.65 + g2 * 0.85 + air, target_db=-3.2, lp_hz=3200.0)


def gen_glider_open(seed: int, pitch_mult: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.42
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    # Crisp canvas/carbon snap + upward sweeping envelope-filtered air billow
    snap_env = (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.055)
    billow_env = (1 - np.exp(-t / 0.025)) * np.exp(-t / 0.15)
    snap = svf_bandpass(noise, (420.0 + 1850.0 * np.exp(-t / 0.04)) * pitch_mult, q=2.8) * snap_env
    billow = svf_bandpass(noise, (190.0 + 720.0 * (1 - np.exp(-t / 0.08))) * pitch_mult, q=2.0) * billow_env
    latch_f = (220.0 * np.exp(-t / 0.025) + 95.0) * pitch_mult
    latch = np.sin(2 * np.pi * np.cumsum(latch_f) / SR) * np.exp(-t / 0.045) * 0.55
    return warm_finish(snap * 0.85 + billow * 0.95 + latch, target_db=-3.0, lp_hz=3500.0)


def gen_glider_fold(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.30
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    env = (1 - np.exp(-t / 0.008)) * np.exp(-t / 0.095)
    tuck = svf_bandpass(noise, 1150.0 * np.exp(-t / 0.09) + 180.0, q=2.6) * env
    click = np.sin(2 * np.pi * 165.0 * t) * np.exp(-t / 0.028) * 0.5
    return warm_finish(tuck * 0.9 + click, target_db=-4.0, lp_hz=3000.0)


def gen_momentum_hit(seed: int, base_hz: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.28
    t = np.arange(int(dur * SR)) / SR
    # Visceral kinetic sub-thump + crisp envelope-filtered crunch
    sub_f = base_hz * 2.2 * np.exp(-t / 0.022) + base_hz * 0.55
    sub = np.sin(2 * np.pi * np.cumsum(sub_f) / SR) * np.exp(-t / 0.075) * 0.95
    crack = svf_bandpass(pink_noise(rng, len(t)), 2100.0 * np.exp(-t / 0.03) + 420.0, q=3.2) * np.exp(-t / 0.048) * 0.78
    return warm_finish(sub + crack, target_db=-2.2, lp_hz=3400.0)


def gen_track_surge(seed: int, f_start: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.52
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    env = (1 - np.exp(-t / 0.015)) * np.exp(-t / 0.18)
    # Magnetic rail catch zip through sweeping resonant filter
    f_sw = f_start + 1350.0 * (1 - np.exp(-t / 0.12)) * np.exp(-t / 0.35)
    zip_air = svf_bandpass(noise, f_sw, q=4.8) * env
    hum = np.sin(2 * np.pi * (145.0 + 180.0 * (1 - np.exp(-t / 0.14))) * t) * env * 0.38
    return warm_finish(zip_air * 0.9 + hum, target_db=-3.2, lp_hz=3500.0)


def gen_jump_pad(seed: int, sub_base: float, whoosh_hi: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    dur = 0.72
    t = np.arange(int(dur * SR)) / SR
    noise = pink_noise(rng, len(t))
    # Massive vertical pneumatic air-cannon thump + upward rising filter sweep
    thump_f = sub_base * 2.6 * np.exp(-t / 0.035) + sub_base
    thump = np.sin(2 * np.pi * np.cumsum(thump_f) / SR) * (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.16) * 0.95
    air_f = 220.0 + whoosh_hi * (1 - np.exp(-t / 0.14)) * np.exp(-t / 0.55)
    air = svf_bandpass(noise, air_f, q=3.0) * (1 - np.exp(-t / 0.01)) * np.exp(-t / 0.24) * 0.85
    spring = np.sin(2 * np.pi * (sub_base * 2.2 * (1 + 1.15 * t)) * t) * np.exp(-t / 0.18) * 0.28
    return warm_finish(thump + air + spring, target_db=-2.2, lp_hz=3400.0)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("boost_pad_1", gen_boost_pad(401, 290.0, 1950.0)),
        ("boost_pad_2", gen_boost_pad(402, 340.0, 2250.0)),
        ("boost_ring", gen_boost_ring(410, 233.08)),      # Bb3
        ("boost_ring_1", gen_boost_ring(411, 277.18)),    # Db4
        ("boost_ring_2", gen_boost_ring(412, 311.13)),    # Eb4
        ("boost_pickup_1", gen_boost_pickup(421, 261.63)),
        ("boost_pickup_2", gen_boost_pickup(422, 311.13)),
        ("kill_rush_1", gen_kill_rush(431, 87.31)),       # F2 punk power chord
        ("kill_rush_2", gen_kill_rush(432, 103.83)),      # Ab2 punk power chord
        ("killstreak_ready_1", gen_killstreak_ready(441, 155.56, 233.08)),
        ("killstreak_ready_2", gen_killstreak_ready(442, 174.61, 261.63)),
        ("glider_open", gen_glider_open(450, 1.00)),
        ("glider_open_1", gen_glider_open(451, 1.12)),
        ("glider_fold", gen_glider_fold(455)),
        ("momentum_hit", gen_momentum_hit(460, 118.0)),
        ("momentum_hit_1", gen_momentum_hit(461, 138.0)),
        ("track_surge", gen_track_surge(470, 310.0)),
        ("track_surge_1", gen_track_surge(471, 390.0)),
        ("jump_pad_0", gen_jump_pad(480, 62.0, 1550.0)),
        ("jump_pad_1", gen_jump_pad(481, 68.0, 1800.0)),
        ("jump_pad_2", gen_jump_pad(482, 57.0, 1380.0)),
    ]
    for name, audio in jobs:
        r = save_wav(name, audio)
        print(f"ok  {r['name']:22s}  {r['frames']:6d} fr  peak {r['peak_db']:6.2f} dBFS  >4kHz {r['hi4k_pct']:4.2f}%")
        assert r["peak_db"] <= -1.95, f"{name} too hot: {r['peak_db']}"
        assert r["hi4k_pct"] < 5.0, f"{name} too harsh above 4kHz: {r['hi4k_pct']}"
    print(f"GENERATED & AUDITED {len(jobs)} WAVE 4 VARIED SFX FILES CLEANLY!")


if __name__ == "__main__":
    main()
