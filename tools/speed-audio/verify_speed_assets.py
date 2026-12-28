#!/usr/bin/env python3
"""Independent verification of every SPEED audio/branding output (Workstream D).

WAVs are parsed chunk by chunk exactly like R24Pcm16Wave.Decode (RIFF/WAVE, PCM16 fmt, data chunk) and checked
against the expected format; Soundscape/audio.json is recomputed with the R24SourceSoundscape identity rules
(sha256 of the whole file, sha256 of the data-chunk bytes); PNGs are checked for size, mode and alpha.
Weapon files are compared frame-for-frame with the pre-SPEED originals in /home/you/ashfall/unity when present.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SA = ROOT / "Assets/StreamingAssets/PlayableR23"
ORIG = Path("/home/you/ashfall/unity")
FAIL = []


def parse(path: Path):
    b = path.read_bytes()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError("not RIFF/WAVE")
    end = 8 + int.from_bytes(b[4:8], "little")
    if end > len(b):
        raise ValueError("truncated")
    at, fmt, off, n = 12, None, -1, 0
    while at + 8 <= end:
        name, size = b[at:at + 4], int.from_bytes(b[at + 4:at + 8], "little")
        s = at + 8
        if name == b"fmt ":
            tag, ch, rate = (int.from_bytes(b[s:s + 2], "little"), int.from_bytes(b[s + 2:s + 4], "little"),
                             int.from_bytes(b[s + 4:s + 8], "little"))
            bps = int.from_bytes(b[s + 14:s + 16], "little")
            align = int.from_bytes(b[s + 12:s + 14], "little")
            brate = int.from_bytes(b[s + 8:s + 12], "little")
            if tag != 1 or bps != 16 or align != ch * 2 or brate != rate * ch * 2:
                raise ValueError("not PCM16")
            fmt = (ch, rate)
        elif name == b"data":
            off, n = s, size
        at = s + size + (size & 1)
    if fmt is None or off < 0 or n % (fmt[0] * 2):
        raise ValueError("missing fmt/data")
    pcm = np.frombuffer(b[off:off + n], "<i2").astype(np.float64) / 32768.0
    return b, fmt[0], fmt[1], n // (fmt[0] * 2), pcm.reshape(-1, fmt[0]), b[off:off + n]


def check_wav(path: Path, ch: int, rate: int, frames: int | None = None, frames_range=None) -> dict:
    rel = path.relative_to(ROOT)
    try:
        b, c, r, f, x, data = parse(path)
    except Exception as e:  # noqa: BLE001
        FAIL.append(f"{rel}: {e}")
        print(f"FAIL {rel}: {e}")
        return {}
    ok = c == ch and r == rate and np.all(np.isfinite(x))
    if frames is not None:
        ok &= f == frames
    if frames_range is not None:
        ok &= frames_range[0] <= f <= frames_range[1]
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x * x)))
    clipped = int(np.sum(np.abs(x) >= 32767 / 32768))
    ok &= clipped == 0 and peak > 1e-3
    line = (f"{'ok  ' if ok else 'FAIL'} {str(rel):78s} {c}ch {r:5d} Hz {f:8d} fr {f / r:7.3f} s  "
            f"peak {20 * math.log10(max(peak, 1e-9)):6.2f} dBFS  rms {20 * math.log10(max(rms, 1e-9)):6.2f} dBFS")
    print(line)
    if not ok:
        FAIL.append(line)
    return {"sha": hashlib.sha256(b).hexdigest(), "pcm": hashlib.sha256(data).hexdigest(), "bytes": len(b),
            "ch": c, "rate": r, "frames": f}


def orig_frames(rel: str) -> int | None:
    p = ORIG / rel
    if not p.exists():
        return None
    return parse(p)[3]


def wave7() -> None:
    """Wave 7 (stream A, playtest-1 items 2-6): new SFX banks, playlist and match-start sting variants."""
    import shutil
    import subprocess
    ui = ROOT / "Assets/Ashfall/Integration/Playable/UI/Resources"
    HF_LIMIT = 0.03

    def need(ok: bool, line: str) -> None:
        print(f"{'ok  ' if ok else 'FAIL'} {line}")
        if not ok:
            FAIL.append(line)

    def sfx(path: Path, ch: int = 1) -> None:
        info = check_wav(path, ch, 48000)
        need(Path(str(path) + ".meta").exists(), f"meta {path.relative_to(ROOT)}.meta")
        if info:
            x = parse(path)[4].mean(1)
            pk = 20 * math.log10(max(float(np.max(np.abs(x))), 1e-9))
            sp = np.abs(np.fft.rfft(x)) ** 2
            f = np.fft.rfftfreq(len(x), 1 / 48000)
            hf = float(sp[f > 4000].sum() / max(sp.sum(), 1e-30))
            need(pk <= -1.5 and hf <= HF_LIMIT, f"{path.name}: peak {pk:.2f} dBFS (<= -1.5), >4 kHz share {100 * hf:.2f}% (<= {100 * HF_LIMIT:.0f}%)")

    print("== Wave 7 SFX (kill confirm, remote boost)")
    names = [f"kill_confirm_{i}" for i in range(4)] + [f"boost_remote_{i}" for i in range(3)]
    names += [f"kill_confirm_{k}_{i}" for k in ("head", "close", "streak", "rampage") for i in range(2)]
    for n in names:
        sfx(SA / "SpeedAudio" / f"{n}.wav")

    print("== Wave 7 traversal banks (TraversalAudio/Wave7)")
    w7 = SA / "TraversalAudio/Wave7"
    need(Path(str(w7) + ".meta").exists() and (w7 / "audio.json.meta").exists(), "Wave7 folder + manifest metas")
    man = json.loads((w7 / "audio.json").read_text())
    kinds = {c["kind"]: c["files"] for c in man["cues"]}
    need(set(kinds) == {"remote_wind", "ricochet"} and len(kinds["ricochet"]) == 4, f"Wave7 cues {sorted(kinds)}")
    for files in kinds.values():
        for fn in files:
            sfx(w7 / fn)

    print("== Wave 7 build placement variants (Construction/Audio)")
    cm = json.loads((SA / "Construction/Audio/audio.json").read_text())
    rows = [c for c in cm["cues"] if c["kind"].startswith("build_place_t")]
    need(len(rows) == 27 and len({r["kind"] for r in rows}) == 9, f"{len(rows)} build_place_t rows over {len({r['kind'] for r in rows})} kinds (27 / 9)")
    for r in rows:
        fp = SA / "Construction/Audio" / r["file"]
        need(fp.exists() and hashlib.sha256(fp.read_bytes()).hexdigest() == r.get("sha256"), f"{r['file']} sha256 matches audio.json")
        sfx(fp)

    print("== Wave 7 playlist (Soundscape/Playlist)")
    pl = SA / "Soundscape/Playlist"
    pj = json.loads((pl / "playlist.json").read_text())
    need(pj.get("version") == 1 and len(pj["tracks"]) >= 6, f"playlist.json version {pj.get('version')}, {len(pj['tracks'])} tracks")
    need(Path(str(pl) + ".meta").exists() and (pl / "playlist.json.meta").exists(), "Playlist folder + manifest metas")
    ids = [t["id"] for t in pj["tracks"]]
    need(len(set(ids)) == len(ids), "unique track ids")
    ff = shutil.which("ffmpeg")
    for t in pj["tracks"]:
        fp = pl / t["file"]
        b = fp.read_bytes() if fp.exists() else b""
        need(b[:4] == b"OggS" and b"vorbis" in b[:200] and len(b) == t["bytes"] and hashlib.sha256(b).hexdigest() == t["sha256"]
             and Path(str(fp) + ".meta").exists() and t.get("licence") == "Original" and t.get("source", "").startswith("tools/speed-audio/v041/"),
             f"{t['file']:28s} Ogg Vorbis, bytes/sha256 match, meta, our own (0.4.1)")
        if not ff or not b:
            continue
        raw = subprocess.check_output([ff, "-v", "error", "-i", str(fp), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"])
        x = np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)
        secs = len(x) / 48000
        pk = 20 * math.log10(max(float(np.max(np.abs(x))), 1e-9))
        h = int(t["button_at_s"] * 48000)
        rms = lambda a: 20 * math.log10(max(math.sqrt(float(np.mean(a * a))), 1e-9))  # noqa: E731
        body, before = rms(x), rms(x[h - 72000:h])
        tail = float(np.max(np.abs(x[-2400:])))
        need(abs(secs - t["seconds"]) < 0.05 and pk <= -1.0 and before > body - 6 and tail < 0.002,
             f"{t['file']:28s} {secs:6.1f} s peak {pk:5.2f} dBFS; 1.5 s before button {before:5.1f} dB vs track {body:5.1f} dB (no fade); last 50 ms max {tail:.4f}")
    if not ff:
        print("note ffmpeg not found: playlist decode checks skipped")

    print("== Wave 7 match-start sting variants (UI/Resources/R28MatchStart_N)")
    for i in range(1, 9):
        fp = ui / f"R28MatchStart_{i}.wav"
        info = check_wav(fp, 2, 48000, frames_range=(140000, 240000))
        meta = Path(str(fp) + ".meta")
        need(meta.exists() and "AudioImporter" in meta.read_text(), f"{fp.name}.meta AudioImporter")
        if not info:
            continue
        x = parse(fp)[4]
        a = np.max(np.abs(x), axis=1)
        loud = int(np.argmax(a[45000:] > 0.02)) + 45000
        pre = float(np.max(a[int(0.85 * 48000):45900]))
        need(abs(loud - 46080) <= 240 and pre < 1e-4 and float(np.max(a[-2400:])) == 0.0,
             f"{fp.name}: riff attack at sample {loud} ({loud / 48000:.4f} s, target 46080), silent gap before it, digital silence at the end")


def main() -> None:
    print("== Soundscape music + ambience")
    sc = SA / "Soundscape"
    info = {}
    for n in ("exploration", "combat", "extraction"):
        info[n + ".wav"] = check_wav(sc / f"{n}.wav", 2, 48000, 1_920_000)
    for n, fr in (("wind_00", 256000), ("turbine_00", 192000), ("creak_00", 54400), ("creak_01", 54400), ("creak_02", 54400)):
        info[n + ".wav"] = check_wav(sc / f"{n}.wav", 1, 32000, fr)
    man = json.loads((sc / "audio.json").read_text())
    for row in man["clips"]:
        i = info.get(row["file"], {})
        ok = (i and row["sha256"] == i["sha"] and row["pcmSha256"] == i["pcm"] and row["bytes"] == i["bytes"]
              and row["channels"] == i["ch"] and row["rate"] == i["rate"] and row["frames"] == i["frames"])
        msg = f"{'ok  ' if ok else 'FAIL'} audio.json row {row['file']:16s} sha256 {row['sha256'][:16]}..  pcmSha256 {row['pcmSha256'][:16]}..  bytes {row['bytes']}"
        print(msg)
        if not ok:
            FAIL.append(msg)
    if len(man["clips"]) != 8:
        FAIL.append("audio.json clip count != 8")

    print("== Stings")
    check_wav(SA / "Branding/startup-sting.wav", 2, 48000, frames_range=(240000, 336000))  # 0.4.1: v041/title.py
    ms = ROOT / "Assets/Ashfall/Integration/Playable/UI/Resources/R26MatchStart.wav"
    check_wav(ms, 2, 48000, 153600)
    x = parse(ms)[4]
    first = int(np.argmax(np.max(np.abs(x[44000:]), axis=1) > 0)) + 44000
    clicks = [int(np.argmax(np.max(np.abs(x[int(t * 48000):]), axis=1) > 0)) + int(t * 48000) for t in (0.0, 0.24, 0.48, 0.72)]
    msg = f"{'ok  ' if first == 46080 else 'FAIL'} R26MatchStart first downbeat sample {first} ({first / 48000:.5f} s), clicks at {[round(c / 48000, 4) for c in clicks]}"
    print(msg)
    if first != 46080:
        FAIL.append(msg)

    print("== Weapon shots (frames must equal the pre-SPEED originals)")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_speed_audio as B  # noqa: E402
    for rel, _ in B.GUN_FILES:
        p = SA / "HandsWeapons" / rel
        relroot = str(p.relative_to(ROOT))
        check_wav(p, 1, 48000, orig_frames(relroot))
    p = SA / "HandsWeapons/smaw-launch.wav"
    check_wav(p, 1, 32000, orig_frames(str(p.relative_to(ROOT))))
    pinned = "0186e8ed9a589d4b7724f5fe9421598613984007675dda3639835e6fa5400214"
    dt = parse(SA / "HandsWeapons/dt11-recoil-0631-shot.wav")[5]
    print(f"note dt11-recoil-0631-shot.wav PCM sha256 now {hashlib.sha256(dt).hexdigest()} "
          f"(R24Dt11AudioAndStacksSmoke.cs still pins {pinned[:16]}..)")

    print("== SPEED gameplay SFX")
    for n, _ in B.SFX:
        p = SA / "SpeedAudio" / f"{n}.wav"
        check_wav(p, 1, 48000, 96000 if n == "fpv_buzz" else None)
        if not Path(str(p) + ".meta").exists():
            FAIL.append(f"missing meta {p}")
    if not Path(str(SA / "SpeedAudio") + ".meta").exists():
        FAIL.append("missing SpeedAudio folder meta")

    wave7()

    print("== PNGs")
    pngs = [("Assets/Ashfall/Branding/logo-symbol.png", (512, 512), "RGBA"),
            ("Assets/Ashfall/Branding/logo-wordmark.png", (2048, 512), "RGBA"),
            ("Assets/Ashfall/Branding/app-icon-1024.png", (1024, 1024), "RGB"),
            ("Assets/Ashfall/Branding/android-adaptive-foreground-432.png", (432, 432), "RGBA"),
            ("Assets/Ashfall/Branding/android-adaptive-background-432.png", (432, 432), "RGB"),
            ("Assets/Ashfall/Branding/splash-logo.png", (1024, 512), "RGBA"),
            ("Assets/StreamingAssets/PlayableR23/Branding/logo-symbol.png", (512, 512), "RGBA"),
            ("Assets/StreamingAssets/PlayableR23/Branding/logo-wordmark.png", (2048, 512), "RGBA"),
            ("Assets/StreamingAssets/PlayableR23/Construction/build_panel_user.png", (768, 768), "RGB")]
    for rel, size, mode in pngs:
        im = Image.open(ROOT / rel)
        im.load()
        a = np.asarray(im)
        extra = ""
        ok = im.size == size and im.mode == mode
        if mode == "RGBA":
            al = a[..., 3]
            transparent = float(np.mean(al == 0))
            corners = [int(al[0, 0]), int(al[0, -1]), int(al[-1, 0]), int(al[-1, -1])]
            ok &= transparent > 0.2 and max(corners) == 0 and al.max() == 255
            extra = f"alpha: {transparent * 100:4.1f}% fully transparent, corners {corners}, max {al.max()}"
            if "foreground" in rel:
                ys, xs = np.nonzero(al > 128)
                r = float(np.max(np.hypot(xs - 215.5, ys - 215.5)))
                ok &= r <= 432 * 66 / 108 / 2
                extra += f", solid content radius {r:.0f} px (Android safe zone: 66/108 circle = 132 px)"
        else:
            lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255
            extra = f"opaque, mean luminance {lum.mean():.3f}"
        line = f"{'ok  ' if ok else 'FAIL'} {rel:72s} {im.size[0]}x{im.size[1]} {im.mode}  {extra}"
        print(line)
        if not ok:
            FAIL.append(line)
    for n in ("logo-symbol.png", "logo-wordmark.png"):
        same = (ROOT / "Assets/Ashfall/Branding" / n).read_bytes() == (SA / "Branding" / n).read_bytes()
        print(f"{'ok  ' if same else 'FAIL'} StreamingAssets copy of {n} identical to Assets/Ashfall/Branding")
        if not same:
            FAIL.append("copy mismatch " + n)

    print()
    print("RESULT:", "ALL CHECKS PASSED" if not FAIL else f"{len(FAIL)} FAILURE(S)")
    for f in FAIL:
        print("  ", f)
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
