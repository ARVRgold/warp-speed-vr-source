#!/usr/bin/env python3
"""Lays the logs of several copies of the game over each other: did everybody see the same crawl? Usage: pit-mp-check.py <folder>"""
import bisect, datetime, glob, json, math, os, sys
folder = sys.argv[1]; out = []
def say(s): out.append(s); print(s)
def when(s): return datetime.datetime.fromisoformat(s[:26].rstrip('Z') + '+00:00').timestamp()
def look(d):
    w = d.split(); r = {'floor': w[0], 'at': int(w[1]), 'room': int(w[2]), 'on': w[3] == '1', 'bodies': {}, 'foes': {}}; part = None; i = 4
    while i < len(w):
        if w[i] in ('bodies', 'foes'): part = w[i]
        elif w[i] in ('items', 'kbps'): r[w[i]] = float(w[i + 1]); i += 1
        elif part == 'bodies': a = w[i].split(':'); r['bodies'][int(a[0])] = (int(a[1]) / 10, int(a[2]) / 10, int(a[3]), a[4] == '1')
        elif part == 'foes': a = w[i].split(':'); r['foes'][int(a[0])] = (a[1], int(a[2]) / 10, int(a[3]) / 10, int(a[4]))
        i += 1
    return r
logs = {}
for f in sorted(glob.glob(os.path.join(folder, '*.jsonl'))):
    if '.perf' in f: continue
    rows = [json.loads(l) for l in open(f, errors='replace') if l.startswith('{')]; logs[os.path.basename(f)[:-6]] = rows
bad = 0
for name, rows in logs.items():
    last = rows[-1] if rows else {}; summary = [r for r in rows if r['kind'] == 'summary']; fails = summary[-1].get('failedChecks') if summary else ['no summary']; sums = [r['detail'] for r in rows if r['kind'] == 'pit-sum']
    say(f"{'PASS' if summary and not fails else 'FAIL'} {name}: {', '.join(fails or []) or 'all its own checks'} | {sums[-1] if sums else last.get('kind')}"); bad += bool(fails) or not summary
    for r in rows:
        if r['kind'] in ('exception', 'pit-home', 'pit-leaves', 'pit-bad-words'): say(f"   {name} {r['elapsed']:.0f}s {r['kind']} {r['detail'][:300]}")
if 'host' in logs:
    host = [(when(r['utc']), look(r['detail'])) for r in logs['host'] if r['kind'] == 'pit-look']; times = [t for t, _ in host]
    for name, rows in logs.items():
        if name == 'host': continue
        n = same = 0; far = []; miss = extra = 0; hp = []; walk = []; late = 0
        for r in rows:
            if r['kind'] != 'pit-look': continue
            t, g = when(r['utc']), look(r['detail']); i = bisect.bisect(times, t)
            if i == 0 or i >= len(times) or times[i] - times[i - 1] > 1.6: continue   # between two looks of the host, about a second apart
            a, b = host[i - 1][1], host[i][1]; u = (t - times[i - 1]) / (times[i] - times[i - 1]); n += 1
            if (g['floor'], g['room']) in ((a['floor'], a['room']), (b['floor'], b['room'])): same += 1
            else: late += 1; continue
            if (a['floor'], a['room']) != (b['floor'], b['room']): continue
            for k in set(a['foes']) & set(b['foes']):   # there before and after: the guest must see it too
                if k not in g['foes']: miss += 1; continue
                p, q, m = a['foes'][k], b['foes'][k], g['foes'][k]; far.append(math.dist([p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u], m[1:3])); hp.append(max(0, min(p[3], q[3]) - m[3], m[3] - max(p[3], q[3])))
            extra += len(set(g['foes']) - set(a['foes']) - set(b['foes']))
            for k in set(a['bodies']) & set(b['bodies']) & set(g['bodies']): p, q = a['bodies'][k], b['bodies'][k]; walk.append(math.dist([p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u], g['bodies'][k][:2]))
        def mid(x, p=.5): x = sorted(x); return x[min(len(x) - 1, int(len(x) * p))] if x else 0
        ok = n > 5 and same / max(1, n) > .93 and miss + extra < .08 * max(20, len(far)) and mid(far) < .8 and mid(walk) < .8; bad += not ok
        say(f"{'PASS' if ok else 'FAIL'} {name} against the host: {n} moments, {same} in the same room, foes seen by both {len(far)}, only by the host {miss}, only by the guest {extra}; foe places apart median {mid(far):.2f} m, 95 % {mid(far, .95):.2f} m (against a straight line between two looks of the host); health apart 95 % {mid(hp, .95)}; friends apart median {mid(walk):.2f} m, 95 % {mid(walk, .95):.2f} m")
    rate = [h.get('kbps', 0) for _, h in host]; say(f"host sends {max(rate) if rate else 0:.0f} kbit/s at most on average over the floor")
    beats = [(r['elapsed'], r['detail']) for r in logs['host'] if r['kind'] in ('pit-beat', 'pit-down', 'pit-up')]; say('host: ' + '; '.join(f"{t:.0f}s {d}" for t, d in beats)[:1800])
for f in sorted(glob.glob(os.path.join(folder, '*.player.log'))):   # with friends, too, guns must come off the floor and hurt (Dec 24, 2026: the match rules refused every one)
    name = os.path.basename(f)[:-11]; left = {}
    for l in open(f, errors='replace'):
        if l.startswith('PIT WALKER gives up on gun:'): k = l.split()[5]; left[k] = left.get(k, 0) + 1
    dealt = [r['detail'].split('|') for r in logs.get(name, []) if r['kind'] == 'pit-dealt']; guns = sum(float(d[1]) for d in dealt); every = sum(float(d[2]) for d in dealt); fired = sum(1 for r in logs.get(name, []) if r['kind'] == 'local-shot'); wrong = bool(left or fired) and guns <= 0 and fired < 20; bad += wrong
    if dealt or left: say(f"{'FAIL' if wrong else 'PASS'} {name}: {100 * guns / max(1, every):.0f} % of {every:.0f} damage with guns, {fired} shots; guns not picked up: {left or 'none'}")
for f in glob.glob(os.path.join(folder, '*.player.log')):
    seen = {}
    for l in open(f, errors='replace'):
        if 'Exception' in l and 'at ' != l[:3] and 'UnityOpenXR' not in l and 'ExtractStringFromExceptionInternal' not in l: seen[l.strip()[:200]] = seen.get(l.strip()[:200], 0) + 1
    for l, c in sorted(seen.items(), key=lambda x: -x[1])[:5]: say(f"   {os.path.basename(f)}: {c} x {l}"); bad += 1
say('PASS' if not bad else f'FAIL {bad}'); open(os.path.join(folder, 'check.txt'), 'w').write('\n'.join(out) + '\n'); sys.exit(bool(bad))
