#!/usr/bin/env python3
"""SPEED thumbnail renderer: a small, fast, self-contained software 3D renderer (Python + NumPy + PIL).

It reads SPEED's own game meshes (.meshbin / .skinbin plus their albedo, normal and emission PNGs) and renders crisp
studio pictures with a gritty three-point rig on SPEED's void-punk palette (void #0E0B14, crimson #FF1E56 and toxic
volt #C8FF00 rim lights). Everything is deterministic, so a re-run reproduces identical files.

What it makes
  1. Character skin thumbnails   UI/Resources/R24OutfitThumbnails/NNN.png (256x256, void backdrop)
       one per Appearance/*.json, file number = that json's "sourceIndex" (so new characters appear automatically)
  2. Weapon / item pictures      512x256 (or the existing size) transparent PNGs from the game's own models:
       - guns          WeaponSkins/*.skinbin + painted albedo/surface maps (the gun's default skin)
       - melee, grenades, wand, consumables, supply crates   .meshbin + their maps (when the model exists)
     written to  HandsWeapons/*-icon.png  (StreamingAssets, only the files already shipped),
                 HandsWeapons/Resources/R242Inventory/*.bytes  (existing inventory pictures),
                 and the base64 pictures embedded in Input/R23WeaponWheelIcons.cs
  3. Skin picker sheets          UI/Resources/R243SkinPreviews/<gun>.bytes + <gun>-sheet.png
       one cell per painted skin of each gun (cell order = the .bytes list), used by the Weapons menu skin cards
  4. A contact sheet for checking everything: deliverables/wave2c-previews/thumbnails-contact.png

Run (from anywhere, ~10 s on a 16-core machine):
    python3 tools/speed-branding/render_thumbnails.py            # everything, writes into the project
    python3 tools/speed-branding/render_thumbnails.py --only characters
    python3 tools/speed-branding/render_thumbnails.py --only icons --only skins
    python3 tools/speed-branding/render_thumbnails.py --dry-run  # render + contact sheet only, touch no project file

Re-run it after new models land (new melee/grenade meshbins, new Appearance/*.json characters).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import multiprocessing as mp
import os
import re
import struct
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SA = ROOT / "Assets" / "StreamingAssets" / "PlayableR23"
APPEAR = SA / "Appearance"
HANDS = SA / "HandsWeapons"
SKINS = SA / "WeaponSkins"
EXPL = SA / "Explosives"
CONS = SA / "Consumables"
UI_RES = ROOT / "Assets" / "Ashfall" / "Integration" / "Playable" / "UI" / "Resources"
OUTFIT_DIR = UI_RES / "R24OutfitThumbnails"
SKIN_DIR = UI_RES / "R243SkinPreviews"
INV_DIR = ROOT / "Assets" / "Ashfall" / "Integration" / "Playable" / "HandsWeapons" / "Resources" / "R242Inventory"
WHEEL_CS = ROOT / "Assets" / "Ashfall" / "Integration" / "Playable" / "Input" / "R23WeaponWheelIcons.cs"
CONTACT = ROOT / "deliverables" / "wave2c-previews" / "thumbnails-contact.png"

VOID = np.array([0x0E, 0x0B, 0x14], np.float32) / 255.0
CRIMSON = np.array([0xFF, 0x1E, 0x56], np.float32) / 255.0
VOLT = np.array([0xC8, 0xFF, 0x00], np.float32) / 255.0


# ============================================================================================ textures
def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


_tex_cache: Dict[Tuple[str, int], "Tex"] = {}


class Tex:
    """An RGBA8 image sampled bilinearly with wrap; large maps are box-reduced once (these are thumbnails)."""

    def __init__(self, path: Path, max_size: int = 1024):
        im = Image.open(path).convert("RGBA")
        while max(im.size) > max_size:
            im = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.BOX)
        self.a = np.asarray(im, np.uint8)
        self.h, self.w = self.a.shape[:2]

    @staticmethod
    def get(path: Path, max_size: int = 1024) -> Optional["Tex"]:
        key = (str(path), max_size)
        if key not in _tex_cache:
            _tex_cache[key] = Tex(path, max_size) if path.is_file() else None
        return _tex_cache[key]

    def sample(self, uv: np.ndarray) -> np.ndarray:
        """uv (n,2) Unity convention (v up) -> (n,4) float 0..1, still in the file's encoding."""
        x = uv[:, 0] * self.w - 0.5
        y = (1.0 - uv[:, 1]) * self.h - 0.5
        x0 = np.floor(x)
        y0 = np.floor(y)
        fx = (x - x0).astype(np.float32)[:, None]
        fy = (y - y0).astype(np.float32)[:, None]
        x0 = x0.astype(np.int64)
        y0 = y0.astype(np.int64)
        xa, xb = x0 % self.w, (x0 + 1) % self.w
        ya, yb = y0 % self.h, (y0 + 1) % self.h
        a = self.a
        top = a[ya, xa] * (1 - fx) + a[ya, xb] * fx
        bot = a[yb, xa] * (1 - fx) + a[yb, xb] * fx
        return ((top * (1 - fy) + bot * fy) / 255.0).astype(np.float32)


# ============================================================================================ geometry
@dataclass
class Material:
    kind: str = "flat"  # flat | pbr | pack | skin
    color: Tuple[float, float, float, float] = (0.7, 0.7, 0.7, 1.0)
    metallic: float = 0.0
    roughness: float = 0.6
    base: Optional[Tex] = None
    normal: Optional[Tex] = None
    mr: Optional[Tex] = None  # glTF metallic (B) / roughness (G)
    occ: Optional[Tex] = None
    emi: Optional[Tex] = None
    emi_color: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    emi_energy: float = 1.0
    occ_strength: float = 1.0
    double_sided: bool = True
    pack: List[Tuple[Optional[Tex], Optional[Tex], Optional[Tex]]] = field(default_factory=list)
    surface: Optional[Tex] = None  # skin: normal RGB + smoothness A
    ao_strength: float = 1.0
    uv_tile: float = 1.0


@dataclass
class Part:
    pos: np.ndarray
    nrm: np.ndarray
    uv: np.ndarray
    tris: np.ndarray
    mat: Material
    metal: Optional[np.ndarray] = None  # per-vertex metallic (skin meshes)
    name: str = ""


def _read_floats(buf: bytes, off: int, count: int) -> Tuple[np.ndarray, int]:
    return np.frombuffer(buf, np.float32, count, off), off + 4 * count


def read_gun_meshbin(path: Path) -> List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]]:
    """'M32R' gun mesh: parts of (positions, normals, uvs, triangles, material index)."""
    b = path.read_bytes()
    magic, count = struct.unpack_from("<ii", b, 0)
    if magic != 0x5232334D:
        raise ValueError(f"{path.name}: not an M32R mesh")
    off = 8
    out = []
    for _ in range(count):
        nv, nt, mi = struct.unpack_from("<iii", b, off)
        off += 12
        v = np.frombuffer(b, np.float32, nv * 8, off).reshape(nv, 8)
        off += nv * 32
        idx = np.frombuffer(b, np.int32, nt, off).reshape(-1, 3)
        off += nt * 4
        out.append((v[:, 0:3].copy(), v[:, 3:6].copy(), v[:, 6:8].copy(), idx.copy(), mi))
    return out


