#!/usr/bin/env python3
"""How smoothly the others moved on every machine's screen, from the test players' logs (R52NetBot.Smooth.cs).   tools/smooth-check.py <run folder> [...]
A hop is how far somebody lands beside the place where they would be had they kept their speed since the frame before (60 frames a second). Under 1 cm nobody sees; over 6 cm it twitches."""
import sys, json, re, pathlib
for d in map(pathlib.Path, sys.argv[1:]):
    print(d.name)
    for f in sorted(d.glob('*.jsonl')):
        last, apart = {}, ''
        for line in open(f, errors='replace'):
            if '"kind":"smooth"' in line: t = json.loads(line)['detail']; last[t.split()[0]] = dict(re.findall(r'(\w+)=([\d.]+)', t))
            if '"kind":"smooth-apart"' in line: apart = json.loads(line)['detail']
        if apart: print('  %-7s %s' % (f.stem, apart))
        for kind, v in last.items(): print('  %-7s sees %-7s %6s frames in motion, hop: usual %5.1f cm, 95 of 100 under %5.1f cm, 99 of 100 under %5.1f cm, worst %6.1f cm; over 6 cm in %4.1f %%; sudden moves %s' % (f.stem, kind, v['moving'], *(100 * float(v[k]) for k in ('p50', 'p95', 'p99', 'worst', 'over6cm')), v['jumps']))
