#!/usr/bin/env python3
"""Cuts the film about THE PIT: clips + lettering + sound -> deliverables/trailer-040/warp-speed-0.4.0-the-pit.mp4 (1920x1080, 60 fps).

The edit is edit.py. A beat is 22.5 frames: every cut is rounded from the start of the film, so nothing drifts. Pieces are cut in parallel, then joined and encoded once.
  cut.py              the film          cut.py --draft     fast and small, for looking      cut.py --only 12-19   some beats only
"""
import importlib, math, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(HERE + "/../../../deliverables/trailer-040")
W, H, FPS, BEAT = 1920, 1080, 60, 22.5


def frame(beat):
    return math.floor(beat * BEAT + .5)


import titles  # noqa: E402
import edit  # noqa: E402


def segments():
    """The edit with its frame numbers: start, count."""
    beat, out = 0, []
    for k, s in enumerate(edit.EDIT):
        d = dict(speed=1.0, punch=0.0, flash=0.0, tear=0, zoom=(1.0, 1.0), pan=(0.0, 0.0), dark=0.0, up=0.0, light=1.0, flip=False)
        d.update({a: b for a, b in s.items() if a != "fx"}, k=k)
        at = frame(beat)
        beat += d["beats"]
        d.update(at=at, n=frame(beat) - at)
        out.append(d)
    return out


class Reader:
    """Pictures of a clip from a moment on; faster than life averages the pictures it skips, like a longer exposure."""

    def __init__(self, clip, start, speed):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.5f}", "-i", f"{OUT}/clips/{clip}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
        self.speed, self.pos, self.read, self.last = speed, 0.0, 0, None

    def raw(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            return self.last
        self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        self.read += 1
        return self.last

    def next(self):
        self.pos += self.speed
        got = []
        while self.read < max(1, math.floor(self.pos + 1e-6)):
            before = self.read
            got.append(self.raw())
            if self.read == before:
                break
        if not got:
            got = [self.last]
        return got[0] if len(got) == 1 else np.mean(np.stack(got[-4:]).astype(np.float32), 0).astype(np.uint8)

    def close(self):
        self.p.kill()
        self.p.wait()


def scaled(im, z, px, py):
    """Zoom around the middle (z >= 1), shifted by a part of the spare room."""
    if z <= 1.0005:
        return im
    from PIL import Image
    w, h = W / z, H / z
    x0, y0 = (W - w) / 2 * (1 + px), (H - h) / 2 * (1 + py)
    return np.asarray(Image.fromarray(im).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)))


_noise = {}


def tear(a, b, t, seed):
    """b over a, along a torn paper edge that crosses the picture while t goes 0..1."""
    if seed not in _noise:
        rng = np.random.default_rng(seed)
        y = np.arange(H)
        n = sum(np.interp(y, np.linspace(0, H, c), rng.uniform(-1, 1, c)) * g for c, g in ((7, 60), (28, 22), (130, 7), (480, 3)))
        m = sum(np.interp(y, np.linspace(0, H, c), rng.uniform(0, 1, c)) * g for c, g in ((9, 30), (60, 16), (400, 8)))
        _noise[seed] = (n, m, rng.choice([-1, 1]))
    n, m, side = _noise[seed]
    x = np.arange(W)[None, :]
    lean = (np.arange(H) - H / 2) * .28
    pos = (-260 + (W + 520) * (t * t * (3 - 2 * t))) + (n + lean)
    if side < 0:
        x = W - 1 - x
    d = pos[:, None] - x  # > 0: the new picture
    core = np.clip(d + m[:, None] + 26, 0, 1) * (1 - np.clip(d, 0, 1))
    new = np.clip(d, 0, 1)[..., None]
    shade = np.clip(1 + (d + m[:, None] + 26) / 46, 0, 1) * (1 - np.clip(d + m[:, None] + 26, 0, 1))
    out = a.astype(np.float32) * (1 - .55 * shade[..., None])
    paper = np.array((244, 238, 222), np.float32)
    out = out * (1 - core[..., None]) + paper * core[..., None]
    return (out * (1 - new) + b * new).clip(0, 255).astype(np.uint8)