def read_body_meshbin(path: Path) -> List[Tuple[str, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]]:
    """Character mesh: 'A32R' (float) or 'P42R' (compact 16-bit) parts of (name, pos, nrm, uv, tris, material)."""
    b = path.read_bytes()
    magic, count = struct.unpack_from("<ii", b, 0)
    compact = magic == 0x52323450
    if not compact and magic != 0x52323341:
        raise ValueError(f"{path.name}: unknown appearance mesh")
    off = 8
    out = []
    for _ in range(count):
        (ln,) = struct.unpack_from("<i", b, off)
        off += 4
        name = b[off:off + ln].decode("utf-8")
        off += ln
        nv, nt, mi = struct.unpack_from("<iii", b, off)
        off += 12
        if compact:
            dt = np.dtype([("p", "<i2", 3), ("n", "i1", 3), ("uv", "<u2", 2)])
            v = np.frombuffer(b, dt, nv, off)
            off += nv * dt.itemsize
            pos = v["p"].astype(np.float32) / 4096.0
            nrm = v["n"].astype(np.float32)
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
            uv = v["uv"].astype(np.float32) / 65535.0
            idx = np.frombuffer(b, "<u2", nt, off).astype(np.int32).reshape(-1, 3)
            off += nt * 2
        else:
            v = np.frombuffer(b, np.float32, nv * 8, off).reshape(nv, 8)
            off += nv * 32
            pos, nrm, uv = v[:, 0:3].copy(), v[:, 3:6].copy(), v[:, 6:8].copy()
            idx = np.frombuffer(b, np.int32, nt, off).reshape(-1, 3).copy()
            off += nt * 4
        out.append((name, pos, nrm, uv, idx, mi))
    return out


def read_skinbin(path: Path) -> List[Tuple[str, int, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """'R26S' v2 weapon skin: entries of (art, part, pos, nrm, uv, metallic, tris)."""
    b = path.read_bytes()
    magic, ver, count = struct.unpack_from("<4sii", b, 0)
    if magic != b"R26S" or ver != 2:
        raise ValueError(f"{path.name}: unsupported skinbin")
    off = 12
    out = []
    for _ in range(count):
        (ln,) = struct.unpack_from("<i", b, off)
        off += 4
        art = b[off:off + ln].decode("utf-8")
        off += ln
        part, nv, ni = struct.unpack_from("<iii", b, off)
        off += 12
        if nv:
            dt = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("t", "<f4", 4), ("uv", "<f4", 2), ("c", "u1", 4)])
            v = np.frombuffer(b, dt, nv, off)
            idx = np.frombuffer(b, np.int32, ni, off + nv * dt.itemsize).reshape(-1, 3)
            out.append((art, part, v["p"].copy(), v["n"].copy(), v["uv"].copy(), v["c"][:, 0].astype(np.float32) / 255.0, idx.copy()))
        off += nv * 52 + ni * 4
    return out


def _file(folder: Path, name: str) -> Optional[Path]:
    return folder / name if name and (folder / name).is_file() else None


def gltf_material(folder: Path, m: dict, tex_size: int = 1024) -> Material:
    mat = Material(kind="pbr")
    mat.color = tuple(m.get("color", [1, 1, 1, 1]))
    mat.metallic = float(m.get("metallic", 0.0))
    mat.roughness = float(m.get("roughness", 0.6))
    mat.double_sided = bool(m.get("doubleSided", True))
    mat.occ_strength = float(m.get("occlusionStrength", 1.0))

    def tex(key: str) -> Optional[Tex]:
        p = _file(folder, m.get(key, ""))
        return Tex.get(p, tex_size) if p else None

    mat.base, mat.normal, mat.mr, mat.occ, mat.emi = tex("baseColor"), tex("normal"), tex("metallicMap"), tex("occlusion"), tex("emission")
    if m.get("emissionColor"):
        mat.emi_color = tuple(m["emissionColor"][:3])
    mat.emi_energy = float(m.get("emissionEnergy", m.get("emissionStrength", 1.0)))
    if not m.get("baseColor") and "sourceMaps" in m:
        mat.kind = "pack"
        maps = m["sourceMaps"]
        for i in range(0, len(maps), 3):
            trio = [Tex.get(p, tex_size) if (p := _file(folder, n)) else None for n in maps[i:i + 3]]
            mat.pack.append(tuple(trio))  # color, normal, response (R metal, G smooth, B emission)
        mat.uv_tile = float(len(mat.pack))
    elif mat.base is None and mat.mr is None:
        mat.kind = "flat"
    return mat


def read_consumable_meshbin(path: Path):
    """'C32R' consumable / supply crate mesh: named parts of (pos, nrm, tris, material, preparation) without uvs."""
    b = path.read_bytes()
    magic, count = struct.unpack_from("<ii", b, 0)
    if magic != 0x52323343:
        raise ValueError(f"{path.name}: not a C32R mesh")
    off = 8
    out = []
    for _ in range(count):
        (ln,) = struct.unpack_from("<i", b, off)
        off += 4 + ln
        nv, nt, mi, prep = struct.unpack_from("<iiii", b, off)
        off += 16
        v = np.frombuffer(b, np.float32, nv * 6, off).reshape(nv, 6)
        off += nv * 24
        idx = np.frombuffer(b, np.int32, nt, off).reshape(-1, 3)
        off += nt * 4
        out.append((v[:, 0:3].copy(), v[:, 3:6].copy(), idx.copy(), mi, prep))
    return out


def load_meshbin_parts(folder: Path, name: str, tex_size: int = 1024) -> List[Part]:
    manifest = json.loads((folder / f"{name}.json").read_text())
    mats = [gltf_material(folder, m, tex_size) for m in manifest["materials"]]
    parts = []
    if (folder / f"{name}.meshbin").read_bytes()[:4] == b"C32R":
        for i, (pos, nrm, tris, mi, prep) in enumerate(read_consumable_meshbin(folder / f"{name}.meshbin")):
            if prep == 2:  # the peeled banana is hidden until eaten
                continue
            mat = mats[min(mi, len(mats) - 1)]
            mat.kind, mat.double_sided = "flat", True
            parts.append(Part(pos, nrm, np.zeros((len(pos), 2), np.float32), tris, mat, name=f"{name}#{i}"))
        return parts
    for i, (pos, nrm, uv, tris, mi) in enumerate(read_gun_meshbin(folder / f"{name}.meshbin")):
        parts.append(Part(pos, nrm, uv, tris, mats[min(mi, len(mats) - 1)], name=f"{name}#{i}"))
    return parts


_skin_index: Optional[dict] = None


def skin_index() -> dict:
    global _skin_index
    if _skin_index is None:
        _skin_index = {p["id"]: p for p in json.loads((SKINS / "index.json").read_text())["profiles"]}
    return _skin_index


# Parts that are alternate poses of something already drawn, so a rest-pose picture leaves them out.
SKIN_EXCLUDE_ARTS = {"m60": {"m60-donor"}}


def load_skin_gun(profile: str, skin_id: Optional[str] = None) -> List[Part]:
    """The gun `profile` in painted skin `skin_id` (None = the gun's default skin), in rest pose."""
    row = skin_index()[profile]
    skins = row.get("skins", [])
    skin = next((s for s in skins if s["id"] == skin_id), skins[0] if skins else None)
    if skin is None:
        raise ValueError(f"{profile}: no painted skin")
    fname = skin.get("file") or row.get("file")
    offsets = {(a["name"], p["index"]): p.get("offset", [0, 0, 0]) for a in row["arts"] for p in a["parts"]}
    mat = Material(kind="skin", double_sided=False)
    mat.base = Tex.get(SKINS / skin["albedo"], 1024)
    mat.surface = Tex.get(SKINS / skin["surface"], 1024)
    parts = []
    for art, idx, pos, nrm, uv, metal, tris in read_skinbin(SKINS / fname):
        if art in SKIN_EXCLUDE_ARTS.get(profile, ()):
            continue
        off = np.array(offsets.get((art, idx), [0, 0, 0]), np.float32)
        parts.append(Part(pos + off, nrm, uv, tris, mat, metal, name=f"{art}#{idx}"))
    return parts


def _rot_from_to(a, b) -> np.ndarray:
    a, b = _unit(a), _unit(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.99999:
        return np.diag([-1.0, 1.0, -1.0]).astype(np.float32)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]], np.float32)
    return (np.eye(3, dtype=np.float32) + k + k @ k / (1 + c)).astype(np.float32)


