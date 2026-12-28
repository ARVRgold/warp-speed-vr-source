#!/usr/bin/env python3
"""Reads the logs of tools/encore-mp.sh --routine room (R40NetBot.Room.cs): every player's own checks, and that they tell the same story."""
import glob, json, os, sys
out = sys.argv[1]; bad = 0; races = {}
for path in sorted(glob.glob(out + '/*.jsonl')):
    who = os.path.basename(path)[:-6]
    if '.perf' in who: continue
    rows = []
    for line in open(path, errors='replace'):
        try: rows.append(json.loads(line))
        except ValueError: pass
    for r in rows:
        if r.get('kind', '').startswith('room-') or r.get('kind') in ('exception', 'club-picture'): print(who, r['kind'], str(r.get('detail', ''))[:300])
        if r.get('kind') == 'exception': bad += 1
    races[who] = [r['detail'].split(' racing=')[0] for r in rows if r.get('kind') == 'room-race']
    end = [r for r in rows if r.get('kind') == 'summary']
    if not end: print(who, 'NO SUMMARY'); bad += 1; continue
    ok = next((v for k, v in end[-1].items() if k.startswith('pass')), []); no = next((v for k, v in end[-1].items() if k.startswith('fail')), [])
    print(who, 'PASS' if not no else 'FAIL', 'passed:', ok, 'failed:', no); bad += bool(no)
# The long race: what everybody sees of the others against what the others say of themselves, on the race's own clock.
own, seen = {}, []
for path in sorted(glob.glob(out + '/*.jsonl')):
    who = os.path.basename(path)[:-6]
    for line in open(path, errors='replace'):
        try: d = str(json.loads(line).get('detail', ''))
        except ValueError: continue
        kv = dict(x.split('=', 1) for x in d.split() if '=' in x)
        if d.startswith('ENCORE-MP t='): own.setdefault(kv['slot'], []).append((float(kv['t']), float(kv['progress'])))
        elif d.startswith('ENCORE-MP-PEERS'): seen += [(who, float(kv['t'])) + tuple(x.split(':')[:2]) for x in kv.get('peers', '').split(',') if ':na' not in x and x]
pairs = {}
for who, t, slot, prog in seen:
    row = own.get(slot, []);
    for (t0, p0), (t1, p1) in zip(row[:-1], row[1:]):
        if t0 <= t <= t1 and t1 - t0 < 3: pairs.setdefault((who, slot), []).append((t, abs(float(prog) - (p0 + (p1 - p0) * (t - t0) / max(1e-6, t1 - t0)))))
for (who, slot), v in sorted(pairs.items()):
    d = sorted(x for _, x in v); print('%s sees slot %s: %d readings over %.0f s, off by %.1f m in the middle, %.1f m at most' % (who, slot, len(d), v[-1][0] - v[0][0], d[len(d) // 2], d[-1])); bad += len(d) < 40 or d[len(d) // 2] > 15
for slot, row in sorted(own.items()): print('slot %s flew %.0f m in the long race' % (slot, row[-1][1] - row[0][1]))
if len(pairs) < len(own) * (len(own) - 1): print('somebody was not seen:', sorted(pairs)); bad += 1
same = len({tuple(v) for v in races.values()}) == 1 and all(races.values()); print('same races for everybody:', same, races); bad += not same
for path in glob.glob(out + '/*.player.log'):
    for line in open(path, errors='replace'):
        if 'Exception' in line and not any(q in line for q in ('ASHFALL NETBOT', 'UnityOpenXR', 'ExtractStringFromException')): print(os.path.basename(path), line.strip()[:200]); bad += 1
print('ROOM MP', 'PASS' if not bad else 'FAIL (%d)' % bad); sys.exit(1 if bad else 0)
