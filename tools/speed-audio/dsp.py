"""Deterministic DSP and scale primitives for FALLKEEPER synthesized audio."""

from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import uuid
import wave
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np

SAMPLE_RATE = 32000
MAX_PEAK_DBFS = -3.2
MAX_PEAK_LINEAR = 10.0 ** (MAX_PEAK_DBFS / 20.0)  # ~0.6918

# D Dorian scale frequencies (A4 = 440 Hz): D, E, F, G, A, B, C
# Index 0..14 spans D3 .. D5 (two full octaves).
DORIAN_SEMITONES_FROM_A4 = [
    -19, -17, -16, -14, -12, -10, -9,   # D3 E3 F3 G3 A3 B3 C4
    -7,  -5,  -4,  -2,   0,   2,  3,    # D4 E4 F4 G4 A4 B4 C5
    5,   7,   8,  10,  12,  14, 15,     # D5 E5 F5 G5 A5 B5 C6
    17,                                 # D6
]

DORIAN_NAMES = [
    "D3", "E3", "F3", "G3", "A3", "B3", "C4",
    "D4", "E4", "F4", "G4", "A4", "B4", "C5",
    "D5", "E5", "F5", "G5", "A5", "B5", "C6",
    "D6",
]

# Pentatonic subset D E G A C across D3..D5 (11 notes) and D4..D6 (11 notes)
PENTATONIC_D3_D5_INDICES = [0, 1, 3, 4, 6, 7, 8, 10, 11, 13, 14]
PENTATONIC_D4_D6_INDICES = [7, 8, 10, 11, 13, 14, 15, 17, 18, 20, 21]


def midi_or_semi_to_hz(semitones_from_a4: float) -> float:
    return 440.0 * (2.0 ** (semitones_from_a4 / 12.0))


DORIAN_HZ = [midi_or_semi_to_hz(s) for s in DORIAN_SEMITONES_FROM_A4]


def deterministic_rng(name: str) -> np.random.Generator:
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "little")
    return np.random.default_rng(seed)


def snap_loop_freq(hz: float, duration_s: float) -> float:
    """Snap frequency to exact integer cycles over duration_s for seamless looping."""
    cycles = max(1, round(hz * duration_s))
    return cycles / duration_s


def cosine_fade_in(n: int) -> np.ndarray:
    t = np.linspace(0.0, math.pi, n, endpoint=False)
    return 0.5 * (1.0 - np.cos(t))


def cosine_fade_out(n: int) -> np.ndarray:
    t = np.linspace(0.0, math.pi, n, endpoint=False)
    return 0.5 * (1.0 + np.cos(t))