def _place(part: Part, rot: np.ndarray, scale: np.ndarray, at: np.ndarray) -> Part:
    m = rot @ np.diag(scale)
    pos = part.pos @ m.T + at
    nrm = part.nrm @ np.linalg.inv(m)  # inverse-transpose for non-uniform scale (row-vector form)
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    return Part(pos.astype(np.float32), nrm.astype(np.float32), part.uv, part.tris, part.mat, part.metal, part.name)


def _segment(part: Part, p0, p1, diameter: float) -> Part:
    """The game's own Segment(): the unit capsule scaled (diameter, length, diameter) from p0 to p1."""
    p0, p1 = np.asarray(p0, np.float32), np.asarray(p1, np.float32)
    d = p1 - p0
    length = max(float(np.linalg.norm(d)), 1e-3)
    return _place(part, _rot_from_to((0, 1, 0), d), np.array([diameter, length, diameter], np.float32), (p0 + p1) / 2)


def load_character(json_path: Path) -> Tuple[dict, List[Part]]:
    """The outfit's kit assembled in the same standing menu pose the game uses for the podium preview."""
    meta = json.loads(json_path.read_text())
    mats = []
    for m in meta["materials"]:
        mat = gltf_material(APPEAR, m, 1024)
        mat.double_sided = bool(m.get("doubleSided", False))
        mats.append(mat)
    raw = {}
    order = []
    for name, pos, nrm, uv, tris, mi in read_body_meshbin(APPEAR / f"{meta['id']}.meshbin"):
        raw[name] = Part(pos, nrm, uv, tris, mats[min(mi, len(mats) - 1)], name=name)
        order.append(name)
    eye = np.eye(3, dtype=np.float32)
    one = np.ones(3, np.float32)
    jacket_scale = np.array([1, 0.55, 1], np.float32)
    out: List[Part] = []

    def has(n):
        return n in raw

    if has("Jacket"):
        out.append(_place(raw["Jacket"], eye, jacket_scale, np.array([0, 1.20, 0], np.float32)))
    if has("PackBack"):
        out.append(_place(raw["PackBack"], eye, jacket_scale, np.array([0, 1.20, 0], np.float32)))
    if has("ChestPlate"):
        out.append(_place(raw["ChestPlate"], eye, one, np.array([0, 1.24, 0.17], np.float32)))
    if has("Belt"):
        out.append(_place(raw["Belt"], eye, one, np.array([0, 0.91, 0], np.float32)))
    for side, pre in ((-1.0, "L"), (1.0, "R")):
        if has(pre + "Thigh"):
            out.append(_segment(raw[pre + "Thigh"], (side * .105, .91, 0), (side * .12, .51, .02), .14))
        if has(pre + "Shin"):
            out.append(_segment(raw[pre + "Shin"], (side * .12, .51, .02), (side * .13, .12, -.015), .115))
        if has(pre + "Boot"):
            out.append(_place(raw[pre + "Boot"], eye, one, np.array([side * .13, .08, .03], np.float32)))
        # relaxed arm: shoulder -> elbow -> wrist with the legacy segment lengths
        sh = np.array([side * .205, 1.47, 0], np.float32)
        elbow = sh + _unit([side * .30, -.93, -.06]) * 0.286
        wrist = elbow + _unit([side * .06, -.93, .28]) * 0.24
        if has(pre + "UpperArm"):
            out.append(_segment(raw[pre + "UpperArm"], sh, elbow, .125))
        if has(pre + "Forearm"):
            out.append(_segment(raw[pre + "Forearm"], elbow, wrist, .105))
        hand = HANDS_PREVIEW.get(pre)
        if hand is not None:
            gm = mats[min(int(meta.get("gloveMaterialIndex", 0)), len(mats) - 1)]
            hp = Part(hand.pos, hand.nrm, hand.uv, hand.tris, gm, name=pre + "Hand")
            fingers = _unit(wrist - elbow)
            base = np.array([[0, -1, 0], [0, 0, 0], [1, 0, 0]], np.float32)  # placeholder, replaced below
            # fingers (+Z) follow the forearm, thumb (+/-X) faces forward, back of the hand faces away from the body
            if pre == "L":
                cols = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], np.float32).T
            else:
                cols = np.array([[0, 0, -1], [1, 0, 0], [0, -1, 0]], np.float32).T
            r = _rot_from_to((0, -1, 0), fingers) @ cols
            w = np.array(meta.get("leftWrist" if pre == "L" else "rightWrist", [0, 0, 0]), np.float32) + np.array([side * .0024, -.0025, .0025], np.float32)
            out.append(_place(hp, r, one, wrist - r @ w))
    if has("AvatarHead"):
        out.append(raw["AvatarHead"])
    for name in order:  # anything else the kit ships (packs, wings, accessories) stays where it was authored
        if name not in {"Jacket", "PackBack", "ChestPlate", "Belt", "LThigh", "RThigh", "LShin", "RShin", "LBoot", "RBoot",
                        "LUpperArm", "RUpperArm", "LForearm", "RForearm", "AvatarHead"}:
            out.append(raw[name])
    return meta, out


HANDS_PREVIEW: Dict[str, Part] = {}


def load_hand_meshes() -> None:
    for pre, stem in (("L", "preview-menu-left"), ("R", "preview-menu-right")):
        f = APPEAR / f"{stem}.meshbin"
        if f.is_file():
            pos, nrm, uv, tris, _ = read_gun_meshbin(f)[0]
            HANDS_PREVIEW[pre] = Part(pos, nrm, uv, tris, Material(), name=stem)


# ============================================================================================ camera + raster
def _unit(v) -> np.ndarray:
    v = np.asarray(v, np.float32)
    return v / max(float(np.linalg.norm(v)), 1e-9)


@dataclass
class Camera:
    forward: np.ndarray  # direction the camera looks along (world, Unity axes)
    right: np.ndarray
    up: np.ndarray

    @staticmethod
    def make(base_forward, yaw_deg: float = 0.0, pitch_deg: float = 0.0, roll_deg: float = 0.0) -> "Camera":
        f = _unit(base_forward)
        yw = math.radians(yaw_deg)
        c, s = math.cos(yw), math.sin(yw)
        f = np.array([c * f[0] + s * f[2], f[1], -s * f[0] + c * f[2]], np.float32)  # yaw about world Y
        right = _unit(np.cross([0, 1, 0], f))
        up = _unit(np.cross(f, right))
        p = math.radians(pitch_deg)  # positive = look down on the subject
        f2 = _unit(math.cos(p) * f - math.sin(p) * up)
        right = _unit(np.cross([0, 1, 0], f2))
        up = _unit(np.cross(f2, right))
        r = math.radians(roll_deg)
        right, up = math.cos(r) * right + math.sin(r) * up, -math.sin(r) * right + math.cos(r) * up
        return Camera(f2, _unit(right), _unit(up))


