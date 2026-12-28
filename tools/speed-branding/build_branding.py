#!/usr/bin/env python3
"""WARP SPEED VR branding (the name since 0.5.5; before that WARP SPEED, formerly SPEED): emblem, wordmark, icons, splash and the restyled build-panel texture.

Deterministic (every noise field is seeded). Gritty, spooky punk-rock identity:
  void ink #0C0A0F, bone #EFE9DC, punk crimson #FF1E56, toxic volt #C8FF00, haunted violet #7B2CBF.

The wordmark letters are hand-built polygons (no font), slanted, stencil-cut by one horizontal speed slash,
with a crimson/volt split glow and a void-ink keyline so it stays crisp over any VR backdrop.

Run:  python3 tools/speed-branding/build_branding.py
"""

from __future__ import annotations

import hashlib
import math
import shutil
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BRAND = ROOT / "Assets" / "Ashfall" / "Branding"
BRAND_SA = ROOT / "Assets" / "StreamingAssets" / "PlayableR23" / "Branding"
PANEL = ROOT / "Assets" / "StreamingAssets" / "PlayableR23" / "Construction" / "build_panel_user.png"
OUT = HERE / "out"

INK = np.array([0x0C, 0x0A, 0x0F]) / 255.0
BONE = np.array([0xEF, 0xE9, 0xDC]) / 255.0
CRIMSON = np.array([0xFF, 0x1E, 0x56]) / 255.0
VOLT = np.array([0xC8, 0xFF, 0x00]) / 255.0
VIOLET = np.array([0x7B, 0x2C, 0xBF]) / 255.0

FONT_SUB = "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf"

Pt = Tuple[float, float]


def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(("speed-brand:" + name).encode()).digest()[:8], "little"))


# ================================================================ raster helpers =============================
def new_mask(w: int, h: int) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    m = Image.new("L", (w, h), 0)
    return m, ImageDraw.Draw(m)


def arr(m: Image.Image) -> np.ndarray:
    return np.asarray(m, dtype=np.float64) / 255.0


def to_img(a: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(np.round(a * 255.0), 0, 255).astype(np.uint8), "L")


def blur(a: np.ndarray, r: float) -> np.ndarray:
    if r <= 0:
        return a
    return np.asarray(to_img(a).filter(ImageFilter.GaussianBlur(r)), dtype=np.float64) / 255.0


def dilate(a: np.ndarray, px: int) -> np.ndarray:
    return arr(to_img(a).filter(ImageFilter.MaxFilter(2 * px + 1)))


def erode(a: np.ndarray, px: int) -> np.ndarray:
    return arr(to_img(a).filter(ImageFilter.MinFilter(2 * px + 1)))


def periodic_noise(h: int, w: int, beta: float, r: np.random.Generator) -> np.ndarray:
    """Tileable 1/f^beta noise in [0,1] (FFT synthesis on the torus)."""
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    spec = (r.standard_normal(f.shape) + 1j * r.standard_normal(f.shape)) / f ** beta
    spec[0, 0] = 0
    n = np.fft.irfft2(spec, s=(h, w))
    n -= n.min()
    return n / max(1e-12, n.max())


def over(dst: np.ndarray, rgb, alpha: np.ndarray) -> None:
    """Straight-alpha 'over' composite into dst (H, W, 4) in place."""
    rgb = np.broadcast_to(np.asarray(rgb, dtype=np.float64), dst[..., :3].shape)
    a = np.clip(alpha, 0, 1)[..., None]
    da = dst[..., 3:4]
    out_a = a + da * (1 - a)
    safe = np.where(out_a > 1e-9, out_a, 1.0)
    dst[..., :3] = (rgb * a + dst[..., :3] * da * (1 - a)) / safe
    dst[..., 3:4] = out_a


def save_rgba(a: np.ndarray, path: Path, opaque: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    px = np.clip(np.round(a * 255.0), 0, 255).astype(np.uint8)
    if opaque:
        Image.fromarray(px[..., :3], "RGB").save(path, optimize=True)
    else:
        Image.fromarray(px, "RGBA").save(path, optimize=True)
    print(f"  wrote {path.relative_to(ROOT)}  {a.shape[1]}x{a.shape[0]} {'RGB' if opaque else 'RGBA'}")


def downsample(a: np.ndarray, w: int, h: int) -> np.ndarray:
    """Premultiplied LANCZOS downsample of a float RGBA canvas."""
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4]
    chans = []
    for c in range(4):
        im = Image.fromarray(pm[..., c].astype(np.float32), "F").resize((w, h), Image.LANCZOS)
        chans.append(np.asarray(im, dtype=np.float64))
    out = np.clip(np.stack(chans, axis=-1), 0, 1)
    al = out[..., 3:4]
    out[..., :3] = np.where(al > 1e-6, out[..., :3] / np.maximum(al, 1e-6), 0)
    return np.clip(out, 0, 1)