def backdrop(n, start):
    """The print behind the logo: a sunburst in two inks that turns in little jumps."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = 960, 470
    ang, r = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
    ink, pink, deep = [np.array(c, np.float32) for c in ((16, 13, 20), (255, 46, 147), (74, 20, 92))]
    grain = np.random.default_rng(5).normal(0, 3.0, (3, H, W, 1)).astype(np.float32)
    cache = {}
    for f in range(n):
        k = (f + start) // 6
        if k not in cache:
            cache.clear()
            rays = np.clip(np.sin((ang + k * .021) * 14) * 40 + .5, 0, 1)
            level = np.clip(1.05 - r / 1050, 0, 1) * rays
            d = titles.dots(W, H, 15, 45, level * .8)[..., None]
            base = ink * (1 - rays[..., None] * .55) + deep * rays[..., None] * .55 * np.clip(1.2 - r / 1300, 0, 1)[..., None]
            im = base * (1 - d) + pink * d
            cache[k] = (im + grain[k % 3]).clip(0, 255).astype(np.uint8)
        yield cache[k]


def source(s, extra=0):
    if s["clip"] == "LOGO":
        yield from backdrop(s["n"] + extra, 0)
        return
    r = Reader(s["clip"], s["at_s"], s["speed"])
    n = s["n"]
    u = np.arange(256) / 255  # light: how much brighter the dark half gets (1.4 = like opening the lens), the top stays
    lift = ((1 - (1 - u) ** s["light"]) * 255 + .5).clip(0, 255).astype(np.uint8)
    try:
        for f in range(n + extra):
            im = r.next()
            if im is None:
                raise SystemExit(f"{s['clip']}: no picture at {s['at_s']} s")
            if s["flip"]:
                im = im[:, ::-1]
            if s["light"] != 1:
                im = lift[im]
            u = f / max(1, n - 1)
            z = s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * u + s["punch"] * math.exp(-f / 4.5)
            im = scaled(im, z, *s["pan"])
            yield im
    finally:
        r.close()


def piece(job):
    k, path, draft, lo, hi = job
    segs = segments()
    s = segs[k]
    frames = s["n"]
    size = "960x540" if draft else f"{W}x{H}"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", f"scale={size.replace('x', ':')}:flags=area:out_color_matrix=bt709:out_range=tv,format=yuv444p",
                            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20" if draft else "5", "-threads", "2", path], stdin=subprocess.PIPE)
    mine = source(s)
    before = None
    if s["tear"] and k:
        p = segs[k - 1]
        before = source(p, s["tear"])
        for _ in range(p["n"]):
            next(before)
    words = []
    for name, at, beats, *more in edit.TITLES:
        a = frame(at)
        n = frame(at + beats) - a
        if a < s["at"] + frames and a + n > s["at"]:
            gen = titles.endcard(n) if name == "endcard" else titles.frames(name, n, **(more[0] if more else {}))
            for _ in range(max(0, s["at"] - a)):
                next(gen)
            words.append((a, n, gen))
    for f in range(frames):
        im = next(mine)
        if before is not None and f < s["tear"]:
            im = tear(next(before), im, (f + 1) / (s["tear"] + 1), k)
        g = s["at"] + f
        if s["dark"] or s["up"]:  # up: comes out of the dark within that many beats
            v = (1 - s["dark"]) * (min(1.0, f / (s["up"] * BEAT)) if s["up"] else 1.0)
            im = (im.astype(np.float32) * v).astype(np.uint8)
        if s["flash"] and f < 7:
            im = (im.astype(np.float32) + (255 - im.astype(np.float32)) * s["flash"] * (1 - f / 7) ** 2).astype(np.uint8)
        for a, n, gen in words:
            if a <= g < a + n:
                t = next(gen)
                box = np.nonzero(t[..., 3].max(1))[0]
                if len(box):
                    y0, y1 = box[0], box[-1] + 1
                    im = im.copy()
                    im[y0:y1] = (im[y0:y1] * (1 - t[y0:y1, :, 3:]) + t[y0:y1, :, :3] * 255).clip(0, 255)
        total = segs[-1]["at"] + segs[-1]["n"]
        if total - g <= 30:  # the very end goes to black
            im = (im * ((total - g - 1) / 30)).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(im).tobytes())
    enc.stdin.close()
    enc.wait()
    if before is not None:
        before.close()
    mine.close()
    return k


def main():
    draft = "--draft" in sys.argv
    segs = segments()
    lo, hi = 0, len(segs)
    if "--only" in sys.argv:
        a, b = (float(v) * BEAT for v in sys.argv[sys.argv.index("--only") + 1].split("-"))
        ks = [s["k"] for s in segs if s["at"] < b and s["at"] + s["n"] > a]
        lo, hi = ks[0], ks[-1] + 1
    total = segs[-1]["at"] + segs[-1]["n"]
    print(len(segs), "cuts", total, "frames", f"{total / FPS:.2f} s")
    name = "draft" if draft or hi - lo < len(segs) else "warp-speed-0.4.0-the-pit"
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        jobs = [(k, f"{tmp}/{k:03d}.mp4", draft, 0, 0) for k in range(lo, hi)]
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(piece, sorted(jobs, key=lambda j: -segs[j[0]]["n"])))
        with open(tmp + "/list.txt", "w") as f:
            f.writelines(f"file '{k:03d}.mp4'\n" for k in range(lo, hi))
        sound = ["-ss", f"{segs[lo]['at'] / FPS:.5f}", "-i", OUT + "/mix.wav"] if os.path.exists(OUT + "/mix.wav") else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        frames = sum(s["n"] for s in segs[lo:hi])
        quality = ["-preset", "veryfast", "-crf", "24"] if draft else ["-preset", "slow", "-crf", "17", "-maxrate", "40M", "-bufsize", "50M", "-profile:v", "high", "-level", "4.2", "-bf", "3", "-g", "120"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-r", str(FPS), "-f", "concat", "-safe", "0", "-i", tmp + "/list.txt", *sound, "-map", "0:v", "-map", "1:a", "-frames:v", str(frames), "-t", f"{frames / FPS:.5f}",
                        "-vf", "format=yuv420p", "-c:v", "libx264", *quality, "-r", str(FPS), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
                        "-movflags", "+faststart", f"{OUT}/{name}.mp4"], check=True)
    print(f"{OUT}/{name}.mp4", os.path.getsize(f"{OUT}/{name}.mp4") >> 20, "MB")


if __name__ == "__main__":
    main()