def rasterize(P: np.ndarray, tris: np.ndarray, W: int, H: int, limit: int = 3_000_000):
    """Nearest-triangle buffer: tri id, barycentrics (l1,l2) per pixel. P = (N,3) pixel x, pixel y, depth."""
    zbuf = np.full(W * H, np.inf, np.float32)
    tid = np.full(W * H, -1, np.int32)
    bw1 = np.zeros(W * H, np.float32)
    bw2 = np.zeros(W * H, np.float32)
    if len(tris) == 0:
        return tid.reshape(H, W), bw1.reshape(H, W), bw2.reshape(H, W)
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    x1, y1, z1, x2, y2, z2, x3, y3, z3 = a[:, 0], a[:, 1], a[:, 2], b[:, 0], b[:, 1], b[:, 2], c[:, 0], c[:, 1], c[:, 2]
    det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    ix0 = np.maximum(np.ceil(np.minimum(np.minimum(x1, x2), x3) - 0.5), 0).astype(np.int32)
    ix1 = np.minimum(np.floor(np.maximum(np.maximum(x1, x2), x3) - 0.5), W - 1).astype(np.int32)
    iy0 = np.maximum(np.ceil(np.minimum(np.minimum(y1, y2), y3) - 0.5), 0).astype(np.int32)
    iy1 = np.minimum(np.floor(np.maximum(np.maximum(y1, y2), y3) - 0.5), H - 1).astype(np.int32)
    ok = (np.abs(det) > 1e-9) & (ix1 >= ix0) & (iy1 >= iy0)
    ids = np.nonzero(ok)[0]
    if len(ids) == 0:
        return tid.reshape(H, W), bw1.reshape(H, W), bw2.reshape(H, W)
    w = (ix1 - ix0 + 1)[ids]
    h = (iy1 - iy0 + 1)[ids]
    order = np.argsort(w * h, kind="stable")
    ids, w, h = ids[order], w[order], h[order]
    inv = np.zeros_like(det)
    inv[ids] = 1.0 / det[ids]
    c0x, c0y = (y2 - y3) * inv, (x3 - x2) * inv
    c1x, c1y = (y3 - y1) * inv, (x1 - x3) * inv
    n_total = len(ids)
    i = 0
    while i < n_total:
        n = min(n_total - i, 60000)
        while True:
            mw, mh = int(w[i:i + n].max()), int(h[i:i + n].max())
            if n * mw * mh <= limit or n == 1:
                break
            n = max(1, n // 2)
        t = ids[i:i + n]
        gx = np.arange(mw, dtype=np.float32)[None, None, :]
        gy = np.arange(mh, dtype=np.float32)[None, :, None]
        dx = (ix0[t][:, None, None] + gx + 0.5) - x3[t][:, None, None]
        dy = (iy0[t][:, None, None] + gy + 0.5) - y3[t][:, None, None]
        l1 = c0x[t][:, None, None] * dx + c0y[t][:, None, None] * dy
        l2 = c1x[t][:, None, None] * dx + c1y[t][:, None, None] * dy
        l3 = 1.0 - l1 - l2
        eps = -1e-5
        m = (l1 >= eps) & (l2 >= eps) & (l3 >= eps) & (gx < w[i:i + n][:, None, None]) & (gy < h[i:i + n][:, None, None])
        k, yy, xx = np.nonzero(m)
        if len(k):
            tt = t[k]
            f1, f2, f3 = l1[k, yy, xx], l2[k, yy, xx], l3[k, yy, xx]
            z = f1 * z1[tt] + f2 * z2[tt] + f3 * z3[tt]
            pix = (iy0[tt] + yy) * W + (ix0[tt] + xx)
            keep = z < zbuf[pix]
            if keep.any():
                tt, f1, f2, z, pix = tt[keep], f1[keep], f2[keep], z[keep], pix[keep]
                o = np.argsort(-z, kind="stable")  # far first, so the nearest write lands last
                pix = pix[o]
                zbuf[pix] = z[o]
                tid[pix] = tt[o]
                bw1[pix] = f1[o]
                bw2[pix] = f2[o]
        i += n
    return tid.reshape(H, W), bw1.reshape(H, W), bw2.reshape(H, W)


# ============================================================================================ scene + shading
@dataclass
class Scene:
    pos: np.ndarray
    nrm: np.ndarray
    uv: np.ndarray
    tan: np.ndarray
    bit: np.ndarray
    metal: np.ndarray
    tris: np.ndarray
    tri_mat: np.ndarray
    flat_n: np.ndarray
    materials: List[Material]


def build_scene(parts: List[Part], transform: Optional[np.ndarray] = None) -> Scene:
    P, N, U, T, B, M, TR, TM, FN = [], [], [], [], [], [], [], [], []
    mats: List[Material] = []
    base = 0
    for part in parts:
        if part.mat not in mats:
            mats.append(part.mat)
        pos = part.pos.astype(np.float32)
        nrm = part.nrm.astype(np.float32)
        if transform is not None:
            pos = pos @ transform[:3, :3].T + transform[:3, 3]
            nrm = nrm @ transform[:3, :3].T
        tris = part.tris.astype(np.int64)
        a, b, c = pos[tris[:, 0]], pos[tris[:, 1]], pos[tris[:, 2]]
        gn = np.cross(b - a, c - a)
        avg = nrm[tris[:, 0]] + nrm[tris[:, 1]] + nrm[tris[:, 2]]
        if float(np.sum(np.sign(np.einsum("ij,ij->i", gn, avg)))) < 0:  # winding opposite the normals: flip it
            tris = tris[:, [0, 2, 1]]
            gn = -gn
        ln = np.linalg.norm(gn, axis=1, keepdims=True)
        gn = gn / np.maximum(ln, 1e-12)
        # tangent frame from the uv layout (accumulated per vertex)
        uv = part.uv.astype(np.float32)
        e1, e2 = b - a, c - a
        du1, dv1 = uv[tris[:, 1], 0] - uv[tris[:, 0], 0], uv[tris[:, 1], 1] - uv[tris[:, 0], 1]
        du2, dv2 = uv[tris[:, 2], 0] - uv[tris[:, 0], 0], uv[tris[:, 2], 1] - uv[tris[:, 0], 1]
        d = du1 * dv2 - du2 * dv1
        r = np.where(np.abs(d) > 1e-12, 1.0 / np.where(np.abs(d) > 1e-12, d, 1.0), 0.0).astype(np.float32)
        tt = (e1 * dv2[:, None] - e2 * dv1[:, None]) * r[:, None]
        bb = (e2 * du1[:, None] - e1 * du2[:, None]) * r[:, None]
        tan = np.zeros_like(pos)
        bit = np.zeros_like(pos)
        for k in range(3):
            np.add.at(tan, tris[:, k], tt)
            np.add.at(bit, tris[:, k], bb)
        P.append(pos)
        N.append(nrm)
        U.append(uv)
        T.append(tan)
        B.append(bit)
        M.append(part.metal if part.metal is not None else np.full(len(pos), -1.0, np.float32))
        TR.append(tris + base)
        TM.append(np.full(len(tris), mats.index(part.mat), np.int32))
        FN.append(gn.astype(np.float32))
        base += len(pos)
    return Scene(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T), np.concatenate(B), np.concatenate(M),
                 np.concatenate(TR).astype(np.int32), np.concatenate(TM), np.concatenate(FN), mats)


def bounds_in_view(scene: Scene, cam: Camera, rows: Optional[np.ndarray] = None):
    p = scene.pos if rows is None else scene.pos[rows]
    sx = p @ cam.right
    sy = p @ cam.up
    return float(sx.min()), float(sx.max()), float(sy.min()), float(sy.max())


class Rig:
    """Camera-space three-point studio rig: warm key, cool fill, crimson and volt rims, hemisphere ambient."""

    def __init__(self, cam: Camera, rim: float = 1.0, key: float = 1.0):
        def dirn(x, y, z):
            return _unit(x * cam.right + y * cam.up - z * cam.forward)  # z>0 = toward the camera

        self.lights = [
            (dirn(-0.55, 0.72, 0.55), np.array([1.0, 0.93, 0.82], np.float32) * 2.5 * key),
            (dirn(0.75, 0.10, 0.60), np.array([0.45, 0.58, 0.90], np.float32) * 0.78),
            (dirn(-0.85, 0.30, -0.50), CRIMSON * 2.3 * rim),
            (dirn(0.85, 0.40, -0.45), VOLT * 1.35 * rim),
        ]
        self.key_dir = self.lights[0][0]
        self.sky = np.array([0.20, 0.17, 0.30], np.float32)
        self.ground = np.array([0.05, 0.04, 0.07], np.float32)

    def env(self, r: np.ndarray, rough: np.ndarray) -> np.ndarray:
        y = r[:, 1:2]
        t = np.clip(y * 0.5 + 0.5, 0, 1)
        e = self.ground[None] * (1 - t) + np.array([0.55, 0.50, 0.70], np.float32)[None] * t * t
        box = np.clip(r @ self.key_dir, 0, 1)[:, None] ** (2.0 + 22.0 * (1 - rough[:, None]))
        rim_c = np.clip(r @ self.lights[2][0], 0, 1)[:, None] ** (3.0 + 14.0 * (1 - rough[:, None]))
        rim_v = np.clip(r @ self.lights[3][0], 0, 1)[:, None] ** (3.0 + 14.0 * (1 - rough[:, None]))
        return e + np.array([1.6, 1.5, 1.35], np.float32) * box + CRIMSON * 0.7 * rim_c + VOLT * 0.5 * rim_v


