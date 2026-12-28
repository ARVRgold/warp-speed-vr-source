#!/usr/bin/env python3
"""
Install verified CC0 1.0 Public Domain real firearm recordings (The Free Firearm Sound Library)
and real CC0 1.0 Public Domain punk rock tracks into SPEED, updating Soundscape/audio.json
and replacing the annoying flying arpeggio in skyroad_harden.wav.
"""
import hashlib
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

ROOT = Path("/home/you/ashfall/speed")
WORK = ROOT / ".cc0-work"
GUN_SRC = WORK / "firearms/extracted/Prepared SFX Library"
PUNK_SRC = WORK / "punk"
HANDS = ROOT / "Assets/StreamingAssets/PlayableR23/HandsWeapons"
SOUNDSCAPE = ROOT / "Assets/StreamingAssets/PlayableR23/Soundscape"
BRANDING = ROOT / "Assets/StreamingAssets/PlayableR23/Branding"
UI_RES = ROOT / "Assets/Ashfall/Integration/Playable/UI/Resources"
SPEED_SFX = ROOT / "Assets/StreamingAssets/PlayableR23/SpeedAudio"

TARGET_SR = 48000
LOOP_FRAMES = 1_920_000  # 40.000 s @ 48 kHz


def decode_ffmpeg(path: Path, sr: int, channels: int) -> np.ndarray:
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path),
        "-ac", str(channels), "-ar", str(sr),
        "-f", "f32le", "-",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).copy()
    if channels > 1:
        arr = arr.reshape(-1, channels)
    return arr


def write_pcm16_wav(path: Path, samples: np.ndarray, sr: int) -> tuple[str, str, int]:
    """Write 16-bit PCM WAV and return (file_sha256, pcm_sha256, file_bytes)."""
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = np.round(clipped * 32767.0).astype("<i2")
    channels = 1 if pcm.ndim == 1 else pcm.shape[1]
    pcm_bytes = pcm.tobytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm_bytes)
    raw = path.read_bytes()
    file_sha = hashlib.sha256(raw).hexdigest()
    pcm_sha = hashlib.sha256(pcm_bytes).hexdigest()
    return file_sha, pcm_sha, len(raw)


def extract_clean_single_shot(src_wav: Path, target_frames: int, target_peak_db: float = -1.5) -> np.ndarray:
    """Find the last full-amplitude isolated shot in a live firearm recording and slice cleanly."""
    x = decode_ffmpeg(src_wav, TARGET_SR, 1)
    # High-pass gently at 28 Hz to strip DC/mic wind rumble without hurting sub-bass chest thump
    n_fft = 1 << int(math.ceil(math.log2(len(x))))
    spec = np.fft.rfft(x, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / TARGET_SR)
    hp = np.clip((freqs - 20.0) / 16.0, 0.0, 1.0)
    x = np.fft.irfft(spec * hp, n=n_fft)[:len(x)].astype(np.float32)

    abs_x = np.abs(x)
    global_peak = float(np.max(abs_x))
    if global_peak < 1e-5:
        raise RuntimeError(f"Silent firearm source: {src_wav}")

    # Detect distinct shots separated by >= 0.40 s
    min_sep = int(0.40 * TARGET_SR)
    thresh = 0.30 * global_peak
    shots = []
    i = 0
    N = len(x)
    while i < N:
        if abs_x[i] >= thresh:
            win_end = min(N, i + int(0.15 * TARGET_SR))
            pk_idx = i + int(np.argmax(abs_x[i:win_end]))
            shots.append((pk_idx, float(abs_x[pk_idx])))
            i = pk_idx + min_sep
        else:
            i += 1

    if not shots:
        pk_idx = int(np.argmax(abs_x))
        shots = [(pk_idx, global_peak)]

    # Prefer the LAST strong shot (>= 60% of max peak) that has at least 1.2s of clean tail
    chosen = shots[-1][0]
    for pk_idx, pk_val in reversed(shots):
        if pk_val >= 0.60 * global_peak and (N - pk_idx) >= int(1.2 * TARGET_SR):
            chosen = pk_idx
            break

    # Walk backwards from peak to find sharp onset (first crossing of 4% peak within 15ms before peak)
    search_start = max(0, chosen - int(0.015 * TARGET_SR))
    onset = search_start
    shot_pk = float(abs_x[chosen])
    for k in range(search_start, chosen + 1):
        if abs_x[k] >= 0.04 * shot_pk:
            onset = max(0, k - int(0.0012 * TARGET_SR))  # 1.2 ms pre-roll
            break

    # Stop before any subsequent shot if one exists
    next_shot = N
    for pk_idx, _ in shots:
        if pk_idx > chosen + min_sep // 2:
            next_shot = max(onset + int(0.5 * TARGET_SR), pk_idx - int(0.03 * TARGET_SR))
            break

    avail = min(target_frames, next_shot - onset)
    seg = x[onset:onset + avail].copy()

    # Smooth 0.4ms lead-in (zero click, instant attack) and smooth tail fade
    lead = min(int(0.0004 * TARGET_SR), len(seg))
    if lead > 1:
        seg[:lead] *= 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, lead)))
    fade_out = min(int(0.12 * TARGET_SR), len(seg) // 4)
    if fade_out > 1:
        seg[-fade_out:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_out)))

    # Pad to exact target frame count
    out = np.zeros(target_frames, dtype=np.float32)
    out[:len(seg)] = seg

    # Gentle broadcast-style punch limiter: brings real recorded gunshot body & tail up
    # so it hits hard on Quest 3 speakers while preserving authentic transient crack & reverb.
    pk = float(np.max(np.abs(out)))
    if pk > 1e-6:
        out = out / pk
        # Drive +9 dB into smooth soft-clipper (only rounds the extreme microsecond spike)
        drive = 2.8
        out = np.tanh(out * drive) / math.tanh(drive)
        target_lin = 10.0 ** (target_peak_db / 20.0)
        out *= target_lin / max(1e-6, float(np.max(np.abs(out))))
    return out


