#!/usr/bin/env python3
"""The game's wordmark, stacked and large, for the end card. Prints into deliverables/trailer-055/art only; the game's own files stay as they are."""
import os, sys
import numpy as np
from pathlib import Path
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT + "/tools/speed-branding")
import build_branding as b
OUT = ROOT + "/deliverables/trailer-055/art/logo-stack.png"
W, H = 2240, 860
b.save_rgba(b.wordmark(W, H, seed="store-stack", cap_frac=.33, line_gap=.12, shift=.0, lines=("WARP", "SPEED VR"), streak_scale=0), Path(OUT))
a = np.array(Image.open(OUT))
# the speed streaks belong to a word on one line: beside a stack they are loose crumbs
a[:int(H * .5), :int(W * .215)] = 0
im = Image.fromarray(a)
im.crop(im.getbbox()).save(OUT)