def _mat_inputs(mat: Material, uv: np.ndarray, vmetal: np.ndarray):
    """Per-pixel albedo (linear), metal, smoothness, ao, emission and tangent-space normal (or None)."""
    n = len(uv)
    emi = np.zeros((n, 3), np.float32)
    nt = None
    if mat.kind == "skin":
        a = mat.base.sample(uv) if mat.base else np.ones((n, 4), np.float32)
        s = mat.surface.sample(uv) if mat.surface else np.tile(np.array([0.5, 0.5, 1.0, 0.4], np.float32), (n, 1))
        albedo = srgb_to_linear(a[:, :3])
        ao = 1.0 - mat.ao_strength * (1.0 - a[:, 3])
        metal = np.clip(vmetal, 0, 1)
        smooth = s[:, 3]
        nt = s[:, :3] * 2 - 1
    elif mat.kind == "pack" and mat.pack:
        sets = len(mat.pack)
        u = uv[:, 0] * sets
        which = (uv[:, 0] >= 0.5).astype(np.int32) if sets > 1 else np.zeros(n, np.int32)
        uu = np.stack([np.where(which == 1, u - 1.0, u), uv[:, 1]], 1)
        albedo = np.zeros((n, 3), np.float32)
        metal = np.zeros(n, np.float32)
        smooth = np.full(n, 0.4, np.float32)
        ao = np.ones(n, np.float32)
        nt = np.tile(np.array([0, 0, 1], np.float32), (n, 1))
        for si, (ct, nm, rs) in enumerate(mat.pack):
            m = which == si
            if not m.any():
                continue
            if ct is not None:
                c = ct.sample(uu[m])
                albedo[m] = srgb_to_linear(c[:, :3])
            if rs is not None:
                r = rs.sample(uu[m])
                metal[m], smooth[m] = r[:, 0], r[:, 1]
                emi[m] = albedo[m] * r[:, 2:3]
            if nm is not None:
                nt[m] = nm.sample(uu[m])[:, :3] * 2 - 1
    else:
        col = np.array(mat.color[:3], np.float32)
        albedo = np.tile(srgb_to_linear(col), (n, 1))
        if mat.base is not None:
            albedo = albedo * srgb_to_linear(mat.base.sample(uv)[:, :3])
        metal = np.full(n, mat.metallic, np.float32)
        rough = np.full(n, mat.roughness, np.float32)
        if mat.mr is not None:
            m = mat.mr.sample(uv)
            rough = rough * m[:, 1]
            metal = metal * m[:, 2]
        smooth = 1 - np.clip(rough, 0, 1)
        ao = np.ones(n, np.float32)
        if mat.occ is not None:
            ao = 1.0 - mat.occ_strength * (1.0 - mat.occ.sample(uv)[:, 0])
        if mat.normal is not None:
            nt = mat.normal.sample(uv)[:, :3] * 2 - 1
        if mat.emi is not None:
            ec = np.array(mat.emi_color, np.float32)
            emi = srgb_to_linear(mat.emi.sample(uv)[:, :3]) * srgb_to_linear(ec)[None] * mat.emi_energy
    return albedo, metal, np.clip(smooth, 0.02, 0.98), np.clip(ao, 0, 1), emi, nt


def shade(scene: Scene, tid: np.ndarray, w1: np.ndarray, w2: np.ndarray, cam: Camera, rig: Rig, exposure: float = 1.0, flat: bool = False):
    """Deferred shading of the visible pixels -> (H,W,3) linear colour and (H,W) coverage."""
    H, W = tid.shape
    ys, xs = np.nonzero(tid >= 0)
    t = tid[ys, xs]
    b0, b1 = w1[ys, xs][:, None], w2[ys, xs][:, None]  # rasterize() gives the weights of vertices 0 and 1
    b2 = 1.0 - b0 - b1
    tr = scene.tris[t]
    i0, i1, i2 = tr[:, 0], tr[:, 1], tr[:, 2]

    def lerp(arr):
        return arr[i0] * b0 + arr[i1] * b1 + arr[i2] * b2

    uv = lerp(scene.uv)
    nrm = lerp(scene.nrm)
    tan = lerp(scene.tan)
    bit = lerp(scene.bit)
    vmetal = scene.metal[i0] * b0[:, 0] + scene.metal[i1] * b1[:, 0] + scene.metal[i2] * b2[:, 0]
    gn = scene.flat_n[t]
    if flat:  # boxy hard-surface props read better with face normals
        nrm = gn.copy()
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    view = -cam.forward
    facing = np.einsum("ij,j->i", gn, view)
    flip = np.where(facing < 0, -1.0, 1.0).astype(np.float32)[:, None]
    mat_of = scene.tri_mat[t]

    albedo = np.zeros((len(t), 3), np.float32)
    metal = np.zeros(len(t), np.float32)
    smooth = np.zeros(len(t), np.float32)
    ao = np.ones(len(t), np.float32)
    emi = np.zeros((len(t), 3), np.float32)
    nout = nrm.copy()
    for mi, mat in enumerate(scene.materials):
        sel = np.nonzero(mat_of == mi)[0]
        if len(sel) == 0:
            continue
        a, m, s, o, e, nt = _mat_inputs(mat, uv[sel], vmetal[sel])
        albedo[sel], metal[sel], smooth[sel], ao[sel], emi[sel] = a, m, s, o, e
        if nt is not None:
            n_ = nrm[sel]
            T = tan[sel] - n_ * np.einsum("ij,ij->i", n_, tan[sel])[:, None]
            T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
            Bv = bit[sel] - n_ * np.einsum("ij,ij->i", n_, bit[sel])[:, None] - T * np.einsum("ij,ij->i", T, bit[sel])[:, None]
            Bv /= np.maximum(np.linalg.norm(Bv, axis=1, keepdims=True), 1e-9)
            ln = np.maximum(np.linalg.norm(nt, axis=1, keepdims=True), 1e-3)
            nt = nt / ln
            nm = T * nt[:, 0:1] + Bv * nt[:, 1:2] + n_ * nt[:, 2:3]
            nm /= np.maximum(np.linalg.norm(nm, axis=1, keepdims=True), 1e-9)
            good = np.isfinite(nm).all(axis=1)
            nout[sel[good]] = nm[good]
    n = nout * flip
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    rough = 1 - smooth
    f0 = 0.04 * (1 - metal[:, None]) + albedo * metal[:, None]
    diff_col = albedo * (1 - metal[:, None])
    hemi = rig.ground[None] * (1 - (n[:, 1:2] * 0.5 + 0.5)) + rig.sky[None] * (n[:, 1:2] * 0.5 + 0.5)
    col = diff_col * hemi * ao[:, None]
    shin = 2.0 ** (2.0 + smooth * 9.0)
    norm = (shin + 8.0) / 25.0
    fres = np.clip(1 - np.einsum("ij,j->i", n, view), 0, 1) ** 5
    for ldir, lcol in rig.lights:
        ndl = np.clip(n @ ldir, 0, 1)
        col += diff_col * lcol[None] * ndl[:, None]
        hv = _unit(ldir + view)
        ndh = np.clip(n @ hv, 0, 1)
        spec = (ndh ** shin) * norm * ndl + (ndh ** 10) * ndl * 0.05 * (1.0 - 0.5 * smooth)  # tight glint + broad sheen
        col += FORM_FLOOR[None] * lcol[None] * ndl[:, None]  # keeps near-black gunmetal readable
        fr = f0 + (1 - f0) * (fres * (0.35 + 0.65 * smooth))[:, None]
        col += fr * lcol[None] * spec[:, None] * 0.9
    refl = 2 * np.einsum("ij,ij->i", n, np.broadcast_to(view, n.shape))[:, None] * n - view[None]
    env = rig.env(refl, rough)
    fr_env = f0 + (1 - f0) * (fres * smooth)[:, None]
    col += fr_env * env * (0.45 + 0.95 * smooth[:, None]) * ao[:, None]
    col += emi
    col *= exposure

    img = np.zeros((H, W, 3), np.float32)
    img[ys, xs] = col
    cov = np.zeros((H, W), np.float32)
    cov[ys, xs] = 1.0
    return img, cov


