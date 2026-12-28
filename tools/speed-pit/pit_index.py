#!/usr/bin/env python3
"""Writes Pit/index.json: which foes, props and floors are really there (there is no directory listing inside an Android app)."""
import json, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/StreamingAssets/PlayableR23/Pit')
def have(kind): d = os.path.join(P, kind); return sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if all(os.path.isfile(os.path.join(d, n, f)) for f in ('foe.bytes', 'skin.png', 'foe.json')))
floors = sorted(n for n in (os.listdir(P + '/Floors') if os.path.isdir(P + '/Floors') else []) if os.path.isfile(P + '/Floors/' + n + '/pit.json'))
def skins(i): return next(k for k in range(1, 9) if not os.path.isfile(os.path.join(P, 'Foes', i, 'skin_' + chr(97 + k) + '.png')))
def only(i): return json.load(open(os.path.join(P, 'Props', i, 'foe.json'))).get('floor')
foes, props = have('Foes'), have('Props')
# skins: how many paint jobs a foe has. only: props a floor loads by itself (0: every floor; none: only when the floor's script asks for it by name).
data = {'foes': foes, 'props': props, 'floors': floors, 'skins': {i: skins(i) for i in foes if skins(i) > 1}, 'only': {i: only(i) for i in props if only(i) is not None}}; text = json.dumps(data, separators=(',', ':'))
path = P + '/index.json'
if not os.path.isfile(path) or open(path).read() != text: open(path, 'w').write(text)
print(len(data['foes']), 'foes', len(data['props']), 'props', data['floors'])
