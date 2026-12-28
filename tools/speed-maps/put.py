#!/usr/bin/env python3
"""put.py <slug> <preview picture.png>: installs the build that was looked at (build/<slug>/forge-<slug>) without building again.
Run under the track lock. Refuses when the build has lost anything of the old map (coatkit.only_added)."""
import json
import os
import sys

from PIL import Image

import coatkit as ck

slug, pic = sys.argv[1:3]; out = os.path.join(ck.HERE, "build", slug, "forge-" + slug); old = sorted(d for d in os.listdir(os.path.join(ck.LANE, slug, "backup")) if d.startswith("forge-" + slug + "."))[0]
used = open(os.path.join(out, "map.json")).read() + open(os.path.join(out, "environment.json")).read()
stale = [f for f in os.listdir(out) if f.endswith((".png", ".jpg")) and f not in used and f != "preview.jpg"]
assert not stale, "files nobody uses: %s" % stale
assert ck.only_added(os.path.join(ck.LANE, slug, "backup", old), out), "the old map is not whole"
Image.open(pic).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=88)
ck.install(out, slug)