FORM_FLOOR = np.array([0.022, 0.023, 0.028], np.float32)


def tonemap(lin: np.ndarray) -> np.ndarray:
    """ACES-ish filmic curve with a touch of grit (contrast), then sRGB."""
    x = lin * 0.95
    c = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    c = np.clip((c - 0.5) * 1.08 + 0.5, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055).astype(np.float32)


def render_parts(parts: List[Part], size: Tuple[int, int], cam: Camera, ss: int = 3, fit: Tuple[float, float] = (0.92, 0.92),
                 center_bias: Tuple[float, float] = (0.0, 0.0), rim: float = 1.0, key: float = 1.0, exposure: float = 1.0, flat: bool = False):
    """Render to (premultiplied sRGB float image (H,W,3), coverage (H,W)) at `size`, supersampled by `ss`."""
    scene = build_scene(parts)
    W, H = size[0] * ss, size[1] * ss
    x0, x1, y0, y1 = bounds_in_view(scene, cam)
    sc = min(W * fit[0] / max(x1 - x0, 1e-6), H * fit[1] / max(y1 - y0, 1e-6))
    cx, cy = (x0 + x1) / 2 - center_bias[0] * (x1 - x0), (y0 + y1) / 2 - center_bias[1] * (y1 - y0)
    sx = (scene.pos @ cam.right - cx) * sc + W / 2
    sy = H / 2 - (scene.pos @ cam.up - cy) * sc
    sz = scene.pos @ cam.forward
    P = np.stack([sx, sy, sz], 1).astype(np.float32)
    # back-face culling per triangle (single-sided materials only)
    front = (scene.flat_n @ (-cam.forward)) > 0
    dbl = np.array([m.double_sided for m in scene.materials])[scene.tri_mat]
    keep = front | dbl
    tris = scene.tris
    tid_map = np.nonzero(keep)[0]
    tid, w1, w2 = rasterize(P, tris[tid_map], W, H)
    tid = np.where(tid >= 0, tid_map[np.maximum(tid, 0)], -1).astype(np.int32)
    rig = Rig(cam, rim=rim, key=key)
    lin, cov = shade(scene, tid, w1, w2, cam, rig, exposure, flat)
    srgb = tonemap(lin)
    srgb *= cov[..., None]  # premultiplied
    if ss > 1:
        srgb = srgb.reshape(size[1], ss, size[0], ss, 3).mean(axis=(1, 3))
        cov = cov.reshape(size[1], ss, size[0], ss).mean(axis=(1, 3))
    return srgb, cov


def to_rgba(srgb_pm: np.ndarray, cov: np.ndarray) -> Image.Image:
    a = np.clip(cov, 0, 1)
    rgb = np.where(a[..., None] > 1e-4, srgb_pm / np.maximum(a[..., None], 1e-4), 0)
    out = np.dstack([np.clip(rgb, 0, 1), a])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")