def install_cc0_gunshots() -> str:
    # Authentic real CC0 firearm mapping (The Free Firearm Sound Library, CC0 1.0)
    mapping = [
        ("audio/mk18-shot-0.wav",      "AR-15/D_24P.wav",                    161519),
        ("audio/akm-shot-0.wav",       "AK-47/C_27P.wav",                    161519),
        ("audio/cx4-shot-0.wav",       "Carl Gustav M45/G_20P.wav",          161519),
        ("audio/mp5-shot-0.wav",       "Carl Gustav M45/G_22P.wav",          161519),
        ("audio/mp9-shot-0.wav",       "PPSh/P_16P.wav",                     161519),
        ("audio/p90-shot-0.wav",       "PPSh/P_22P.wav",                     161519),
        ("audio/px4-shot-0.wav",       "Walther PPQ/X_31P.wav",              161519),
        ("audio/ump-shot-0.wav",       "1911/A_34P.wav",                     161519),
        ("audio/spr-shot-0.wav",       "Savage 10 .300 Blackout/T_17P.wav",  161519),
        ("audio/magnum-shot-0.wav",    "Smith & Wesson 642/V_22P.wav",       161519),
        ("1911-audio-shot-0.wav",      "1911/A_42P.wav",                     161519),
        ("fal-audio-shot-0.wav",       "1917/B_16P.wav",                     161519),
        ("rfb-audio-shot-0.wav",       "SKS/U_14P.wav",                      161519),
        ("s85-audio-shot-0.wav",       "Arisaka/E_18P.wav",                  161519),
        ("tec9-audio-shot-0.wav",      "Bersa/F_41P.wav",                    161519),
        ("m1014-audio-shot-0.wav",     "Nova/O_17P.wav",                     161519),
        ("m60-source-shot-0.wav",      "Marlin 336/I_17P.wav",               161519),
        ("dual-uzis-shot-0.wav",       "PPSh/P_30P.wav",                     161519),
        ("dual-matadors-shot-0.wav",   "Mossberg/N_26P.wav",                 161519),
        ("awp-source-shot-0.wav",      "Mosin Nagant/M_21P.wav",             197040),
        ("dt11-recoil-0631-shot.wav",  "Model 12/K_17P.wav",                 161519),
    ]
    dt11_pcm_sha = ""
    print("=== Installing CC0 Free Firearm Sound Library gunshots ===")
    for dst_rel, src_rel, frames in mapping:
        src = GUN_SRC / src_rel
        dst = HANDS / dst_rel
        if not src.exists():
            raise FileNotFoundError(f"Missing CC0 firearm take: {src}")
        wav = extract_clean_single_shot(src, frames, target_peak_db=-1.5)
        fsha, psha, nbytes = write_pcm16_wav(dst, wav, TARGET_SR)
        rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(wav ** 2))) + 1e-12)
        pk_db = 20.0 * math.log10(float(np.max(np.abs(wav))) + 1e-12)
        print(f"  {dst_rel:30s} <- {src_rel:34s} | {frames} fr | peak {pk_db:5.1f} dB | rms {rms_db:5.1f} dB")
        if dst_rel == "dt11-recoil-0631-shot.wav":
            dt11_pcm_sha = psha
    return dt11_pcm_sha