def halftone(h: int, w: int, shade: np.ndarray, pitch: float, angle_deg: float = 45.0) -> np.ndarray:
    """Halftone dot mask: dot radius grows with shade (0..1)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    a = math.radians(angle_deg)
    u = (xx * math.cos(a) + yy * math.sin(a)) / pitch
    v = (-xx * math.sin(a) + yy * math.cos(a)) / pitch
    du = u - np.round(u)
    dv = v - np.round(v)
    d = np.sqrt(du * du + dv * dv)
    rad = 0.62 * np.sqrt(np.clip(shade, 0, 1))
    return np.clip((rad - d) * pitch * 0.9 + 0.5, 0, 1)


# ================================================================ emblem =====================================
def mirror(pts: Sequence[Pt]) -> List[Pt]:
    return [(1000 - x, y) for x, y in pts]


L_WING = [(318, 352), (48, 168), (176, 318), (6, 300), (160, 418), (22, 470), (190, 512), (96, 600), (300, 556),
          (338, 520)]
L_EYE = [(342, 418), (476, 466), (470, 548), (398, 566), (338, 506)]
JAW = [(318, 470), (682, 470), (646, 690), (596, 748), (404, 748), (354, 690)]
NOSE = [(500, 560), (532, 630), (468, 630)]
BOLT = [(694, 96), (566, 404), (648, 398), (452, 900), (500, 552), (414, 560), (560, 96)]
CRACK = [(520, 172), (488, 236), (528, 286), (498, 344)]


def emblem_masks(S: int) -> dict:
    """Masks (float 0..1) of the emblem parts on an S x S canvas (emblem designed on a 1000 grid)."""
    k = S / 1000.0

    def P(pts):
        return [(x * k, y * k) for x, y in pts]
    out = {}
    m, d = new_mask(S, S)
    d.polygon(P(L_WING), fill=255)
    d.polygon(P(mirror(L_WING)), fill=255)
    out["wings"] = arr(m)
    m, d = new_mask(S, S)
    d.ellipse([270 * k, 168 * k, 730 * k, 640 * k], fill=255)
    d.polygon(P(JAW), fill=255)
    out["skull_solid"] = arr(m)
    # face cut-outs
    m, d = new_mask(S, S)
    d.polygon(P(L_EYE), fill=255)
    d.polygon(P(mirror(L_EYE)), fill=255)
    d.polygon(P(NOSE), fill=255)
    for cx in (436, 479, 522, 565):
        d.polygon(P([(cx - 9, 652), (cx + 9, 652), (cx + 7, 752), (cx - 7, 752)]), fill=255)
    d.line(P(CRACK), fill=255, width=max(1, int(13 * k)), joint="curve")
    out["cuts"] = arr(m)
    m, d = new_mask(S, S)
    d.polygon(P(BOLT), fill=255)
    out["bolt"] = arr(m)
    return out


def emblem(S: int, grit: bool = True, glow: bool = True, seed: str = "emblem") -> np.ndarray:
    """Transparent RGBA emblem on an S x S canvas (rendered at 2x and downsampled)."""
    SS = 2 * S
    m = emblem_masks(SS)
    r = rng(seed)
    can = np.zeros((SS, SS, 4))
    key = max(2, int(SS * 0.016))
    skull = np.clip(m["skull_solid"] - m["cuts"], 0, 1)
    body = np.clip(np.maximum(m["wings"], m["skull_solid"]), 0, 1)
    if glow:
        g = blur(dilate(body, key), SS * 0.03)
        over(can, VIOLET, 0.75 * g)
        over(can, CRIMSON, 0.35 * blur(body, SS * 0.012))
    # void-ink keyline around everything, then wings, then a keyline gap between skull and wings
    over(can, INK, dilate(np.maximum(body, m["bolt"]), key))
    over(can, BONE, m["wings"])
    # wing feathers: crimson tips (speed chevrons) via a diagonal ramp outward
    yy, xx = np.mgrid[0:SS, 0:SS] / SS
    tip = np.clip((np.abs(xx - 0.5) - 0.3) / 0.12, 0, 1)
    over(can, CRIMSON, m["wings"] * tip * 0.95)
    over(can, INK, dilate(m["skull_solid"], key) * (1 - m["skull_solid"]))
    over(can, BONE, skull)
    # shading: halftone in void ink, heavier at the jaw and the wing roots
    if grit:
        shade = np.clip(0.15 + 0.55 * (yy - 0.45) / 0.35, 0, 0.75) * skull + 0.35 * m["wings"] * np.clip(1 - np.abs(xx - 0.5) / 0.3, 0, 1)
        ht = halftone(SS, SS, shade, pitch=SS / 70.0)
        over(can, INK, ht * np.maximum(skull, m["wings"]) * 0.85)
    # eye sockets glow toxic volt deep inside
    eyes, d = new_mask(SS, SS)
    k = SS / 1000.0
    d.polygon([(x * k, y * k) for x, y in L_EYE], fill=255)
    d.polygon([(x * k, y * k) for x, y in mirror(L_EYE)], fill=255)
    eyes = arr(eyes)
    over(can, VOLT, erode(eyes, max(2, int(SS * 0.018))) * 0.9)
    # the lightning slash: volt edge offset, crimson body
    off = int(SS * 0.012)
    over(can, VOLT, np.roll(np.roll(m["bolt"], -off, 1), -off // 2, 0))
    over(can, CRIMSON, m["bolt"])
    if grit:
        chips = periodic_noise(SS, SS, 1.25, r)
        speck = r.random((SS, SS))
        edge = dilate(body, 3) - erode(body, int(SS * 0.01))
        wear = ((chips > 0.66) & (edge > 0)) | (speck > 0.9993)
        a = can[..., 3]
        a[blur(wear.astype(float), 1.0) > 0.5] *= 0.0
    return downsample(can, S, S)


# ================================================================ wordmark ===================================
def letter_polys(ch: str) -> Tuple[List[List[Pt]], List[List[Pt]], float]:
    """(fills, cuts, advance) in letter units: height 140, stroke 32."""
    T = 32
    if ch == "S":
        fills = [[(0, 0), (104, 0), (104, T), (0, T)], [(0, 0), (T, 0), (T, 86), (0, 86)],
                 [(0, 54), (104, 54), (104, 86), (0, 86)], [(104 - T, 54), (104, 54), (104, 140), (104 - T, 140)],
                 [(0, 108), (104, 108), (104, 140), (0, 140)]]
        cuts = [[(0, 0), (30, 0), (0, 30)], [(104, 140), (74, 140), (104, 110)], [(104, 0), (104, 18), (90, 0)],
                [(0, 140), (0, 122), (14, 140)]]
        return fills, cuts, 104
    if ch == "P":
        fills = [[(0, 0), (T, 0), (T, 140), (0, 140)], [(0, 0), (104, 0), (104, T), (0, T)],
                 [(104 - T, 0), (104, 0), (104, 86), (104 - T, 86)], [(0, 54), (104, 54), (104, 86), (0, 86)]]
        cuts = [[(104, 0), (74, 0), (104, 30)], [(0, 140), (0, 118), (22, 140)]]
        return fills, cuts, 104
    if ch == "E":
        fills = [[(0, 0), (T, 0), (T, 140), (0, 140)], [(0, 0), (100, 0), (100, T), (0, T)],
                 [(0, 54), (82, 54), (82, 86), (0, 86)], [(0, 108), (100, 108), (100, 140), (0, 140)]]
        cuts = [[(0, 0), (26, 0), (0, 26)], [(100, T), (84, T), (100, 12)], [(82, 86), (68, 86), (82, 70)],
                [(100, 140), (84, 140), (100, 122)]]
        return fills, cuts, 100
    if ch == "D":
        fills = [[(0, 0), (76, 0), (104, 28), (104, 112), (76, 140), (0, 140)]]
        cuts = [[(T, T), (62, T), (72, 42), (72, 98), (62, 108), (T, 108)]]
        return fills, cuts, 104
    if ch == "W":
        # squared W: three uprights on a shared base, the middle one cut short (same stroke and chamfers as S/P/E)
        fills = [[(0, 0), (T, 0), (T, 140), (0, 140)], [(64, 46), (64 + T, 46), (64 + T, 140), (64, 140)],
                 [(160 - T, 0), (160, 0), (160, 140), (160 - T, 140)], [(0, 108), (160, 108), (160, 140), (0, 140)]]
        cuts = [[(0, 140), (0, 112), (28, 140)], [(160, 140), (132, 140), (160, 112)], [(0, 0), (18, 0), (0, 18)],
                [(160, 0), (160, 18), (142, 0)]]
        return fills, cuts, 160
    if ch == "A":
        # squared A with a peaked (double-chamfered) top
        fills = [[(0, 0), (T, 0), (T, 140), (0, 140)], [(104 - T, 0), (104, 0), (104, 140), (104 - T, 140)],
                 [(0, 0), (104, 0), (104, T), (0, T)], [(0, 62), (104, 62), (104, 94), (0, 94)]]
        cuts = [[(0, 0), (36, 0), (0, 36)], [(104, 0), (68, 0), (104, 36)], [(0, 140), (0, 124), (16, 140)],
                [(104, 140), (88, 140), (104, 124)]]
        return fills, cuts, 104
    if ch == "V":
        # two uprights that lean into a chamfered point (same stroke as the W)
        fills = [[(0, 0), (T + 2, 0), (T + 2, 74), (70, 140), (36, 140), (0, 92)], [(106 - T, 0), (106, 0), (106, 92), (70, 140), (36, 140), (106 - T, 74)]]
        cuts = [[(0, 0), (18, 0), (0, 18)], [(106, 0), (106, 18), (88, 0)]]
        return fills, cuts, 106
    if ch == "R":
        # P bowl plus a kicked diagonal leg
        fills = [[(0, 0), (T, 0), (T, 140), (0, 140)], [(0, 0), (104, 0), (104, T), (0, T)],
                 [(104 - T, 0), (104, 0), (104, 86), (104 - T, 86)], [(0, 54), (104, 54), (104, 86), (0, 86)],
                 [(44, 86), (80, 86), (110, 140), (74, 140)]]
        cuts = [[(104, 0), (74, 0), (104, 30)], [(0, 140), (0, 118), (22, 140)]]
        return fills, cuts, 110
    if ch == " ":
        return [], [], 34
    raise KeyError(ch)


def word_mask(word: str, W: int, H: int, x0: float, y0: float, cap: float, shear: float, gap: float,
              slash_y: float, slash_h: float) -> np.ndarray:
    k = cap / 140.0
    m, d = new_mask(W, H)
    x = 0.0
    for ch in word:
        fills, cuts, adv = letter_polys(ch)

        def P(pts):
            return [(x0 + (x + px) * k + shear * (140 - py) * k, y0 + py * k) for px, py in pts]
        for f in fills:
            d.polygon(P(f), fill=255)
        for c in cuts:
            d.polygon(P(c), fill=0)
        x += adv + gap
    # one horizontal speed slash cuts every letter: the stencil bridge
    sy = y0 + slash_y * k
    sh = slash_h * k
    d.polygon([(0, sy), (W, sy - 0.02 * W * shear), (W, sy - 0.02 * W * shear + sh), (0, sy + sh)], fill=0)
    return arr(m)


def word_width(word: str, gap: float) -> float:
    return sum(letter_polys(c)[2] for c in word) + gap * (len(word) - 1)


def streaks(W: int, H: int, r: np.random.Generator, specs) -> List[Tuple[np.ndarray, np.ndarray]]:
    """Tapered speed streaks: (mask, colour) pairs. specs: (x_tail, x_head, y, thickness, colour)."""
    out = []
    for xt, xh, y, th, col in specs:
        m, d = new_mask(W, H)
        d.polygon([(xt, y + th * 0.45), (xh, y), (xh + th * 0.6, y + th * 0.5), (xh, y + th), (xt, y + th * 0.55)], fill=255)
        out.append((arr(m), col))
    return out


def splatter(W: int, H: int, r: np.random.Generator, centers: Sequence[Pt], n: int, spread: float, rmax: float) -> np.ndarray:
    m, d = new_mask(W, H)
    for _ in range(n):
        cx, cy = centers[int(r.integers(len(centers)))]
        dist = abs(r.normal(0, spread))
        a = r.uniform(0, 2 * math.pi)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        rad = rmax * (r.random() ** 3) * max(0.25, 1 - dist / (3 * spread))
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=255)
    return arr(m)


def wordmark(W: int, H: int, seed: str = "wordmark", subtitle: str | None = None, sub_px: float = 0.0,
             cap_frac: float = 0.6, glow: bool = True, streak_scale: float = 1.0, shift: float = 0.05,
             lines: Sequence[str] = ("WARP SPEED VR",), line_gap: float = 0.28, line_step: float = 0.0,
             hot: str = "VR") -> np.ndarray:
    """Slanted stencil wordmark. `lines` stack top to bottom (cap height `cap_frac` of H each, `line_gap` x cap apart);
    each later line is pushed right by `line_step` x cap so a stack follows the slant. x0/y0/ww describe the whole block.
    `hot`: a word at the end of the last line that is printed in crimson instead of bone (the VR of the store name)."""
    SS = 2
    w, h = W * SS, H * SS
    r = rng(seed)
    gap = 20.0
    shear = 0.26
    cap = h * cap_frac
    k = cap / 140
    widths = [word_width(t, gap) * k for t in lines]
    offs = [i * line_step * cap for i in range(len(lines))]
    ww = max(wl + o for wl, o in zip(widths, offs)) + shear * cap
    block_h = cap * len(lines) + line_gap * cap * (len(lines) - 1)
    x0 = (w - ww) / 2 + shift * w
    y0 = (h - block_h) / 2 - (0.07 * h if subtitle else 0)
    letters = np.zeros((h, w))
    hots = np.zeros((h, w))
    for i, t in enumerate(lines):
        # centre each line in the block width (after its slant step) so a stack stays balanced
        lx = x0 + offs[i] + (ww - shear * cap - widths[i] - offs[i]) * (0.5 if len(lines) > 1 else 0.0)
        ly = y0 + i * cap * (1 + line_gap)
        letters = np.maximum(letters, word_mask(t, w, h, lx, ly, cap, shear, gap, slash_y=66, slash_h=7))
        if hot and i == len(lines) - 1 and t.endswith(hot):
            hx = lx + (word_width(t, gap) - word_width(hot, gap)) * k
            hots = word_mask(hot, w, h, hx, ly, cap, shear, gap, slash_y=66, slash_h=7) * letters
    can = np.zeros((h, w, 4))
    key = max(2, int(cap * 0.035))
    # trailing speed streaks behind/left of the word
    sk = cap / 140.0
    def tail(frac):
        return max(0.015 * w, x0 - frac * streak_scale * w)
    specs = [(tail(0.26), x0 + 10 * sk, y0 + 14 * sk, 15 * sk, CRIMSON),
             (tail(0.18), x0 + 2 * sk, y0 + 46 * sk, 9 * sk, VOLT),
             (tail(0.30), x0 + 4 * sk, y0 + 92 * sk, 20 * sk, CRIMSON),
             (tail(0.14), x0 - 8 * sk, y0 + 124 * sk, 8 * sk, BONE)]
    st = streaks(w, h, r, specs)
    if glow:
        g = blur(dilate(letters, key), cap * 0.06)
        over(can, VIOLET, 0.55 * g)
        off = int(cap * 0.03)
        over(can, CRIMSON, 0.9 * blur(np.roll(np.roll(dilate(letters, key // 2), -off, 1), off // 2, 0), cap * 0.018))
        over(can, VOLT, 0.8 * blur(np.roll(np.roll(dilate(letters, key // 2), off, 1), -off // 2, 0), cap * 0.018))
    for m, col in st:
        over(can, INK, dilate(m, key // 2))
    for m, col in st:
        over(can, col, m)
    over(can, INK, dilate(letters, key))
    # split dual edge: crimson low-left, volt high-right, inside the keyline
    e = max(2, int(cap * 0.018))
    over(can, CRIMSON, np.clip(np.roll(np.roll(letters, -e, 1), e, 0) - 0, 0, 1) * dilate(letters, key) * 1.0)
    over(can, VOLT, np.clip(np.roll(np.roll(letters, e, 1), -e, 0), 0, 1) * dilate(letters, key) * 1.0)
    over(can, BONE, letters)
    over(can, CRIMSON, hots)
    # grit: worn chips, scratches and halftone in the lower half of each letter
    yy, xx = np.mgrid[0:h, 0:w]
    rel = np.clip(((yy - y0) % (cap * (1 + line_gap))) / cap, 0, 1)
    ht = halftone(h, w, np.clip((rel - 0.55) / 0.45, 0, 1) * 0.55, pitch=cap / 22.0, angle_deg=30)
    over(can, INK, ht * letters * 0.8)
    chips = periodic_noise(h, w, 1.15, r)
    edge = letters * (1 - erode(letters, int(cap * 0.03)))
    scratch, d = new_mask(w, h)
    for _ in range(26):
        x = r.uniform(x0 - 0.05 * w, x0 + ww)
        y = r.uniform(y0, y0 + block_h)
        L = r.uniform(0.02, 0.09) * w
        a = r.normal(-0.25, 0.12)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=255, width=int(r.integers(2, 5)))
    scratch = arr(scratch) * letters
    over(can, INK, np.clip(scratch * 0.9, 0, 1))
    worn = ((chips > 0.64) & (edge > 0.5)).astype(float)
    can[..., 3] *= 1 - blur(worn, 1.2) * 0.95
    spl = splatter(w, h, r, [(x0 + ww * 0.1, y0 - 0.05 * cap), (x0 + ww * 0.85, y0 + block_h + cap * 0.05),
                             (x0 + ww * 0.55, y0 - 0.08 * cap)], 260, cap * 0.18, cap * 0.035)
    over(can, CRIMSON, spl * (1 - letters))
    if subtitle:
        fpx = int(sub_px * SS)
        font = ImageFont.truetype(FONT_SUB, fpx)
        m, d = new_mask(w, h)
        tw = d.textlength(subtitle, font=font)
        tx = x0 + (ww - tw) / 2
        ty = y0 + block_h + 0.10 * h
        d.text((tx, ty), subtitle, font=font, fill=255)
        sm = arr(m)
        # shear the subtitle to match the slant
        sm_img = to_img(sm).transform((w, h), Image.AFFINE, (1, shear, -shear * (ty + fpx), 0, 1, 0), Image.BICUBIC)
        sm = arr(sm_img)
        over(can, INK, dilate(sm, max(2, fpx // 10)))
        over(can, VOLT, sm)
    return downsample(can, W, H)


# ================================================================ backgrounds ================================
def grunge_bg(S: int, seed: str, lines: bool = True) -> np.ndarray:
    r = rng(seed)
    can = np.zeros((S, S, 4))
    can[..., :3] = INK
    can[..., 3] = 1
    yy, xx = np.mgrid[0:S, 0:S] / S
    haze = np.exp(-(((xx - 0.5) / 0.42) ** 2 + ((yy - 0.45) / 0.42) ** 2))
    over(can, VIOLET, 0.55 * haze)
    n1 = periodic_noise(S, S, 1.4, r)
    over(can, np.array([0.02, 0.015, 0.03]), 0.6 * (n1 > 0.55))
    over(can, BONE, 0.05 * periodic_noise(S, S, 0.6, r))
    if lines:
        m, d = new_mask(S, S)
        for i in range(14):
            y = r.uniform(-0.2, 1.2) * S
            th = r.uniform(0.004, 0.018) * S
            d.polygon([(-0.1 * S, y + 0.35 * S), (1.1 * S, y - 0.35 * S), (1.1 * S, y - 0.35 * S + th),
                       (-0.1 * S, y + 0.35 * S + th)], fill=int(r.integers(60, 200)))
        over(can, CRIMSON, arr(m) * 0.35)
        m, d = new_mask(S, S)
        for i in range(6):
            y = r.uniform(0, 1) * S
            th = r.uniform(0.003, 0.009) * S
            d.polygon([(-0.1 * S, y + 0.35 * S), (1.1 * S, y - 0.35 * S), (1.1 * S, y - 0.35 * S + th),
                       (-0.1 * S, y + 0.35 * S + th)], fill=int(r.integers(80, 220)))
        over(can, VOLT, arr(m) * 0.3)
    speck = r.random((S, S))
    over(can, BONE, (speck > 0.9985) * 0.6)
    vign = np.clip(1.2 * np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2), 0, 1) ** 2
    over(can, INK, 0.7 * vign)
    return can


# ================================================================ build panel ================================
def build_panel(S: int = 768) -> np.ndarray:
    """Tileable riveted, weathered corrugated steel with worn crimson/volt hazard chevrons along the edges and a
    spray-painted SPEED skull stencil. Kept mid-bright (mean luminance ~0.45, like the original) so the tier tint
    and damage darkening still read."""
    r = rng("panel")
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float64)
    # corrugation: 16 ridges across the tile (tileable), lit from upper left
    ph = 2 * math.pi * xx / (S / 16)
    slope = np.cos(ph)
    base = 0.47 + 0.11 * slope + 0.04 * np.sin(2 * ph)
    rgb = np.stack([base * 0.98, base * 0.98, base * 1.04], axis=-1)
    # plate seams on a 2 x 2 grid (seams at 0 and S/2 so the tile wraps on a seam)
    seam = np.zeros((S, S))
    for c in (0, S // 2):
        for dpx in range(-3, 4):
            seam[:, (c + dpx) % S] = np.maximum(seam[:, (c + dpx) % S], 1 - abs(dpx) / 4)
            seam[(c + dpx) % S, :] = np.maximum(seam[(c + dpx) % S, :], 1 - abs(dpx) / 4)
    rgb *= (1 - 0.55 * seam)[..., None]
    # bevel light on the plate edges
    hl = np.zeros((S, S))
    for c in (0, S // 2):
        for dpx in (4, 5, 6):
            hl[:, (c + dpx) % S] += 0.07
            hl[(c + dpx) % S, :] += 0.07
    rgb += hl[..., None]
    # weathering: tileable grime, rust blotches, rain streaks
    grime = periodic_noise(S, S, 1.5, r)
    rust = periodic_noise(S, S, 1.8, r)
    fine = periodic_noise(S, S, 0.8, r)
    rgb *= (0.86 + 0.24 * grime)[..., None]
    rust_m = np.clip((rust - 0.58) / 0.2, 0, 1) * (0.6 + 0.4 * fine)
    rust_col = np.array([0.46, 0.22, 0.12])
    rgb = rgb * (1 - 0.6 * rust_m[..., None]) + rust_col * 0.6 * rust_m[..., None]
    streak = np.zeros((S, S))
    for _ in range(40):
        x = int(r.integers(0, S))
        y0 = int(r.integers(0, S))
        L = int(r.integers(S // 8, S // 2))
        wpx = int(r.integers(2, 7))
        ys = (np.arange(y0, y0 + L) % S)
        prof = np.linspace(1, 0, L) ** 1.5 * r.uniform(0.2, 0.6)
        for dx in range(-wpx, wpx + 1):
            streak[ys, (x + dx) % S] = np.maximum(streak[ys, (x + dx) % S], prof * (1 - abs(dx) / (wpx + 1)))
    rgb *= (1 - 0.35 * streak)[..., None]
    # hazard chevron bands centred on the tile seams (x = 0 and y = 0), so they join across repeats
    band = S * 0.055
    def chevrons(coord_along, coord_across):
        u = (coord_along + np.abs(coord_across) * 1.0) / (S / 12)
        return (np.floor(u) % 2).astype(float)
    ay = np.minimum(yy, S - yy)                      # distance to the y seam (wrapped)
    ax_ = np.minimum(xx, S - xx)
    yband = ay < band
    xband = ax_ < band
    sy = np.where(yy < S / 2, yy, yy - S)
    sx = np.where(xx < S / 2, xx, xx - S)
    cy = chevrons(xx, sy)
    cx = chevrons(yy, sx)
    hz_wear = np.clip((periodic_noise(S, S, 1.1, r) - 0.35) / 0.3, 0, 1)
    def paint(mask, stripes):
        col = np.where(stripes[..., None] > 0.5, CRIMSON * 0.92, VOLT * 0.88)
        a = mask * hz_wear * (0.85 + 0.15 * fine)
        return col, a
    for mask, stripes in ((yband.astype(float), cy), (xband.astype(float), cx)):
        col, a = paint(mask, stripes)
        # thin ink border lines framing the band
        rgb[:] = rgb * (1 - a[..., None]) + col * a[..., None]
    for d_ in (band, band + 1, band + 2):
        for c in (int(d_), S - int(d_)):
            rgb[c % S, :] *= 0.55
            rgb[:, c % S] *= 0.55
    # rivets along every plate edge (every 48 px), domed
    riv = np.zeros((S, S))
    rivhl = np.zeros((S, S))
    off = band + 14
    pos = [p for p in np.arange(24, S, 48)]
    centers = []
    for c in (0, S // 2):
        for o in (off, -off):
            for p in pos:
                centers.append(((c + o) % S, p))
                centers.append((p, (c + o) % S))
    for cx_, cy_ in centers:
        dx = ((xx - cx_ + S / 2) % S) - S / 2
        dy = ((yy - cy_ + S / 2) % S) - S / 2
        d2 = dx * dx + dy * dy
        rr = 7.0
        inside = d2 < rr * rr
        riv = np.maximum(riv, inside * 1.0)
        rivhl += inside * np.clip(1 - ((dx + 2.5) ** 2 + (dy + 2.5) ** 2) / 14, 0, 1)
        ring = (d2 >= rr * rr) & (d2 < (rr + 2.5) ** 2)
        riv = np.maximum(riv, ring * 0.5)
    rgb = rgb * (1 - 0.45 * riv[..., None] * (riv[..., None] < 0.9))
    rgb = np.where(riv[..., None] >= 0.99, rgb * 0.75 + 0.18, rgb)
    rgb += 0.35 * rivhl[..., None]
    # spray-painted stencil: the SPEED skull, bone with crimson bolt, overspray, drips, worn
    E = 360
    em = emblem_masks(E * 2)
    def down(m):
        return np.asarray(to_img(m).resize((E, E), Image.LANCZOS), dtype=np.float64) / 255.0
    skull = down(np.clip(em["skull_solid"] - em["cuts"], 0, 1))
    wings = down(em["wings"])
    bolt = down(em["bolt"])
    def place(m):
        big = np.zeros((S, S))
        o = (S - E) // 2
        big[o:o + E, o:o + E] = m
        return big
    skull, wings, bolt = place(skull), place(wings), place(bolt)
    stencil = np.maximum(skull, wings)
    spray_wear = np.clip((periodic_noise(S, S, 0.9, r) - 0.25) / 0.35, 0, 1)
    over_spray = blur(stencil, 6) * 0.35
    drips = np.zeros((S, S))
    for _ in range(14):
        x = int(r.integers((S - E) // 2 + 40, (S + E) // 2 - 40))
        col_ = stencil[:, x]
        ys = np.where(col_ > 0.5)[0]
        if len(ys) == 0:
            continue
        y0 = ys.max()
        L = int(r.integers(12, 70))
        drips[y0:min(S, y0 + L), x - 1:x + 2] = np.linspace(1, 0.3, min(S, y0 + L) - y0)[:, None]
    paint_a = np.clip(np.maximum(stencil * 0.92, over_spray) + drips * 0.8, 0, 1) * spray_wear
    paint_col = BONE * 0.95
    rgb = rgb * (1 - paint_a[..., None]) + paint_col * paint_a[..., None]
    bolt_a = np.clip(bolt + blur(bolt, 4) * 0.4, 0, 1) * spray_wear
    rgb = rgb * (1 - bolt_a[..., None]) + CRIMSON * 0.95 * bolt_a[..., None]
    # final scratches and specks (wrapping)
    m, d = new_mask(S, S)
    for _ in range(90):
        x, y = r.uniform(0, S), r.uniform(0, S)
        L = r.uniform(8, 70)
        a = r.uniform(0, math.pi)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=int(r.integers(90, 255)), width=1)
    sc = arr(m)
    rgb = rgb * (1 - 0.3 * sc[..., None]) + 0.75 * 0.3 * sc[..., None]
    rgb = np.clip(rgb, 0, 1)
    out = np.ones((S, S, 4))
    out[..., :3] = rgb
    return out


# ================================================================ main =======================================
def main() -> None:
    OUT.mkdir(exist_ok=True)
    print("[branding]")
    # emblem 512 transparent
    sym = emblem(512)
    save_rgba(sym, OUT / "logo-symbol.png")
    # wordmark: 2048 x 512 (4:1, matches the fixed 2.2 x 0.55 m title quad in R23VrUI.TitleMoment);
    # "WARP SPEED VR" on one line, so the cap height drops to fit the 4:1 frame
    wm = wordmark(2048, 512, cap_frac=0.315, streak_scale=0.42, shift=0.03)
    save_rgba(wm, OUT / "logo-wordmark.png")
    # app icon 1024 opaque
    icon = grunge_bg(1024, "icon")
    em = emblem(860, seed="icon-emblem")
    o = (1024 - 860) // 2
    sub = icon[o:o + 860, o:o + 860]
    over(sub, em[..., :3], em[..., 3])
    icon[..., 3] = 1
    save_rgba(icon, OUT / "app-icon-1024.png", opaque=True)
    # adaptive foreground 432 (solid emblem inside the 66/108 safe-zone circle: radius 132 px), background 432 opaque
    fg = np.zeros((432, 432, 4))
    e2 = emblem(220, seed="fg-emblem")
    o = (432 - 220) // 2
    fg[o:o + 220, o:o + 220] = e2
    save_rgba(fg, OUT / "android-adaptive-foreground-432.png")
    bg = grunge_bg(432, "adaptive-bg")
    save_rgba(bg, OUT / "android-adaptive-background-432.png", opaque=True)
    # splash 1024 x 512: emblem left, wordmark + subtitle right
    sp = np.zeros((512, 1024, 4))
    e3 = emblem(372, seed="splash-emblem")
    sp[70:442, 8:380] = e3
    # splash: WARP over SPEED (stacked, stepped right along the slant) so both words stay large
    w3 = wordmark(640, 400, seed="splash-word", subtitle="CONSERVE MOMENTUM // BREAK EVERYTHING", sub_px=26,
                  cap_frac=0.215, streak_scale=0.12, shift=0.0, lines=("WARP", "SPEED VR"), line_gap=0.2,
                  line_step=0.0)
    region = sp[56:456, 376:1016]
    over(region, w3[..., :3], w3[..., 3])
    save_rgba(sp, OUT / "splash-logo.png")
    # build panel
    panel = build_panel(768)
    save_rgba(panel, OUT / "build_panel_user.png", opaque=True)

    # deliver
    import sys
    if "--preview" in sys.argv:
        print("  preview only (out/); not delivered")
        return
    for name in ("logo-symbol.png", "logo-wordmark.png", "app-icon-1024.png", "android-adaptive-foreground-432.png",
                 "android-adaptive-background-432.png", "splash-logo.png"):
        shutil.copyfile(OUT / name, BRAND / name)
    for name in ("logo-symbol.png", "logo-wordmark.png"):
        shutil.copyfile(OUT / name, BRAND_SA / name)
    shutil.copyfile(OUT / "build_panel_user.png", PANEL)
    print("  delivered to", BRAND.relative_to(ROOT), ",", BRAND_SA.relative_to(ROOT), "and", PANEL.relative_to(ROOT))


if __name__ == "__main__":
    main()