def void_backdrop(size: Tuple[int, int], seed: int, glow: float = 1.0) -> np.ndarray:
    """SPEED void #0E0B14 with a faint crimson floor-glow and volt haze, plus fine film grain."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    bg = np.tile(VOID, (h, w, 1))
    d = np.sqrt(((u - 0.5) / 0.75) ** 2 + ((v - 0.42) / 0.7) ** 2)
    bg += np.array([0.040, 0.026, 0.060], np.float32) * np.clip(1 - d, 0, 1)[..., None] ** 1.6 * glow
    floor = np.exp(-((v - 0.96) / 0.10) ** 2) * np.exp(-((u - 0.5) / 0.38) ** 2)
    bg += CRIMSON * 0.075 * floor[..., None] * glow
    haze = np.exp(-((u - 0.92) ** 2 + (v - 0.05) ** 2) / 0.05)
    bg += VOLT * 0.018 * haze[..., None] * glow
    bg *= (1 - 0.35 * np.clip(d - 0.7, 0, 1))[..., None]  # vignette
    g = np.random.default_rng(seed).normal(0, 0.006, (h, w, 1)).astype(np.float32)
    return np.clip(bg + g, 0, 1)


def encode_png(im: Image.Image) -> bytes:
    bio = io.BytesIO()
    im.save(bio, "PNG", optimize=True)
    return bio.getvalue()


# ============================================================================================ jobs
@dataclass
class IconSpec:
    key: str  # id used by the game (wheel id / file stem)
    size: Tuple[int, int] = (512, 256)
    source: str = "skin"  # skin | meshbin
    profile: str = ""  # skin profile or mesh stem
    folder: Optional[Path] = None
    yaw: float = 14.0
    pitch: float = 7.0
    roll: float = 0.0
    base: Tuple[float, float, float] = (1, 0, 0)  # camera forward in world: (1,0,0) = camera on the left, barrel to screen left
    fit: Tuple[float, float] = (0.94, 0.90)
    exclude_parts: Tuple[str, ...] = ()
    rim: float = 1.0
    key_gain: float = 1.0
    exposure: float = 1.0
    flat: bool = False


GUN_IDS = ["akm", "awp", "cx4", "dt11", "fal", "m1014", "m60", "magnum", "matadors", "mk18", "mp5", "mp9", "p90", "px4", "rfb", "s85", "smaw", "spr", "tec9", "ump", "uzis", "1911", "pump12", "hand50", "drum45", "vec", "amr50", "hyper2", "drum12", "xbow", "lever", "gl40"]

# Per-gun tweaks, kept small: side view with a little yaw/pitch, barrel to the left.
ICON_TWEAKS: Dict[str, dict] = {
    "dt11": dict(yaw=12, pitch=8),
    "m60": dict(yaw=12),
    "smaw": dict(yaw=16, pitch=9),
    "magnum": dict(yaw=14),
    "matadors": dict(yaw=22, pitch=9),
    "uzis": dict(yaw=22, pitch=9),
}


def icon_specs() -> List[IconSpec]:
    specs: List[IconSpec] = []
    idx = skin_index()
    for g in GUN_IDS:
        if g in idx and idx[g].get("skins"):
            specs.append(IconSpec(key=g, source="skin", profile=g, **ICON_TWEAKS.get(g, {})))
    # meshbin guns that keep their model-pack look only if they have no painted skin yet
    for g in ("mk18", "rfb"):
        if not (g in idx and idx[g].get("skins")) and (HANDS / f"{g}.meshbin").is_file():
            specs.append(IconSpec(key=g, source="meshbin", profile=g, folder=HANDS))
    if (HANDS / "mg338.meshbin").is_file():
        specs.append(IconSpec(key="mg338", size=(384, 192), source="meshbin", profile="mg338", folder=HANDS, yaw=12))
    # melee: blade tip toward the lower left like the pictures the backpack already expects
    melee = {"knife": 32.0, "katana": 26.0, "excalibur": 42.0, "cyberblade": 34.0}  # degrees the tip points below horizontal
    for name, roll in melee.items():
        if (HANDS / f"{name}.meshbin").is_file():
            specs.append(IconSpec(key=name, source="meshbin", profile=name, folder=HANDS, base=(1, 0, 0), yaw=18, pitch=0, roll=-(90.0 + roll), fit=(0.92, 0.9), rim=1.1))
    # thrown / carried items
    for name, folder, size, extra in (("frag", EXPL, (512, 256), dict(base=(0, 0, -1), yaw=-30, pitch=12)),
                                      ("zone", EXPL, (512, 256), dict(base=(0, 0, -1), yaw=-30, pitch=12)),
                                      ("flash", EXPL, (288, 288), dict(base=(0, 0, -1), yaw=-30, pitch=12)),
                                      ("smoke", EXPL, (288, 288), dict(base=(0, 0, -1), yaw=-30, pitch=12))):
        if (folder / f"{name}.meshbin").is_file():
            specs.append(IconSpec(key=name, size=size, source="meshbin", profile=name, folder=folder, **extra))
    if (EXPL / "shieldgrenade.meshbin").is_file():
        specs.append(IconSpec(key="shield", size=(384, 192), source="meshbin", profile="shieldgrenade", folder=EXPL, base=(0, 0, -1), yaw=-30, pitch=12))
    if (HANDS / "wand.meshbin").is_file():
        specs.append(IconSpec(key="wand", size=(384, 192), source="meshbin", profile="wand", folder=HANDS, base=(1, 0, 0), yaw=10, pitch=0, roll=-14, fit=(0.94, 0.9)))
    for name in ("banana", "soda", "shaker"):
        if (CONS / f"{name}.meshbin").is_file():
            specs.append(IconSpec(key=name, size=(288, 288), source="meshbin", profile=name, folder=CONS, base=(0, 0, -1), yaw=-28, pitch=14, fit=(0.9, 0.9)))
    for name in ("pistol", "rifle", "shells", "sniper", "smg", "builds"):
        if (CONS / "Supplies" / f"{name}.meshbin").is_file():
            specs.append(IconSpec(key=f"supply-{name}", size=(288, 192), source="meshbin", profile=name, folder=CONS / "Supplies", base=(0, 0, 1), yaw=32, pitch=24, fit=(0.9, 0.9), flat=True, exposure=1.5))
    return specs


def render_icon(spec: IconSpec) -> Tuple[str, Image.Image]:
    if spec.source == "skin":
        parts = load_skin_gun(spec.profile)
    else:
        parts = load_meshbin_parts(spec.folder, spec.profile)
    cam = Camera.make(spec.base, spec.yaw, spec.pitch, spec.roll)
    srgb, cov = render_parts(parts, spec.size, cam, ss=3, fit=spec.fit, rim=spec.rim, key=spec.key_gain, exposure=spec.exposure, flat=spec.flat)
    return spec.key, to_rgba(srgb, cov)


def render_character(json_path: Path) -> Tuple[int, str, Image.Image]:
    load_hand_meshes()
    meta, parts = load_character(json_path)
    cam = Camera.make((0, 0, -1), yaw_deg=-26, pitch_deg=4)
    size = (256, 256)
    ss = 3
    srgb, cov = render_parts(parts, size, cam, ss=ss, fit=(0.78, 0.93), rim=1.0, exposure=1.3)
    bg = void_backdrop(size, seed=int(meta["sourceIndex"]) + 7)
    # soft contact shadow so the figure stands on the void
    yy, xx = np.mgrid[0:256, 0:256].astype(np.float32)
    sh = np.exp(-(((xx - 128) / 62.0) ** 2 + ((yy - 242) / 7.0) ** 2))
    bg = bg * (1 - 0.55 * sh[..., None])
    out = bg * (1 - cov[..., None]) + srgb
    return int(meta["sourceIndex"]), meta["id"], Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


SHEET_CELL = (192, 90)  # matches the 166 x 78 px photo frame of the Weapons-menu skin cards
SHEET_COLUMNS = 6


def render_skin_cell(args: Tuple[str, str]) -> Tuple[str, str, Image.Image]:
    profile, skin = args
    spec_kw = ICON_TWEAKS.get(profile, {})
    parts = load_skin_gun(profile, skin)
    cam = Camera.make((1, 0, 0), spec_kw.get("yaw", 14) + 4, spec_kw.get("pitch", 7) + 8)
    size = SHEET_CELL
    srgb, cov = render_parts(parts, size, cam, ss=4, fit=(0.93, 0.86), rim=1.0)
    bg = void_backdrop(size, seed=int(hashlib.md5(f"{profile}/{skin}".encode()).hexdigest()[:6], 16), glow=1.2)
    out = bg * (1 - cov[..., None]) + srgb
    return profile, skin, Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


# ============================================================================================ output
def unity_guid(rel: str) -> str:
    return hashlib.md5(("speed-thumbnails:" + rel).encode()).hexdigest()


TEX_META = """fileFormatVersion: 2
guid: {guid}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: {mips}
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
    flipGreenChannel: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMipmapLimit: {ignore}
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: {filt}
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: {npot}
  lightmap: 0
  compressionQuality: 50
  spriteMode: 0
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {{x: 0.5, y: 0.5}}
  spritePixelsToUnits: 100
  spriteBorder: {{x: 0, y: 0, z: 0, w: 0}}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 1
  spriteTessellationMethod: 0
  spriteTessellationDetail: -1
  spriteGeometrySubdivision: -1
  textureType: 0
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 1
  swizzle: 50462976
  cookieLightType: 1
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: {fmt}
    textureCompression: {comp}
    compressionQuality: 100
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    customData:
    physicsShape: []
    bones: []
    spriteID:
    internalID: 0
    vertices: []
    indices:
    edges: []
    weights: []
    secondaryTextures: []
    spriteCustomMetadata:
      entries: []
    nameFileIdTable: {{}}
  mipmapLimitGroupName:
  pSDRemoveMatte: 0
  userData:
  assetBundleName:
  assetBundleVariant:
"""

TEXT_META = """fileFormatVersion: 2
guid: {guid}
TextScriptImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def write_meta(path: Path, kind: str) -> None:
    meta = Path(str(path) + ".meta")
    if meta.exists():
        return
    rel = str(path.relative_to(ROOT))
    guid = unity_guid(rel)
    if kind == "text":
        meta.write_text(TEXT_META.format(guid=guid))
    elif kind == "outfit":  # point-sampled picture, no mips (as the other menu pictures)
        meta.write_text(TEX_META.format(guid=guid, mips=0, ignore=0, filt=1, npot=1, fmt=4, comp=0))
    else:  # sheet: trilinear + mips, clamped
        meta.write_text(TEX_META.format(guid=guid, mips=1, ignore=1, filt=2, npot=0, fmt=-1, comp=1))


def write_if_changed(path: Path, data: bytes) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and path.read_bytes() == data:
        return False
    path.write_bytes(data)
    return True


def replace_wheel_icons(images: Dict[str, bytes], dry: bool) -> List[str]:
    """Swap base64 pictures inside R23WeaponWheelIcons.cs for the freshly rendered ones (same code, new bytes)."""
    text = WHEEL_CS.read_text()
    changed = []
    for key, data in images.items():
        pat = re.compile(r'(case "' + re.escape(key) + r'":\s*return\s+(?:System\.)?Convert\.FromBase64String\(")([A-Za-z0-9+/=]+)("\))')
        b64 = base64.b64encode(data).decode()
        new, n = pat.subn(lambda m: m.group(1) + b64 + m.group(3), text, count=1)
        if n:
            text = new
            changed.append(key)
    if not dry:
        WHEEL_CS.write_text(text)
    return changed


