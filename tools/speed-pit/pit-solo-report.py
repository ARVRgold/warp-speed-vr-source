#!/usr/bin/env python3
"""Reads the logs of tools/speed-pit/pit-solo.sh and writes rooms.txt."""
import glob, json, os, re, sys
folder, floors = sys.argv[1], sys.argv[2:]; out = []; bad = 0
def say(s): out.append(s); print(s)
CODE = os.path.dirname(os.path.abspath(__file__)) + '/../../Assets/Ashfall/Integration/Playable/'
CARDS = set(re.findall(r'"([a-z]+)\|[^"|]+\|', open(CODE + 'UI/V040VrUI.PitWanted.cs').read())) | set(re.findall(r'"(\w+)"', re.search(r'> parts = [^{]*\{([^}]*)\}', open(CODE + 'Speed/Pit/PitCareer.cs').read()).group(1)))
for n, floor in enumerate(floors, 1):
    path = f'{folder}/{n}/solo.jsonl'; say(f'== {floor}')
    if not os.path.exists(path): say('  no log'); bad += 1; continue
    rows = [json.loads(l) for l in open(path, errors='replace') if l.startswith('{')]; total = [0, 0, 0]; costs = []; guns = [0, 0]
    for r in rows:
        k, d = r['kind'], r['detail']
        if k == 'pit-room':
            room, sec, cost, falls, how, bag, by = (d.split('|') + [''] * 7)[:7]; total = [total[0] + float(sec), total[1] + float(cost), total[2] + int(falls)]
            say(f"  {room:<22}{sec:>5} s {cost:>5} health {falls:>2} falls  {'' if how == 'ok' else how + ' '}[{bag}]  {by}")
        elif k == 'pit-wave': wave, sec, cost, falls, beaten, bag, worn = (d.split('|') + [''] * 7)[:7]; say(f"  {wave:<26}{sec:>4} s {cost:>5} health {falls:>2} falls {beaten:>3} beaten  [{bag}]  {worn}")
        elif k == 'pit-dealt': f = d.split('|'); guns[0] += float(f[1]); guns[1] += float(f[2]); say(f"      {'guns ' + str(round(100 * float(f[1]) / max(1, float(f[2])))) + ' %' if float(f[2]) > 0 else 'nothing hurt':<12} {f[3]}  ({f[4]})")
        elif k == 'pit-cost': costs.append(d)
        elif k == 'pit-party': say('  THE EVENING: ' + d)
        elif k in ('pit-stuck', 'pit-skip', 'pit-floor', 'exception', 'pit-home'): say(f'    {k}: {d[:420]}')
    for c in sorted(costs, key=lambda c: -int(c.split('|')[1].split()[0]))[:5]: say('    costs most: ' + c.replace('|', ': '))
    if guns[1] > 0: say(f"    of the damage: {100 * guns[0] / guns[1]:.0f} % with guns, {100 - 100 * guns[0] / guns[1]:.0f} % swung, thrown or punched")
    for save in glob.glob(f'{folder}/{n}/solo-home/unity3d/*/*/progress/profile.json'):   # whoever is in the book of foes has a card (a mine or a lamp is nobody)
        met = json.load(open(save)).get('pit_foes') or json.load(open(save)).get('career', {}).get('pit_foes') or {}; odd = sorted(k for k in met if k not in CARDS)
        if odd: say(f'    counted as foes, but nobody: {odd}'); bad += 1
    last = [r for r in rows if r['kind'] == 'summary']; fails = last[-1]['failedChecks'] if last else ['no summary']; bad += bool(fails)
    log = f'{folder}/{n}/solo.player.log'; threw = {}
    for l in open(log, errors='replace') if os.path.exists(log) else []:
        if 'Exception' in l and not l.startswith('  at') and 'UnityOpenXR' not in l and 'ExtractStringFromExceptionInternal' not in l: threw[l.strip()[:180]] = threw.get(l.strip()[:180], 0) + 1
    for l, c in sorted(threw.items(), key=lambda x: -x[1])[:4]: say(f'    {c} x {l}'); bad += 1
    say(f"  {'PASS' if not fails else 'FAIL ' + ', '.join(fails)}: {total[0] / 60:.1f} min, {total[1]:.0f} health, {total[2]} falls, {rows[-1]['elapsed']:.0f} real seconds")
open(f'{folder}/rooms.txt', 'w').write('\n'.join(out) + '\n'); sys.exit(bool(bad))
