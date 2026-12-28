"""Measurement helpers for the FALLKEEPER cue bank (SOUND2).

Loudness follows ITU-R BS.1770: K-weighting (applied as its exact magnitude response in the frequency
domain, which is all that a mean-square measure needs), 400 ms blocks with 75 % overlap, absolute gate
-70 LUFS and relative gate -10 LU. For one-shots the momentary maximum (400 ms) is the number that
matters for "equal loudness across a ladder"; integrated loudness is reported too.
"""

from __future__ import annotations

import math
from typing import Dict, Sequence

import numpy as np


def _biquad_response(b: Sequence[float], a: Sequence[float], w: np.ndarray) -> np.ndarray:
    z1 = np.exp(-1j * w)
    z2 = z1 * z1
    return (b[0] + b[1] * z1 + b[2] * z2) / (a[0] + a[1] * z1 + a[2] * z2)


def k_weight_gain(freqs: np.ndarray, sr: int) -> np.ndarray:
    """|H(f)| of the BS.1770 K-weighting (high shelf + RLB high pass) at any sample rate."""
    w = 2.0 * math.pi * freqs / sr
    # Stage 1: high shelf, +4 dB above ~1.7 kHz.
    g_db, q, fc = 3.99984385397, 0.7071752369554193, 1681.9744509555319
    big_a = 10.0 ** (g_db / 40.0)
    w0 = 2.0 * math.pi * fc / sr
    alpha = math.sin(w0) / (2.0 * q)
    cw = math.cos(w0)
    sa = 2.0 * math.sqrt(big_a) * alpha
    b = [big_a * ((big_a + 1) + (big_a - 1) * cw + sa), -2 * big_a * ((big_a - 1) + (big_a + 1) * cw),
         big_a * ((big_a + 1) + (big_a - 1) * cw - sa)]
    a = [(big_a + 1) - (big_a - 1) * cw + sa, 2 * ((big_a - 1) - (big_a + 1) * cw), (big_a + 1) - (big_a - 1) * cw - sa]
    h1 = _biquad_response(b, a, w)
    # Stage 2: RLB high pass at ~38 Hz.
    fc, q = 38.13547087613982, 0.5003270373253953
    w0 = 2.0 * math.pi * fc / sr
    alpha = math.sin(w0) / (2.0 * q)
    cw = math.cos(w0)
    b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
    a = [1 + alpha, -2 * cw, 1 - alpha]
    h2 = _biquad_response(b, a, w)
    return np.abs(h1 * h2)


def k_weighted(x: np.ndarray, sr: int) -> np.ndarray:
    n = len(x)
    nfft = 1 << (n + 4096 - 1).bit_length()
    spec = np.fft.rfft(x, n=nfft)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    return np.fft.irfft(spec * k_weight_gain(freqs, sr), n=nfft)[:n]


def block_loudness(x: np.ndarray, sr: int, block_s: float = 0.4, overlap: float = 0.75) -> np.ndarray:
    y = k_weighted(x, sr)
    blk = int(round(block_s * sr))
    hop = max(1, int(round(blk * (1.0 - overlap))))
    if len(y) < blk:
        y = np.concatenate([y, np.zeros(blk - len(y))])
    starts = np.arange(0, len(y) - blk + 1, hop)
    sq = np.concatenate([[0.0], np.cumsum(y * y)])
    ms = (sq[starts + blk] - sq[starts]) / blk
    return -0.691 + 10.0 * np.log10(np.maximum(ms, 1e-20))


def integrated_lufs(x: np.ndarray, sr: int) -> float:
    lk = block_loudness(x, sr)
    gated = lk[lk > -70.0]
    if len(gated) == 0:
        return -70.0
    ms = 10.0 ** ((gated + 0.691) / 10.0)
    rel = -0.691 + 10.0 * math.log10(float(np.mean(ms))) - 10.0
    gated2 = gated[gated > rel]
    if len(gated2) == 0:
        return float(rel + 10.0)
    return float(-0.691 + 10.0 * math.log10(float(np.mean(10.0 ** ((gated2 + 0.691) / 10.0)))))


def momentary_max(x: np.ndarray, sr: int) -> float:
    return float(np.max(block_loudness(x, sr, 0.4, 0.9)))