def make_seamless_punk_loop(src_path: Path, target_rms_db: float = -16.5, max_peak_db: float = -3.0,
                            prefer_start_s: float = -1.0) -> np.ndarray:
    """Slice a continuous high-energy 40.000s punk rock segment and crossfade into a seamless stereo loop."""
    x = decode_ffmpeg(src_path, TARGET_SR, 2)
    xfade = int(1.6 * TARGET_SR)
    need = LOOP_FRAMES + xfade
    if len(x) < need:
        # Tile cleanly if slightly shorter than 41.6s
        reps = int(math.ceil(need / len(x))) + 1
        x = np.tile(x, (reps, 1))

    if prefer_start_s >= 0.0:
        start = min(int(prefer_start_s * TARGET_SR), len(x) - need)
    else:
        # Scan in 2-second steps for the most consistently energetic 41.6s window (no quiet gaps!)
        step = 2 * TARGET_SR
        best_score = -1e9
        start = 0
        for s in range(0, max(1, len(x) - need), step):
            win = x[s:s + need]
            # Check minimum 1s RMS across the window so there are no track breaks/silences
            chunks = win[:LOOP_FRAMES].reshape(40, TARGET_SR, 2)
            chunk_rms = np.sqrt(np.mean(chunks ** 2, axis=(1, 2)))
            min_rms = float(np.min(chunk_rms))
            mean_rms = float(np.mean(chunk_rms))
            score = min_rms * 2.0 + mean_rms
            if score > best_score:
                best_score = score
                start = s

    body = x[start:start + LOOP_FRAMES].copy()
    tail = x[start + LOOP_FRAMES:start + LOOP_FRAMES + xfade].copy()
    # Equal-power crossfade tail into beginning of body for seamless loop wrap
    t = np.linspace(0.0, math.pi * 0.5, xfade, dtype=np.float32)[:, None]
    body[:xfade] = body[:xfade] * np.sin(t) + tail * np.cos(t)

    # Normalize RMS cleanly with soft safety ceiling
    rms = float(np.sqrt(np.mean(body ** 2)))
    if rms > 1e-6:
        gain = (10.0 ** (target_rms_db / 20.0)) / rms
        body *= gain
    pk = float(np.max(np.abs(body)))
    ceil_lin = 10.0 ** (max_peak_db / 20.0)
    if pk > ceil_lin:
        body *= ceil_lin / pk
    return body


