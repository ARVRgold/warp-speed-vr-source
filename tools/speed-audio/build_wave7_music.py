#!/usr/bin/env python3
"""Warp Speed Wave 7 (stream A, playtest-1 item 5): soundtrack variety.

Outputs (deterministic, numpy + ffmpeg/libvorbis):
  Assets/StreamingAssets/PlayableR23/Soundscape/Playlist/*.ogg      in-match playlist, 48 kHz stereo Vorbis q3
  Assets/StreamingAssets/PlayableR23/Soundscape/Playlist/playlist.json   titles, credits, licence, hashes, loudness
  Assets/Ashfall/Integration/Playable/UI/Resources/R28MatchStart_{1..8}.wav   match-start sting variants

Every track is a CC0 recording (Ragnar Random "Rock Music Pack", OpenGameArt; "Flesh and Blood", OpenGameArt
punk-hardcore pack). Sources and licence pages are kept in campaign/speed/audio/sources/ (page.html per pack).

Decisive endings: the source loops are seamless, so a track is the loop played 1-2 times and then a "button":
the band's own next downbeat (the real attack, ~60 ms) followed by a phase-vocoder freeze of that chord that rings
~1 s (lows ring longer than highs, like a real amp + cymbal) and is choked in 60 ms, then digital silence. A short
synthesized kick + dark crash (fix_punk_jingles recipe) makes the hit land. No fade-outs.

Match-start stings keep the R26MatchStart contract: count-in clicks, riff downbeat at exactly sample 46 080
(0.96 s), riff for 1-2 bars of the source, then the same freeze button on the source's own downbeat.

0.2.0 (playtest b3 item 14): each source loop is rebalanced (rebalance.py) before the track is built; loudness is
still matched to the exploration stem. Re-render the playlist only:  --no-stings

Usage: python3 tools/speed-audio/build_wave7_music.py [--sources DIR] [--no-stings] [--no-rebalance] [--only ids]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import uuid
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fix_punk_jingles as F  # noqa: E402  (kick, crash recipes; SR = 48000)
import measure as M  # noqa: E402
import rebalance as RB  # noqa: E402  (0.2.0: more bass + drums, less guitar)

ROOT = HERE.parents[1]
SR = 48000
SOURCES = Path("/home/you/ashfall/campaign/speed/audio/sources")
PLAYLIST_DIR = ROOT / "Assets/StreamingAssets/PlayableR23/Soundscape/Playlist"
RES_DIR = ROOT / "Assets/Ashfall/Integration/Playable/UI/Resources"
STEM = ROOT / "Assets/StreamingAssets/PlayableR23/Soundscape/exploration.wav"
MATCH0 = RES_DIR / "R26MatchStart.wav"
DOWNBEAT = 46_080
RING_S = 1.05          # button: freeze ring length before the choke
CHOKE_S = 0.06
PEAK_DBFS = -1.6
RMP = "Ragnar Random"
RMP_URL = "https://opengameart.org/content/rock-music-pack"
FNB_URL = "https://opengameart.org/content/punk-hardcore"

# file, title, loops, artist, url, short id. One pass for the three additions. Legacy seamless loops (analyze_tracks.py: tail <= 0.2 s, no end slope).
TRACKS = [
    ("oga-rock-music-pack/09_-_chick_with_weapon.ogg", "Chick With Weapon", 1, RMP, RMP_URL, "chick_with_weapon"),
    ("oga-rock-music-pack/04_-_artificial_devil.ogg", "Artificial Devil", 1, RMP, RMP_URL, "artificial_devil"),
    ("oga-rock-music-pack/13_-_welcome_to_warp_zone.ogg", "Welcome to Warp Zone", 1, RMP, RMP_URL, "warp_zone"),
    ("oga-rock-music-pack/29_-_cheap_speed_think_fast.ogg", "Cheap Speed Think Fast", 2, RMP, RMP_URL, "cheap_speed"),
    ("oga-rock-music-pack/07_-_downtown_destruction.ogg", "Downtown Destruction", 2, RMP, RMP_URL, "downtown_destruction"),
    ("oga-rock-music-pack/21_-_castle_nosferatu.ogg", "Castle Nosferatu", 2, RMP, RMP_URL, "castle_nosferatu"),
    ("oga-rock-music-pack/30_-_tower_of_the_vampire.ogg", "Tower of the Vampire", 1, RMP, RMP_URL, "tower_of_the_vampire"),
    ("oga-rock-music-pack/26_-_anarchy_in_the_toadstool_kingdom.ogg", "Anarchy in the Toadstool Kingdom", 1, RMP, RMP_URL, "anarchy_toadstool"),
    ("oga-rock-music-pack/11_-_this_mad_gnosis.ogg", "This Mad Gnosis", 2, RMP, RMP_URL, "this_mad_gnosis"),
    ("oga-rock-music-pack/12_-_dinosaur_spirit_guide.ogg", "Dinosaur Spirit Guide", 2, RMP, RMP_URL, "dinosaur_spirit_guide"),
    ("oga-rock-music-pack/03_-_hammer_of_the_berserker.ogg", "Hammer of the Berserker", 2, RMP, RMP_URL, "hammer_berserker"),
    ("oga-punk-hardcore/flesh_and_blood.mp3", "Flesh and Blood", 2, "Pro Sensory", FNB_URL, "flesh_and_blood"),
]
STING_TRACKS = ["cheap_speed", "downtown_destruction", "castle_nosferatu", "tower_of_the_vampire",
                "anarchy_toadstool", "this_mad_gnosis", "dinosaur_spirit_guide", "hammer_berserker"]


# ------------------------------------------------------------------------------------------------ io
def decode(path: Path) -> np.ndarray:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768.0
    return x.reshape(-1, ch)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lufs(x: np.ndarray) -> float:
    """BS.1770-style integrated loudness, stereo power sum, absolute + relative gating."""
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    p = sum(M.k_weighted(x[:, c], SR) ** 2 for c in range(x.shape[1]))
    sq = np.concatenate([[0.0], np.cumsum(p)])
    starts = np.arange(0, len(p) - blk + 1, hop)
    ms = (sq[starts + blk] - sq[starts]) / blk
    lk = -0.691 + 10 * np.log10(np.maximum(ms, 1e-20))
    g = ms[lk > -70]
    rel = -0.691 + 10 * math.log10(float(np.mean(g))) - 10
    g2 = ms[(lk > -70) & (lk > rel)]
    return float(-0.691 + 10 * math.log10(float(np.mean(g2))))


def db(v: float) -> float:
    return 20 * math.log10(max(v, 1e-12))


def hf_share(x: np.ndarray) -> float:
    m = x.mean(1)[: SR * 60]
    s = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR)
    return float(s[f > 4000].sum() / s.sum())


# ------------------------------------------------------------------------------------------------ analysis
def onset_curve(x: np.ndarray, n: int = 2048, hop: int = 256):
    m = x.mean(1)
    frames = (len(m) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(frames)[:, None]
    spec = np.abs(np.fft.rfft(m[idx] * np.hanning(n), axis=1))
    lg = np.log1p(100 * spec)
    flux = np.maximum(0, np.diff(lg, axis=0))
    f = np.fft.rfftfreq(n, 1 / SR)
    low = flux[:, f < 180].sum(1); broad = flux[:, f < 6000].sum(1)
    on = low / (low.mean() + 1e-9) + broad / (broad.mean() + 1e-9)
    return np.concatenate([[0.0], on]), hop


def strongest_onset(on: np.ndarray, hop: int, t0: float, t1: float) -> int:
    a, b = max(1, int(t0 * SR / hop)), max(2, int(t1 * SR / hop))
    k = a + int(np.argmax(on[a:b]))
    return k * hop + 1024  # frame centre -> sample


def refine_attack(x: np.ndarray, s: int) -> int:
    """Walk back from a detected onset to where the attack starts (energy rises above 25 % of its 30 ms peak)."""
    m = np.abs(x.mean(1))
    w = m[max(0, s - 1200): s + 1440]
    env = np.convolve(w, np.ones(96) / 96, "same")
    pk = int(np.argmax(env)); thr = 0.25 * env[pk]
    i = pk
    while i > 0 and env[i] > thr:
        i -= 1
    return max(0, s - 1200) + i


def grid_of(src: np.ndarray) -> tuple[float, float, int]:
    """Beat and bar of a seamless loop. The loop holds a whole number of bars, so candidates are L / (4 n); the one
    whose beat, bar and two-bar lags carry the most onset autocorrelation wins (FFT autocorrelation, 70-240 bpm)."""
    on, hop = onset_curve(src)
    o = on - on.mean(); n = len(o)
    spec = np.fft.rfft(o, 2 * n)
    ac = np.fft.irfft(np.abs(spec) ** 2)[:n]
    fps = SR / hop; L = len(src) / SR
    best = (-1e9, 0.0, 0)
    for bars in range(4, 400):
        beat = L / (4 * bars); bpm = 60 / beat
        if bpm < 70 or bpm > 240:
            continue
        score = sum(np.interp(m * beat * fps, np.arange(n), ac) * wgt for m, wgt in ((1, 1.0), (2, 0.8), (4, 1.0), (8, 0.8)))
        score *= (1.3 if abs(bpm - round(bpm)) < 0.06 else 1.0) * (1.15 if bars % 4 == 0 else 1.0)  # composers loop whole phrases at integer tempi
        if score > best[0]:
            best = (score, beat, bars)
    return best[1], best[1] * 4, best[2]


# ------------------------------------------------------------------------------------------------ button
def pv_freeze(x: np.ndarray, a: int, ring_s: float, n: int = 8192, hop: int = 1024) -> np.ndarray:
    """Phase-vocoder freeze of the sound at sample a: same chord, same band, rings with frequency-dependent decay."""
    w = np.hanning(n)
    frames = int(ring_s * SR / hop) + n // hop + 1
    out = np.zeros((frames * hop + n, 2))
    f = np.fft.rfftfreq(n, 1 / SR)
    tau = 0.62 / (1.0 + (f / 1100.0) ** 1.25) + 0.03                       # s: lows ring, highs (crash wash) die fast
    k = np.arange(len(f))
    for c in range(2):
        X = [np.fft.rfft(x[a + i * hop: a + i * hop + n, c] * w) for i in range(4)]
        mag = np.mean([np.abs(v) for v in X], axis=0)
        dphi = np.angle(X[1]) - np.angle(X[0]) - 2 * np.pi * k * hop / n
        dphi = (dphi + np.pi) % (2 * np.pi) - np.pi
        omega = 2 * np.pi * k / n + dphi / hop                                # true rad/sample per bin
        ph = np.angle(X[1]).copy()
        for i in range(frames):
            env = np.exp(-(i * hop / SR) / tau)
            out[i * hop: i * hop + n, c] += np.fft.irfft(mag * env * np.exp(1j * ph), n) * w
            ph += omega * hop
    out /= 0.375 * n / hop
    return out


def button(x: np.ndarray, h: int, level_ref: float) -> np.ndarray:
    """Real attack at h (60 ms) crossfading into the frozen ring, choked, plus kick + dark crash accent."""
    att = int(0.06 * SR); xf = int(0.035 * SR)
    ring = pv_freeze(x, h + att - xf, RING_S + 0.2)
    n = att + int(RING_S * SR) + int(CHOKE_S * SR)
    y = np.zeros((n, 2))
    y[:att] = x[h:h + att]
    fade = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
    y[att - xf:att] *= (1 - fade)[:, None]
    seg = ring[: n - (att - xf)]
    seg[:xf] *= fade[:, None]
    y[att - xf:] += seg
    ch = int(CHOKE_S * SR)
    y[-ch:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, ch)))[:, None]
    acc = int(0.6 * SR)
    accent = 0.55 * F.kick(acc)[:, None] + 0.22 * F.crash(acc, 9) * (1 - F.smoothstep(0.25, 0.55, np.arange(acc) / SR))[:, None]
    y[:acc] += accent * level_ref / 0.25
    return y


# ------------------------------------------------------------------------------------------------ tracks
def soft_limit(x: np.ndarray, ceiling: float) -> np.ndarray:
    knee = 0.8 * ceiling
    a = np.abs(x)
    over = a > knee
    y = x.copy()
    y[over] = np.sign(x[over]) * (knee + (ceiling - knee) * np.tanh((a[over] - knee) / (ceiling - knee)))
    return y


def build_track(src: np.ndarray, loops: int, sid: str = "") -> tuple[np.ndarray, dict]:
    L = len(src)
    body = np.concatenate([src] * loops + [src[: SR * 2]])                  # + the next downbeat material
    start_rms = math.sqrt(float(np.mean(src[: int(0.4 * SR)] ** 2)))
    loop_rms = math.sqrt(float(np.mean(src ** 2)))
    on, hop = onset_curve(body[(loops - 1) * L:])
    # These two recordings already trail off. End on the band's last strong phrase.
    cut = {"artificial_devil": 69.60, "warp_zone": 60.93}.get(sid)
    if cut is not None:
        h = refine_attack(src, strongest_onset(on, hop, cut-.065, cut+.045))
        where = "phrase"
    elif start_rms > 0.5 * loop_rms:
        h = loops * L                                                        # loop seam: the loop's own downbeat
        where = "seam"
    else:                                                                    # quiet loop start: strongest hit near the end
        rel = strongest_onset(on, hop, (L / SR) - 6.0, (L / SR) - 0.4)
        h = (loops - 1) * L + refine_attack(body[(loops - 1) * L:], rel)
        where = "late-hit"
    level = math.sqrt(float(np.mean(src[-SR * 4:] ** 2)))
    if cut is not None: level = math.sqrt(float(np.mean(src[h-4*SR:h]**2)))
    y = np.concatenate([body[:h], button(body, h, level), np.zeros((int(0.06 * SR), 2))])
    return y, {"button_at_s": round(h / SR, 3), "button": where}


def finish_track(y: np.ndarray, target: float) -> tuple[np.ndarray, dict]:
    g = 10 ** ((target - lufs(y)) / 20)
    y = y * g
    pk = float(np.max(np.abs(y)))
    ceiling = 10 ** (PEAK_DBFS / 20)
    limited = pk > ceiling
    if limited:
        y = soft_limit(y, ceiling)
    y[-int(0.06 * SR):] = 0.0
    return y, {"gain_db": round(db(g), 2), "limited": bool(limited)}


def encode(wav: Path, ogg: Path) -> None:
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-map_metadata", "-1", "-c:a", "libvorbis",
                           "-q:a", "3", "-ar", str(SR), "-ac", "2", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(ogg)])


def tail_report(y: np.ndarray) -> dict:
    a = np.max(np.abs(y), axis=1)
    last = int(np.where(a > 3 / 32768)[0][-1])
    env = [db(math.sqrt(float(np.mean(y[last - int(s * SR): last - int((s - 0.5) * SR)] ** 2)))) for s in (6.0, 3.5, 1.5)]
    return {"last_audible_s": round(last / SR, 3), "rms_db_6s_3.5s_1.5s_before_end": [round(v, 1) for v in env]}


# ------------------------------------------------------------------------------------------------ stings
def build_sting(src: np.ndarray, ref_mmax: float, sid: str = "") -> tuple[np.ndarray, dict]:
    beat, bar, bars = grid_of(src)
    bpm = 60 / beat
    n = len(src)
    # riff entry: the bar line nearest the loudest 4 s of the first 40 s; button: the source's own bar line 1-2 bars later
    rms = np.array([math.sqrt(float(np.mean(src[i:i + SR * 4] ** 2))) for i in range(0, min(n, SR * 40) - SR * 4, SR)])
    s0 = int(np.argmax(rms)) * SR
    r_grid = int(round(round(s0 / (bar * SR)) * bar * SR))
    # The opening bars of Tower are almost entirely low synth. Start on its lead line.
    if sid == "tower_of_the_vampire":
        r_grid = round(16 * bar * SR)
    span = bar if bar >= 1.1 else 2 * bar
    if span > 2.6:
        span = bar / 2
    kb = int(round(span / beat))
    h_grid = r_grid + int(round(span * SR))
    r = refine_attack(src, r_grid + 480); h = refine_attack(src, h_grid + 480)
    if abs(r - r_grid) > 0.03 * SR: r = r_grid
    if abs(h - h_grid) > 0.03 * SR: h = h_grid
    level = math.sqrt(float(np.mean(src[r:h] ** 2)))
    riff = src[max(0,r-96):h].copy()
    if r < 96:
        riff = np.pad(riff, ((96-r,0),(0,0)))
    riff[:96] *= np.linspace(0, 1, 96)[:, None]
    btn = button(src, h, level)
    total = DOWNBEAT + len(riff) - 96 + len(btn) + int(0.06 * SR)
    x = np.zeros((total, 2))
    sub = beat if beat <= 0.32 else beat / 2
    clicks = [DOWNBEAT - int(round(k * sub * SR)) for k in range(1, 5) if k * sub <= 0.92]
    rng = np.random.default_rng(777)
    for c0 in clicks:
        clen = int(0.028 * SR); t = np.arange(clen) / SR
        stick = (np.sin(2 * math.pi * 1650.0 * t) * 0.55 + np.sin(2 * math.pi * 2940.0 * t) * 0.35
                 + rng.normal(0.0, 0.25, clen)) * np.exp(-t / 0.0045)
        x[c0:c0 + clen] += (stick * 0.9 * level / 0.25)[:, None]
    x[DOWNBEAT - 96: DOWNBEAT - 96 + len(riff)] += riff
    x[DOWNBEAT - 96 + len(riff): DOWNBEAT - 96 + len(riff) + len(btn)] += btn
    x[DOWNBEAT:DOWNBEAT + 14400] += F.downbeat_accent(14400) * level / 0.25 * 0.6
    g = 10 ** ((ref_mmax - M.momentary_max(x.mean(1), SR)) / 20)
    x *= g
    pk = float(np.max(np.abs(x))); ceiling = 10 ** (-2.0 / 20)
    if pk > ceiling:
        x = soft_limit(x, ceiling)
    x[-int(0.06 * SR):] = 0.0
    return x, {"bpm": round(bpm, 2), "bars_in_loop": bars, "riff_from_s": round(r / SR, 3), "button_after_beats": kb,
               "clicks_s": [round(c / SR, 3) for c in sorted(clicks)], "seconds": round(len(x) / SR, 3)}


def write_meta(path: Path, importer: str) -> None:
    guid = uuid.uuid5(uuid.NAMESPACE_URL, "speed:wave7:audio:" + str(path.relative_to(ROOT))).hex
    meta = Path(str(path) + ".meta")
    if importer == "audio":
        body = ("AudioImporter:\n  externalObjects: {}\n  serializedVersion: 7\n  defaultSettings:\n    serializedVersion: 2\n"
                "    loadType: 1\n    sampleRateSetting: 0\n    sampleRateOverride: 48000\n    compressionFormat: 1\n"
                "    quality: 0.8\n    conversionMode: 0\n  platformSettingOverrides: {}\n  forceToMono: 0\n  normalize: 0\n"
                "  preloadAudioData: 1\n  loadInBackground: 0\n  ambisonic: 0\n  3D: 0\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    elif importer == "folder":
        body = "folderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    else:
        body = "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    meta.write_text(f"fileFormatVersion: 2\nguid: {guid}\n" + body)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sources", default=str(SOURCES))
    ap.add_argument("--only", default="", help="comma list of short ids (tracks) to rebuild")
    ap.add_argument("--no-stings", action="store_true")
    ap.add_argument("--no-rebalance", action="store_true", help="0.1.0 balance (skip the 0.2.0 bass/drums rebalance)")
    a = ap.parse_args()
    src_dir = Path(a.sources)
    stem = read_wav(STEM)
    target = lufs(stem)
    ref_mmax = M.momentary_max(read_wav(MATCH0).mean(1), SR)
    print(f"target loudness (exploration stem) {target:.2f} LUFS; R26MatchStart momentary max {ref_mmax:.2f} LUFS")
    PLAYLIST_DIR.mkdir(parents=True, exist_ok=True)
    write_meta(PLAYLIST_DIR, "folder")
    only = set(filter(None, a.only.split(",")))
    rows, decoded = [], {}
    old = {}
    pj = PLAYLIST_DIR / "playlist.json"
    if pj.exists():
        old = {r["id"]: r for r in json.loads(pj.read_text())["tracks"]}
    with tempfile.TemporaryDirectory() as tmp:
        for rel, title, loops, artist, url, sid in TRACKS:
            p = src_dir / rel
            ogg = PLAYLIST_DIR / f"{sid}.ogg"
            if not a.no_stings and sid in STING_TRACKS:
                decoded[sid] = decode(p)
            if only and sid not in only and sid in old and ogg.exists():
                rows.append({**old[sid], "title": title, "artist": artist, "source_url": url}); continue
            src = decoded.get(sid)
            if src is None: src = decode(p)
            if not a.no_rebalance:
                src = RB.process_loop(src)                                       # 0.2.0: circular, loop stays seamless
            y, info = build_track(src, loops, sid)
            y, fin = finish_track(y, target)
            wav = Path(tmp) / f"{sid}.wav"
            write_wav(wav, y)
            encode(wav, ogg)
            write_meta(ogg, "default")
            back = decode(ogg)
            row = {"id": sid, "file": ogg.name, "title": title, "artist": artist, "licence": "CC0 1.0", "source_url": url,
                   "source_file": Path(rel).name, "source_sha256": sha(p), "sha256": sha(ogg), "bytes": ogg.stat().st_size,
                   "seconds": round(len(back) / SR, 3), "loops": loops, "lufs": round(lufs(back), 2),
                   "peak_dbfs": round(db(float(np.max(np.abs(back)))), 2), "hf_share_pct": round(100 * hf_share(back), 2),
                   "rebalance": "none" if a.no_rebalance else "v020 bass+drums up, guitars down (rebalance.py)",
                   **info, **fin, **tail_report(back)}
            rows.append(row)
            print(f"  {sid:24s} {row['seconds']:6.1f}s {row['bytes'] / 1e6:5.2f} MB  {row['lufs']:6.2f} LUFS  peak {row['peak_dbfs']:6.2f}  "
                  f">4k {row['hf_share_pct']:4.2f}%  button {info['button']}@{info['button_at_s']}s  tail {row['rms_db_6s_3.5s_1.5s_before_end']}")
    manifest = {"version": 1, "note": "Warp Speed in-match playlist (Wave 7). Shuffled per match, no immediate repeats. "
                "Every track ends on a button (real downbeat + 1 s ring + choke), never a fade-out. "
                "0.2.0: rebalanced for more bass and drums, less guitar (tools/speed-audio/rebalance.py).",
                "tracks": rows}
    pj.write_text(json.dumps(manifest, indent=2) + "\n")
    write_meta(pj, "default")
    print(f"playlist: {len(rows)} tracks, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB, {sum(r['seconds'] for r in rows) / 60:.1f} min")
    if a.no_stings:
        return
    report = []
    for i, sid in enumerate(STING_TRACKS, 1):
        src = decoded[sid]
        x, info = build_sting(src, ref_mmax, sid)
        out = RES_DIR / f"R28MatchStart_{i}.wav"
        write_wav(out, x)
        write_meta(out, "audio")
        first = int(np.argmax(np.max(np.abs(x[44000:]), axis=1) > 0)) + 44000
        info.update({"file": out.name, "source": sid, "peak_dbfs": round(db(float(np.max(np.abs(x)))), 2),
                     "momentary_max": round(M.momentary_max(x.mean(1), SR), 2), "hf_share_pct": round(100 * hf_share(x), 2),
                     "first_sample_after_44000": first})
        report.append(info)
        print(f"  {out.name:22s} {info['seconds']:5.2f}s bpm {info['bpm']:6.1f} riff@{info['riff_from_s']:6.2f}s "
              f"button +{info['button_after_beats']} beats clicks {info['clicks_s']} peak {info['peak_dbfs']} Mmax {info['momentary_max']}")
    (HERE / "wave7_music_report.json").write_text(json.dumps({"target_lufs": round(target, 2), "tracks": rows, "stings": report}, indent=2) + "\n")


if __name__ == "__main__":
    main()
