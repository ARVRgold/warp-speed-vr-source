#!/usr/bin/env python3
"""For a release out of a frozen copy: takes the foes, props, rooms and music of floors that are not finished yet out of the COPY (never out of the project).
  tools/speed-pit/only_floors.py /home/you/ashfall/speed-testcopy2 6      keeps everything up to foe.json floor 6 (floor 5 of the menu)"""
import json, os, re, shutil, sys
root, top = os.path.realpath(sys.argv[1]), int(sys.argv[2]); here = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
assert root != here and os.path.basename(root).startswith('speed-testcopy'), 'only in a test copy'
P = root + '/Assets/StreamingAssets/PlayableR23/Pit'; stage = open(root + '/Assets/Ashfall/Integration/Playable/Speed/Pit/PitStage.cs').read()
known = set(re.findall(r'"([a-z-]+)"', re.search(r'string\[\] All = \{([^}]*)\}', stage).group(1))) | {'after-party', 'take-it-back'}; gone = {}
def drop(kind, name):
    d = P + '/' + kind + '/' + name; shutil.rmtree(d); gone.setdefault(kind, []).append(name)
    if os.path.exists(d + '.meta'): os.remove(d + '.meta')
for kind in ('Foes', 'Props'):
    for n in sorted(os.listdir(P + '/' + kind)):
        f = P + '/' + kind + '/' + n + '/foe.json'
        if os.path.isfile(f) and (json.load(open(f)).get('floor') or 0) > top and (json.load(open(f)).get('floor') or 0) < 90: drop(kind, n)
for kind in ('Floors', 'Music'):
    for n in sorted(os.listdir(P + '/' + kind)):
        if os.path.isdir(P + '/' + kind + '/' + n) and n not in known: drop(kind, n)
i = json.load(open(P + '/index.json')); foes, props = set(gone.get('Foes', [])), set(gone.get('Props', []))
i['foes'] = [x for x in i['foes'] if x not in foes]; i['props'] = [x for x in i['props'] if x not in props]; i['floors'] = [x for x in i['floors'] if x in known]
for k in ('skins', 'only'): i[k] = {x: v for x, v in i[k].items() if x not in foes and x not in props}
os.remove(P + '/index.json'); open(P + '/index.json', 'w').write(json.dumps(i, separators=(',', ':')))   # a new file: the old one is a hard link to the project's
print({k: len(v) for k, v in gone.items()}, len(i['foes']), 'foes', len(i['props']), 'props', i['floors']); print(gone)