def install_cc0_punk_soundtrack():
    print("=== Installing CC0 1.0 Real Punk Rock Soundtrack ===")
    stems = {
        # Exploration (lobby / cruising): driving crunchy punk rock from Crate Punks OST (CC0)
        "exploration.wav": (PUNK_SRC / "crate_punks.mp3",          -16.5, -3.5, -1.0),
        # Combat (gunfights / speed): raw hardcore punk rock "Flesh and Blood" (CC0)
        "combat.wav":      (PUNK_SRC / "flesh_and_blood.mp3",      -15.0, -2.5,  1.5),
        # Extraction (climax / overtime): fast punk/thrash "Downtown Destruction" (CC0)
        "extraction.wav":  (PUNK_SRC / "downtown_destruction.ogg", -14.8, -2.5,  2.0),
    }

    manifest_path = SOUNDSCAPE / "audio.json"
    manifest = json.loads(manifest_path.read_text())

    updated = {}
    for filename, (src, rms_db, pk_db, start_s) in stems.items():
        loop = make_seamless_punk_loop(src, rms_db, pk_db, start_s)
        dst = SOUNDSCAPE / filename
        fsha, psha, nbytes = write_pcm16_wav(dst, loop, TARGET_SR)
        rms = 20.0 * math.log10(float(np.sqrt(np.mean(loop ** 2))) + 1e-12)
        pk = 20.0 * math.log10(float(np.max(np.abs(loop))) + 1e-12)
        print(f"  {filename:18s} <- {src.name:28s} | {LOOP_FRAMES} fr | peak {pk:5.1f} dB | rms {rms:5.1f} dB")
        updated[filename] = (fsha, psha, nbytes)

    # Update manifest entries (preserve all 8 clip rows with exact hashes!)
    for clip in manifest.get("clips", []):
        fn = clip.get("file")
        if fn in updated:
            fsha, psha, nbytes = updated[fn]
            clip["sha256"] = fsha
            clip["pcmSha256"] = psha
            clip["bytes"] = nbytes
            clip["channels"] = 2
            clip["rate"] = TARGET_SR
            clip["frames"] = LOOP_FRAMES
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print("  Updated Soundscape/audio.json hashes.")

    # Startup sting (2.6s raw punk chord riff from flesh_and_blood.mp3)
    raw_punk = decode_ffmpeg(PUNK_SRC / "flesh_and_blood.mp3", TARGET_SR, 2)
    # Find punchy start
    abs_p = np.max(np.abs(raw_punk), axis=1)
    idx0 = int(np.argmax(abs_p[:TARGET_SR * 4] > 0.25 * np.max(abs_p)))
    n_start = int(2.6 * TARGET_SR)
    sting = raw_punk[idx0:idx0 + n_start].copy()
    fade_in = int(0.015 * TARGET_SR)
    fade_out = int(0.65 * TARGET_SR)
    sting[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    sting[-fade_out:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_out, dtype=np.float32))))[:, None]
    sting *= (10.0 ** (-2.5 / 20.0)) / max(1e-6, float(np.max(np.abs(sting))))
    write_pcm16_wav(BRANDING / "startup-sting.wav", sting, TARGET_SR)

    # Match start cue: 4 crisp drumstick clicks at 0.00, 0.24, 0.48, 0.72 s -> explosive punk blast at exact sample 46080 (0.96000 s)
    n_match = int(3.2 * TARGET_SR)
    match_cue = np.zeros((n_match, 2), dtype=np.float32)
    rng = np.random.default_rng(777)
    for click_s in (0.00, 0.24, 0.48, 0.72):
        c0 = int(round(click_s * TARGET_SR))
        clen = int(0.028 * TARGET_SR)
        t = np.arange(clen, dtype=np.float32) / TARGET_SR
        stick = (
            np.sin(2.0 * math.pi * 1650.0 * t) * 0.55
            + np.sin(2.0 * math.pi * 2940.0 * t) * 0.35
            + rng.normal(0.0, 0.25, clen).astype(np.float32)
        ) * np.exp(-t / 0.0045)
        match_cue[c0:c0 + clen, 0] += stick * 0.65
        match_cue[c0:c0 + clen, 1] += stick * 0.65
    downbeat = 46080  # exact 0.96000 s
    rem = n_match - downbeat
    riff = raw_punk[idx0:idx0 + rem].copy()
    riff_fade_out = int(0.45 * TARGET_SR)
    riff[-riff_fade_out:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, riff_fade_out, dtype=np.float32))))[:, None]
    riff *= 0.85 / max(1e-6, float(np.max(np.abs(riff))))
    match_cue[downbeat:] += riff
    match_cue *= (10.0 ** (-1.5 / 20.0)) / max(1e-6, float(np.max(np.abs(match_cue))))
    write_pcm16_wav(UI_RES / "R26MatchStart.wav", match_cue, TARGET_SR)
    print("  Updated startup-sting.wav and R26MatchStart.wav (real CC0 punk rock).")

    # Replace skyroad_harden.wav with a subtle dry non-musical air-lock puff (ZERO arpeggios/glissandos!)
    n_sr = int(0.22 * TARGET_SR)
    t = np.arange(n_sr, dtype=np.float32) / TARGET_SR
    puff = rng.normal(0.0, 1.0, n_sr).astype(np.float32)
    # Soft low-pass air whoosh
    k = 12
    puff = np.convolve(puff, np.ones(k, dtype=np.float32) / k, mode="same")
    puff *= np.sin(np.clip(t / 0.03, 0.0, 1.0) * math.pi * 0.5) * np.exp(-t / 0.055)
    puff *= (10.0 ** (-14.0 / 20.0)) / max(1e-6, float(np.max(np.abs(puff))))
    write_pcm16_wav(SPEED_SFX / "skyroad_harden.wav", puff, TARGET_SR)
    print("  Replaced skyroad_harden.wav with subtle non-musical air tick (zero arpeggios/glissandos).")


if __name__ == "__main__":
    dt11_sha = install_cc0_gunshots()
    install_cc0_punk_soundtrack()
    print(f"DT11_NEW_PCM_SHA256={dt11_sha}")