def apply_edge_fades(x: np.ndarray, fade_in_s: float = 0.005, fade_out_s: float = 0.015) -> np.ndarray:
    y = x.copy()
    n_in = min(len(y) // 4, max(1, int(round(fade_in_s * SAMPLE_RATE))))
    n_out = min(len(y) // 4, max(1, int(round(fade_out_s * SAMPLE_RATE))))
    y[:n_in] *= cosine_fade_in(n_in)
    y[-n_out:] *= cosine_fade_out(n_out)
    return y


def remove_dc(x: np.ndarray) -> np.ndarray:
    return x - np.mean(x)


def soft_clip(x: np.ndarray, drive: float = 1.0) -> np.ndarray:
    if drive <= 0.0:
        return x
    return np.tanh(x * drive) / math.tanh(drive)


def biquad_bandpass(x: np.ndarray, center_hz: float, q: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Direct-form II transposed constant-skirt-gain biquad bandpass filter."""
    w0 = 2.0 * math.pi * max(20.0, min(center_hz, sr * 0.45)) / sr
    alpha = math.sin(w0) / (2.0 * max(0.2, q))
    b0 = alpha
    b1 = 0.0
    b2 = -alpha
    a0 = 1.0 + alpha
    a1 = -2.0 * math.cos(w0)
    a2 = 1.0 - alpha

    b0 /= a0
    b1 /= a0
    b2 /= a0
    a1 /= a0
    a2 /= a0

    y = np.empty_like(x)
    z1 = 0.0
    z2 = 0.0
    for i in range(len(x)):
        xi = float(x[i])
        yi = b0 * xi + z1
        z1 = b1 * xi - a1 * yi + z2
        z2 = b2 * xi - a2 * yi
        y[i] = yi
    return y


def fft_bandpass(x: np.ndarray, low_hz: float, high_hz: float, roll_hz: float = 60.0) -> np.ndarray:
    """Zero-phase brick-wall/raised-cosine bandpass via real FFT."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SAMPLE_RATE)
    spec = np.fft.rfft(x)
    gain = np.ones_like(freqs)
    if low_hz > 0.0:
        lo0 = max(0.0, low_hz - roll_hz)
        lo_mask = (freqs >= lo0) & (freqs < low_hz)
        gain[freqs < lo0] = 0.0
        if np.any(lo_mask):
            gain[lo_mask] = 0.5 * (1.0 - np.cos(math.pi * (freqs[lo_mask] - lo0) / max(1e-6, low_hz - lo0)))
    if high_hz < SAMPLE_RATE * 0.5:
        hi1 = min(SAMPLE_RATE * 0.5, high_hz + roll_hz)
        hi_mask = (freqs > high_hz) & (freqs <= hi1)
        gain[freqs > hi1] = 0.0
        if np.any(hi_mask):
            gain[hi_mask] = 0.5 * (1.0 + np.cos(math.pi * (freqs[hi_mask] - high_hz) / max(1e-6, hi1 - high_hz)))
    return np.fft.irfft(spec * gain, n=n)


def periodic_filtered_noise(
    duration_s: float,
    rng: np.random.Generator,
    low_hz: float,
    high_hz: float,
    tilt_db_per_oct: float = -3.0,
    resonant_hz: float | None = None,
    resonant_q: float = 4.0,
    resonant_gain: float = 0.0,
) -> np.ndarray:
    """Generate a sample-exact C-infinity periodic noise loop via frequency-domain synthesis."""
    n = int(round(duration_s * SAMPLE_RATE))
    freqs = np.fft.rfftfreq(n, 1.0 / SAMPLE_RATE)
    # Randomize phases in frequency domain -> guaranteed periodic over n samples
    phases = rng.uniform(0.0, 2.0 * math.pi, size=len(freqs))
    amps = rng.normal(1.0, 0.25, size=len(freqs))
    amps = np.clip(amps, 0.1, 2.5)
    amps[0] = 0.0
    if n % 2 == 0:
        phases[-1] = 0.0

    # Spectral tilt (pink/brown/airy)
    safe_f = np.maximum(freqs, 20.0)
    tilt = (safe_f / 200.0) ** (tilt_db_per_oct / 6.0206)

    # Smooth raised-cosine passband
    band = np.ones_like(freqs)
    lo_roll = max(20.0, low_hz * 0.35)
    hi_roll = max(80.0, high_hz * 0.35)
    band[freqs < max(1.0, low_hz - lo_roll)] = 0.0
    lo_m = (freqs >= max(1.0, low_hz - lo_roll)) & (freqs < low_hz)
    if np.any(lo_m):
        u = (freqs[lo_m] - max(1.0, low_hz - lo_roll)) / max(1e-6, lo_roll)
        band[lo_m] = 0.5 * (1.0 - np.cos(math.pi * u))
    band[freqs > high_hz + hi_roll] = 0.0
    hi_m = (freqs > high_hz) & (freqs <= high_hz + hi_roll)
    if np.any(hi_m):
        u = (freqs[hi_m] - high_hz) / max(1e-6, hi_roll)
        band[hi_m] = 0.5 * (1.0 + np.cos(math.pi * u))

    mag = amps * tilt * band
    if resonant_hz is not None and resonant_gain > 0.0:
        bw = resonant_hz / max(0.5, resonant_q)
        lorentz = 1.0 / (1.0 + ((freqs - resonant_hz) / (0.5 * bw)) ** 2)
        mag = mag * (1.0 + resonant_gain * lorentz)

    spec = mag * np.exp(1j * phases)
    y = np.fft.irfft(spec, n=n)
    std = np.std(y)
    if std > 1e-9:
        y /= std
    return y


def modal_note(
    t: np.ndarray,
    f0: float,
    partials: Sequence[Tuple[float, float, float]],
    attack_s: float = 0.008,
) -> np.ndarray:
    """Additive modal note: partials = [(ratio, amp, decay_tau_s), ...]."""
    y = np.zeros_like(t)
    atk = np.minimum(1.0, t / max(1e-4, attack_s))
    atk = 0.5 * (1.0 - np.cos(math.pi * atk)) if attack_s > 0.002 else atk
    for ratio, amp, tau in partials:
        f = f0 * ratio
        if f >= SAMPLE_RATE * 0.47:
            continue
        env = atk * np.exp(-t / max(1e-4, tau))
        y += amp * env * np.sin(2.0 * math.pi * f * t)
    return y


def vowel_formants(x: np.ndarray, formants_hz: Sequence[Tuple[float, float, float]]) -> np.ndarray:
    """Apply parallel vocal formant resonators [(center_hz, q, weight), ...]."""
    y = np.zeros_like(x)
    for hz, q, w in formants_hz:
        y += w * biquad_bandpass(x, hz, q)
    return y


def normalize_peak(x: np.ndarray, target_dbfs: float) -> np.ndarray:
    target = min(MAX_PEAK_LINEAR, 10.0 ** (target_dbfs / 20.0))
    peak = float(np.max(np.abs(x)))
    if peak < 1e-9:
        return x
    return x * (target / peak)


def measure_stats(x: np.ndarray) -> Dict[str, float]:
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x * x)))
    peak_db = 20.0 * math.log10(max(peak, 1e-9))
    rms_db = 20.0 * math.log10(max(rms, 1e-9))
    # Integrated gated-approx loudness (K-weighted proxy on mono speech/music band)
    # Apply gentle high-shelf + high-pass approximation via FFT for LUFS estimate
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SAMPLE_RATE)
    spec = np.fft.rfft(x)
    hp = np.where(freqs < 60.0, (freqs / 60.0) ** 2, 1.0)
    shelf = 1.0 + 0.58 * np.clip((freqs - 1200.0) / 2000.0, 0.0, 1.0)
    kw = np.fft.irfft(spec * hp * shelf, n=n)
    mean_sq = float(np.mean(kw * kw))
    lufs_approx = -0.691 + 10.0 * math.log10(max(mean_sq, 1e-12))
    return {
        "duration_s": len(x) / SAMPLE_RATE,
        "peak_linear": peak,
        "peak_dbfs": peak_db,
        "rms_dbfs": rms_db,
        "lufs_approx": lufs_approx,
    }


def write_pcm16_wav(path: Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = np.round(clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def read_pcm16_wav(path: Path) -> Tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    pcm = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    return sr, pcm


def deterministic_guid(key: str) -> str:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"ashfall:newgame:audio:{key}").hex


def write_asset_meta(path: Path, is_folder: bool = False) -> None:
    meta_path = Path(str(path) + ".meta")
    guid = deterministic_guid(str(path.name) + ("/" if is_folder else ""))
    if is_folder:
        content = (
            "fileFormatVersion: 2\n"
            f"guid: {guid}\n"
            "folderAsset: yes\n"
            "DefaultImporter:\n"
            "  externalObjects: {}\n"
            "  userData: \n"
            "  assetBundleName: \n"
            "  assetBundleVariant: \n"
        )
    else:
        content = (
            "fileFormatVersion: 2\n"
            f"guid: {guid}\n"
            "DefaultImporter:\n"
            "  externalObjects: {}\n"
            "  userData: \n"
            "  assetBundleName: \n"
            "  assetBundleVariant: \n"
        )
    meta_path.write_text(content, encoding="utf-8")
