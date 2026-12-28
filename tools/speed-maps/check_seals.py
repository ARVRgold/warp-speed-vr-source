#!/usr/bin/env python3
"""Every installed map must match its own seal, and the list of maps must match the maps. The game refuses to load one that does not
(an edited gameplay.json that nobody sealed again kept BACKSTAGE from loading for a while). Reads only; exit 1 with the broken ones.
Cure: python3 /home/you/ashfall/tools/mapforge/forge_install.py on the installed folder seals it again."""
import hashlib, json, os, sys
MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/StreamingAssets/PlayableR23/Maps")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""): h.update(part)
    return h.hexdigest()
bad, n = [], 0
for row in json.load(open(os.path.join(MAPS, "forge-index.json")))["maps"]:
    folder = os.path.join(MAPS, os.path.basename(row["folder"])); n += 1
    if not os.path.isfile(os.path.join(folder, "map.json")): bad.append(row["id"] + ": listed but not there"); continue
    if sha(os.path.join(folder, "map.json")) != row["manifestSha256"]: bad.append(row["id"] + ": map.json is not the one in forge-index.json")
    forge = json.load(open(os.path.join(folder, "map.json"))).get("forge") or {}
    for key, name in (("geometrySha256", "geometry.bytes"), ("environmentSha256", "environment.json"), ("gameplaySha256", "gameplay.json")):
        if forge.get(key) and sha(os.path.join(folder, name)) != forge[key]: bad.append("%s: %s does not match its seal" % (row["id"], name))
print("map seals: %d maps, %d broken" % (n, len(bad))); [print("  " + b) for b in bad]
sys.exit(1 if bad else 0)
