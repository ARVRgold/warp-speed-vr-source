#!/usr/bin/env python3
"""Runs an untouched builder (build_hull.py, build_relay.py) in a folder of its own and lets a coat in at two places:
  coat(G)       after the scene is assembled, checked and tidied, before the light is baked (add things to look at, new inks, more lamps)
  trim(G, out)  after the builder has trimmed its textures
Without a coat the result is the installed map again (--proof). Nothing here installs; coatkit_b.install does that."""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); LANE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps")


def run(slug, script, coat=None, trim=None, stage=None, subs=()):
    """Executes the builder as its own main program, line numbers unchanged. Returns its namespace."""
    path = os.path.join(HERE, "build_%s.py" % slug); src = open(path).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1 or old.count("\n") != new.count("\n"):
            raise SystemExit("build_%s.py changed: %d x %r" % (slug, src.count(old), old[:70]))
        src = src.replace(old, new)
    stage = stage or slug
    sub('STAGE = os.path.join(HERE, "build", SLUG)', 'STAGE = os.path.join(HERE, "build", "%s")' % stage)
    sub('EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG)', 'EVIDENCE = os.path.expanduser("~/ashfall/campaign/speed/v030/maps/" + SLUG + "/%s")' % ("proof" if coat is None else "look"))
    sub("os.path.join(HERE, os.path.basename(__file__))", "COAT_SCRIPT")
    sub("check_markers(solid_bvh); tidy()\n", "check_markers(solid_bvh); tidy(); COAT(globals())\n"); sub("grid_bounds(out); trim_textures(out)\n", "grid_bounds(out); trim_textures(out); TRIM(globals(), out)\n")
    for a, b in subs:
        sub(a, b)
    G = {"__name__": "__main__", "__file__": path, "COAT_SCRIPT": os.path.abspath(script), "COAT": coat or (lambda G: None), "TRIM": trim or (lambda G, out: None)}
    exec(compile(src, path, "exec"), G)
    return G


def digest(folder):
    return {f: hashlib.sha256(open(os.path.join(folder, f), "rb").read()).hexdigest()[:12] for f in sorted(os.listdir(folder)) if not f.endswith(".meta") and os.path.isfile(os.path.join(folder, f))}


def same_files(a, b):
    A, B = digest(a), digest(b); ok = True
    for f in sorted(set(A) | set(B)):
        if A.get(f) != B.get(f):
            ok = False; print("  differs: %-46s %s %s" % (f, A.get(f), B.get(f)))
    print("files: %d of %d byte for byte the same" % (sum(A.get(f) == B.get(f) for f in A), len(A))); return ok


def size_of(meshes):
    """What the additions cost in the builder's own sums: (triangles, bytes)."""
    return sum(m.nt for m in meshes), sum(72 * m.nv + 12 * m.nt for m in meshes)


def shrink(out, files, size):
    from PIL import Image
    for f in files:
        p = os.path.join(out, f); im = Image.open(p)
        if im.width > size:
            im.convert("RGB").resize((size, int(size * im.height / im.width)), Image.LANCZOS).save(p, **({"quality": 92} if f.endswith(".jpg") else {}))


def textures_mb(out):
    from PIL import Image
    return sum(int(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.3333 for f in os.listdir(out) if f.endswith((".png", ".jpg")) and f != "preview.jpg") / 1048576


if __name__ == "__main__":                                                   # coatbase_b.py <slug>: the proof build, compared with the backup of the installed map
    slug = sys.argv[1]; sys.argv = [sys.argv[0], "--no-preview"]; run(slug, __file__, stage=slug + "-proof")
    old = sorted(f for f in os.listdir(os.path.join(LANE, slug, "backup")) if f.startswith("forge-%s." % slug))[0]; same_files(os.path.join(LANE, slug, "backup", old), os.path.join(HERE, "build", slug + "-proof", "forge-" + slug))