# ============================================================================================ contact sheet
def contact_sheet(chars: Dict[int, Image.Image], icons: Dict[str, Image.Image], sheets: Dict[str, Image.Image], path: Path) -> None:
    bgc = (24, 20, 34)
    pad = 6
    label_h = 14
    parts = []
    cw = 128
    cols = 10
    rows = (len(chars) + cols - 1) // cols
    sheet1 = Image.new("RGB", (cols * (cw + pad), rows * (cw + label_h + pad)), bgc)
    d = ImageDraw.Draw(sheet1)
    for i, k in enumerate(sorted(chars)):
        x, y = (i % cols) * (cw + pad), (i // cols) * (cw + label_h + pad)
        sheet1.paste(chars[k].convert("RGB").resize((cw, cw), Image.LANCZOS), (x, y + label_h))
        d.text((x + 2, y + 1), f"{k:03d}", fill=(200, 255, 0))
    parts.append(sheet1)
    iw, ih = 192, 96
    icols = 8
    keys = sorted(icons)
    irows = (len(keys) + icols - 1) // icols
    sheet2 = Image.new("RGB", (icols * (iw + pad), irows * (ih + label_h + pad)), (14, 11, 20))
    d = ImageDraw.Draw(sheet2)
    for i, k in enumerate(keys):
        x, y = (i % icols) * (iw + pad), (i // icols) * (ih + label_h + pad)
        im = icons[k].copy()
        im.thumbnail((iw, ih), Image.LANCZOS)
        sheet2.paste(im, (x + (iw - im.width) // 2, y + label_h + (ih - im.height) // 2), im)
        d.text((x + 2, y + 1), k, fill=(255, 30, 86))
    parts.append(sheet2)
    if sheets:
        scols = 4
        skeys = sorted(sheets)
        srows = (len(skeys) + scols - 1) // scols
        sheet3 = Image.new("RGB", (scols * (SHEET_CELL[0] + pad), srows * (SHEET_CELL[1] + label_h + pad)), bgc)
        d = ImageDraw.Draw(sheet3)
        for i, k in enumerate(skeys):
            x, y = (i % scols) * (SHEET_CELL[0] + pad), (i // scols) * (SHEET_CELL[1] + label_h + pad)
            sheet3.paste(sheets[k], (x, y + label_h))
            d.text((x + 2, y + 1), k, fill=(255, 255, 255))
        parts.append(sheet3)
    W = max(p.width for p in parts)
    H = sum(p.height for p in parts) + pad * (len(parts) - 1)
    out = Image.new("RGB", (W, H), bgc)
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height + pad
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, "PNG", optimize=True)


# ============================================================================================ main
def _job(args):
    kind, payload = args
    if kind == "icon":
        return kind, render_icon(payload)
    if kind == "char":
        return kind, render_character(payload)
    if kind == "skin":
        return kind, render_skin_cell(payload)
    raise ValueError(kind)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", action="append", choices=["characters", "icons", "skins"], help="limit what is rendered (repeatable)")
    ap.add_argument("--dry-run", action="store_true", help="render and write only the contact sheet; leave project files alone")
    ap.add_argument("--jobs", type=int, default=min(16, os.cpu_count() or 4))
    ap.add_argument("--contact", type=Path, default=CONTACT)
    args = ap.parse_args()
    want = set(args.only or ["characters", "icons", "skins"])
    t0 = time.time()

    jobs = []
    if "characters" in want:
        for jp in sorted(APPEAR.glob("*.json")):
            if jp.name.startswith("preview") or "sourceIndex" not in json.loads(jp.read_text()):
                continue
            jobs.append(("char", jp))
    specs = icon_specs() if "icons" in want else []
    jobs += [("icon", s) for s in specs]
    sheet_profiles: Dict[str, List[str]] = {}
    if "skins" in want:
        for pid, row in skin_index().items():
            ids = [s["id"] for s in row.get("skins", [])]
            if ids and (row.get("file") or any(s.get("file") for s in row["skins"])):
                sheet_profiles[pid] = ids
        jobs += [("skin", (pid, sid)) for pid, ids in sheet_profiles.items() for sid in ids]
    # biggest first keeps the pool busy
    jobs.sort(key=lambda j: 0 if j[0] == "char" else 1)

    chars: Dict[int, Image.Image] = {}
    char_ids: Dict[int, str] = {}
    icons: Dict[str, Image.Image] = {}
    cells: Dict[Tuple[str, str], Image.Image] = {}
    failures = []
    with mp.get_context("fork").Pool(args.jobs) as pool:
        for kind, res in pool.imap_unordered(_job, jobs, chunksize=1):
            if kind == "char":
                chars[res[0]] = res[2]
                char_ids[res[0]] = res[1]
            elif kind == "icon":
                icons[res[0]] = res[1]
            else:
                cells[(res[0], res[1])] = res[2]
    # a failed job raises inside imap and aborts; reaching here means all rendered
    print(f"rendered {len(chars)} characters, {len(icons)} icons, {len(cells)} skin cells in {time.time() - t0:.1f}s")

    sheets: Dict[str, Image.Image] = {}
    for pid, ids in sheet_profiles.items():
        cols = min(SHEET_COLUMNS, len(ids))
        rows = (len(ids) + cols - 1) // cols
        sh = Image.new("RGB", (cols * SHEET_CELL[0], rows * SHEET_CELL[1]), tuple(int(c * 255) for c in VOID))
        for i, sid in enumerate(ids):
            sh.paste(cells[(pid, sid)], ((i % cols) * SHEET_CELL[0], (i // cols) * SHEET_CELL[1]))
        sheets[pid] = sh

    if not args.dry_run:
        written = []
        for k, im in chars.items():
            p = OUTFIT_DIR / f"{k:03d}.png"
            if write_if_changed(p, encode_png(im)):
                written.append(p)
            write_meta(p, "outfit")
        icon_png = {k: encode_png(im) for k, im in icons.items()}
        # (a) StreamingAssets pictures already shipped next to the models
        sa_names = {"awp": "awp", "cyberblade": "cyberblade", "dt11": "dt11", "matadors": "dual-matadors", "uzis": "dual-uzis",
                    "excalibur": "excalibur", "katana": "katana", "knife": "knife", "m60": "m60", "smaw": "smaw"}
        for key, stem in sa_names.items():
            p = HANDS / f"{stem}-icon.png"
            if key in icon_png and p.is_file() and write_if_changed(p, icon_png[key]):
                written.append(p)
        # (b) Resources/R242Inventory/*.bytes that already exist
        for p in sorted(INV_DIR.glob("*.bytes")):
            key = p.stem
            if key in icon_png and write_if_changed(p, icon_png[key]):
                written.append(p)
        # (c) base64 pictures embedded in the weapon-wheel code
        wheel = replace_wheel_icons({k: v for k, v in icon_png.items()}, dry=False)
        # (d) skin picker sheets + indices
        for pid, ids in sheets.items():
            sp = SKIN_DIR / f"{pid}-sheet.png"
            if write_if_changed(sp, encode_png(sheets[pid])):
                written.append(sp)
            write_meta(sp, "sheet")
            cols = min(SHEET_COLUMNS, len(sheet_profiles[pid]))
            ip = SKIN_DIR / f"{pid}.bytes"
            if write_if_changed(ip, ("\n".join([str(cols)] + sheet_profiles[pid])).encode()):
                written.append(ip)
            write_meta(ip, "text")
        print(f"wrote {len(written)} files; wheel code icons replaced: {len(wheel)} ({', '.join(sorted(wheel))})")
        missing = sorted(set(icon_png) - set(wheel) - {p.stem for p in INV_DIR.glob('*.bytes')})
        if missing:
            print("icons rendered but with no embedded/inventory slot (kept only in the contact sheet):", ", ".join(missing))
    contact_sheet(chars, icons, sheets, args.contact)
    print(f"contact sheet: {args.contact}")
    print(f"done in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