def spectral_profile(x: np.ndarray, sr: int) -> Dict[str, float]:
    """Centroid and the share of energy in a few bands, over the whole clip."""
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    tot = float(np.sum(spec)) + 1e-30
    return {
        "centroid_hz": float(np.sum(freqs * spec) / tot),
        "share_below_200": float(np.sum(spec[freqs < 200]) / tot),
        "share_2k_6k": float(np.sum(spec[(freqs >= 2000) & (freqs < 6000)]) / tot),
        "share_above_6k": float(np.sum(spec[freqs >= 6000]) / tot),
    }


def stft_mag(x: np.ndarray, sr: int, n: int = 2048, hop: int = 256) -> tuple:
    if len(x) < n:
        x = np.concatenate([x, np.zeros(n - len(x))])
    w = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * w
    mag = np.abs(np.fft.rfft(frames, axis=1))
    return mag, np.fft.rfftfreq(n, 1.0 / sr), np.arange(mag.shape[0]) * hop / sr


def loop_movement(x: np.ndarray, sr: int) -> Dict[str, float]:
    """How much a loop moves: band-energy modulation depth and centroid wander (computed circularly)."""
    xx = np.concatenate([x, x[:4096]])
    mag, freqs, _ = stft_mag(xx, sr, 2048, 512)
    pw = mag ** 2
    edges = [100, 200, 400, 800, 1600, 3200, 6400]
    depths = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        e = np.sum(pw[:, (freqs >= lo) & (freqs < hi)], axis=1)
        if np.mean(e) <= 1e-12 * np.max(np.sum(pw, axis=1)):
            continue
        db = 10.0 * np.log10(np.maximum(e, 1e-20))
        depths.append(float(np.percentile(db, 95) - np.percentile(db, 5)))
    cen = np.sum(pw * freqs[None, :], axis=1) / np.maximum(np.sum(pw, axis=1), 1e-20)
    lvl = 10.0 * np.log10(np.maximum(np.sum(pw, axis=1), 1e-20))
    return {
        "band_mod_db_median": float(np.median(depths)) if depths else 0.0,
        "level_mod_db": float(np.percentile(lvl, 95) - np.percentile(lvl, 5)),
        "centroid_wander_pct": float(100.0 * np.std(cen) / max(1e-9, np.mean(cen))),
    }


def partial_ratios(x: np.ndarray, sr: int, f0: float, t0: float = 0.0, t1: float | None = None,
                   max_partials: int = 10, floor_db: float = -40.0) -> list:
    """Strongest spectral peaks (ratio to f0, level dB re strongest) in a window."""
    i0 = int(t0 * sr)
    i1 = len(x) if t1 is None else int(t1 * sr)
    seg = x[i0:i1]
    nfft = max(1 << 16, 1 << (len(seg) - 1).bit_length())
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n=nfft))
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    db = 20.0 * np.log10(np.maximum(spec / (np.max(spec) + 1e-30), 1e-12))
    pk = np.where((db[1:-1] > db[:-2]) & (db[1:-1] >= db[2:]) & (db[1:-1] > floor_db))[0] + 1
    pk = pk[freqs[pk] > f0 * 0.4]
    order = pk[np.argsort(-db[pk])]
    picked: list = []
    for p in order:
        if all(abs(freqs[p] - freqs[q]) > f0 * 0.08 for q in picked):
            picked.append(p)
        if len(picked) >= max_partials:
            break
    picked.sort()
    return [(round(float(freqs[p] / f0), 3), round(float(db[p]), 1)) for p in picked]


def peak_dbfs(x: np.ndarray) -> float:
    return 20.0 * math.log10(max(float(np.max(np.abs(x))), 1e-9))


def speaker_weighted(x: np.ndarray, sr: int, hp_hz: float = 250.0) -> np.ndarray:
    """A rough stand-in for small head-strap speakers: a 12 dB/octave high-pass at hp_hz."""
    n = len(x)
    nfft = 1 << (n + 4096 - 1).bit_length()
    f = np.fft.rfftfreq(nfft, 1.0 / sr)
    g = 1.0 / np.sqrt(1.0 + (hp_hz / np.maximum(f, 1.0)) ** 4)
    return np.fft.irfft(np.fft.rfft(x, nfft) * g, nfft)[:n]


def speaker_momentary_max(x: np.ndarray, sr: int) -> float:
    return momentary_max(speaker_weighted(x, sr), sr)


def speaker_integrated(x: np.ndarray, sr: int) -> float:
    return integrated_lufs(speaker_weighted(x, sr), sr)
