#!/usr/bin/env python3
"""Lays the logs of several copies of the game over each other: did everybody see the same match?  match-mp-check.py <folder>
All copies run on one machine, so their UTC times are the same clock: what one copy shows of somebody is held against where that player's own copy had them
at that very moment. Moon: place on every machine, riders in the moon's own frame. Guns: throws, damage, board, what stays behind."""
import bisect, datetime, glob, json, math, os, re, sys
folder = sys.argv[1]; out = []; bad = 0
def say(s): out.append(s); print(s)
def verdict(ok, s):
    global bad; bad += not ok; say(('PASS ' if ok else 'FAIL ') + s)
def when(s): return datetime.datetime.fromisoformat(s[:26].rstrip('Z') + '+00:00').timestamp()
def vec(s): return tuple(float(x) for x in s.split(','))
def mid(x, p=.5): x = sorted(x); return x[min(len(x) - 1, int(len(x) * p))] if x else float('nan')
def lerp(a, b, u): return tuple(p + (q - p) * u for p, q in zip(a, b))

logs = {}
for f in sorted(glob.glob(os.path.join(folder, '*.jsonl'))):
    if '.perf' in f: continue
    rows = [json.loads(l) for l in open(f, errors='replace') if l.startswith('{') and l.rstrip().endswith('}')]; logs[os.path.basename(f)[:-6]] = rows
    for r in rows: r['t'] = when(r['utc'])
if 'host' not in logs: say('FAIL no host log'); sys.exit(1)

# ---- everybody's own checks
for name, rows in logs.items():
    s = [r for r in rows if r['kind'] == 'summary']; fails = s[-1].get('failedChecks') if s else ['no summary']; note = [r['detail'] for r in rows if r['kind'] == 'm-sum']
    verdict(bool(s) and not fails, f"{name}: {', '.join(fails or []) or 'all its own checks'} | {note[-1] if note else ''}")
    for r in rows:
        if r['kind'] == 'exception': say(f"   {name} {r['elapsed']:.0f}s {r['detail'][:300]}")

# ---- the eyes
class Eye: pass
def eye(r):
    e = Eye(); w = r['detail'].split(); e.t = r['t']; g = dict(zip(w[0:10:2], w[1:10:2])); e.stage = g['stage']; e.clock = float(g['clock']); e.host = float(g['host']); e.moon = None if g['moon'] == '-' else vec(g['moon']); e.rides = g['rides'] == '1'
    i = w.index('own'); e.own = w[i + 1]; e.me = vec(w[i + 2]); e.on = w[i + 4] == '1'; e.up = w[i + 6] == '1'; e.others = {}; e.frame = float(w[w.index('frame') + 1])
    for x in w[w.index('others') + 1:]: a, p = x.split('@'); e.others[a] = vec(p)
    return e
eyes = {n: [eye(r) for r in rows if r['kind'] == 'm-eye'] for n, rows in logs.items()}; eyes = {n: e for n, e in eyes.items() if len(e) > 20}; actor = {n: e[-1].own for n, e in eyes.items()}; who = {a: n for n, a in actor.items()}
def around(name, t, most=.25):
    """The two looks of that copy before and after t."""
    e = eyes[name]; k = times[name]; i = bisect.bisect(k, t)
    if i == 0 or i >= len(k) or k[i] - k[i - 1] > most: return None
    return e[i - 1], e[i], (t - k[i - 1]) / (k[i] - k[i - 1])
times = {n: [x.t for x in e] for n, e in eyes.items()}
def smooth(name, t):
    """No frame over 30 ms on that copy round then: in a stutter (this machine runs three games and more) the picture is as old as the frame."""
    k = bisect.bisect(times[name], t); return all(x.frame <= .03 for x in eyes[name][max(0, k - 3):k + 3])
begun = {n: [r['t'] for r in rows if r['kind'] == 'm-match'] for n, rows in logs.items()}

if any(x.moon for e in eyes.values() for x in e):
    for name in eyes:
        if name == 'host': continue
        for stage, label in (('W', 'warmup'), ('M', 'match'), ('R', 'results')):
            apart, clock, hosts, rough = [], [], [], []
            for x in eyes[name]:
                if x.stage != stage or not x.moon: continue
                a = around('host', x.t)
                if not a or a[0].stage != stage or a[1].stage != stage or not a[0].moon or math.dist(a[0].moon, a[1].moon) > 1.5: continue
                if stage == 'M' and (a[1].clock < a[0].clock or a[0].clock < .3): continue
                gap = math.dist(lerp(a[0].moon, a[1].moon, a[2]), x.moon)
                if not smooth(name, x.t) or not smooth('host', x.t): rough.append(gap); continue
                apart.append((gap, x.t)); clock.append(abs(a[0].clock + (a[1].clock - a[0].clock) * a[2] - x.clock)); hosts.append(abs(a[0].host + (a[1].host - a[0].host) * a[2] - x.host))
            if not apart: continue
            d = [p for p, _ in apart]; worst = max(apart); at = worst[1] - logs['host'][0]['t']
            over = sum(p > .15 for p in d); verdict(over <= len(d) // 1000 and max(d) < .25, f"moon {label}: {name} against the host, {len(d)} moments: median {mid(d):.3f}, 99 % {mid(d, .99):.3f}, most {worst[0]:.3f} m (at {at:.0f} s){f', over .15 m in {over} single frame(s)' if over else ''}; clocks apart median {mid(clock) * 1000:.0f} ms, most {max(clock) * 1000:.0f} ms, room clock most {max(hosts) * 1000:.0f} ms" + (f"; in {len(rough)} more moments of stutter most {max(rough):.3f} m" if rough else ''))
    for name, e in eyes.items():
        leaps = [math.dist(a.moon, b.moon) for a, b in zip(e, e[1:]) if a.moon and b.moon and b.stage == 'R' and a.stage in 'MR' and b.t - a.t < .5]
        if leaps: verdict(max(leaps) < 1, f"{name}: the moon goes on behind the results without a leap, longest step {max(leaps):.2f} m")
    # Riders: where the others see them, in the moon's own frame of each machine.
    for name in eyes:
        for other in eyes:
            if other == name: continue
            seen = {True: [], False: []}
            for x in eyes[name]:
                p = x.others.get(actor[other]); a = around(other, x.t)
                if x.stage != 'M' or not x.moon or not p or not a or not (a[0].on and a[1].on) or not a[0].moon or not a[1].moon: continue
                k = bisect.bisect(times[other], x.t); e = eyes[other]
                if not all(q.on for q in e[max(0, k - 6):k + 3]): continue   # steady on it for a while
                own = tuple(m - d for m, d in zip(lerp(a[0].me, a[1].me, a[2]), lerp(a[0].moon, a[1].moon, a[2]))); view = tuple(m - d for m, d in zip(p, x.moon)); seen[x.rides].append((view[1] - own[1], math.hypot(view[0] - own[0], view[2] - own[2]), x.t))
            for rides in (True, False):
                s = seen[rides]
                if len(s) < 10: continue
                h = [abs(v) for v, _, _ in s]; f = [v for _, v, _ in s]; ok = mid(h, .98) <= .10 and mid(f, .98) <= .35   # sideways: a walk of 2 to 3 m/s seen a tenth of a second late, as everywhere
                verdict(ok, f"{name} sees {other} on the moon while it {'rides' if rides else 'rests'}, {len(s)} moments: feet over the deck {min(v for v, _, _ in s):+.3f} to {max(v for v, _, _ in s):+.3f} m (98 % within {mid(h, .98):.3f}), sideways median {mid(f):.3f}, 98 % {mid(f, .98):.3f} m")
    for name, rows in logs.items():
        for r in rows:
            if r['kind'] in ('m-tour', 'm-ride', 'm-jump', 'm-under'): say(f"   {name} {r['kind']} {r['detail'][:230 if r['kind'] in ('m-tour', 'm-ride') else 900]}")
        off = [r['detail'] for r in rows if r['kind'] == 'm-ride' and r['detail'].startswith('off')]; net = []
        for d in off:
            m = re.search(r'life (\w+) spawn (-?\d+)>(-?\d+)', d)
            if m and m.group(1) == 'Alive' and m.group(2) != m.group(3): net.append(d)
        if off: verdict(not net, f"{name}: rides ended {len(off)}, by a new place from the net while alive {len(net)}")
# How far any friend is shown from where they are (whole match, everybody): the net's own delay.
for name in eyes:
    for other in eyes:
        if other == name: continue
        d = []
        for x in eyes[name]:
            p = x.others.get(actor[other]); a = around(other, x.t)
            if x.stage == 'M' and p and a and math.dist(a[0].me, a[1].me) < 2: d.append(math.dist(lerp(a[0].me, a[1].me, a[2]), p))
        if len(d) > 30: say(f"   {name} shows {other}: {len(d)} moments, apart median {mid(d):.3f}, 95 % {mid(d, .95):.3f} m")

# ---- shots at riders: what the shooter pulled, what the host gave for it
def shots():
    host = logs['host']; adm = [(r['t'], r['detail']) for r in host if r['kind'] == 'shot-admission']; table = {}
    for name, rows in logs.items():
        for r in rows:
            if r['kind'] != 'm-shot' or r['detail'].startswith('axe'): continue
            m = re.match(r'(\S+) at (\S+) (\S+) ', r['detail'])
            if m.group(1) in ('shirtgun', 'records'): continue
            by = f"shooter={actor.get(name)} "; near = [(abs(t - r['t']), d) for t, d in adm if -.05 < t - r['t'] < .6 and d.startswith(by)]; got = min(near)[1] if near else ''
            met = [d for t, d in adm if -.02 < t - r['t'] < .4 and d.startswith('contact') and by in d and ' applied=True' in d]; hit = [d for d in met if f"victim={m.group(2)} " in d]
            row = table.setdefault((name, m.group(3)), [0, 0, 0, 0]); row[0] += 1; row[1] += ' accepted=True' in got; row[2] += bool(hit); row[3] += bool(met) and not hit
    for (name, note), (n, a, h, o) in sorted(table.items()): verdict(h >= .7 * n and a >= .95 * n, f"shots of {name} at riders while the moon {note}: {n} pulled, {a} taken by the host, {h} hit the one aimed at, {o} somebody else")
shots()

# ---- throws, damage, board
throws = {n: {} for n in logs}
for n, rows in logs.items():
    for r in rows:
        if r['kind'] == 'm-fly': w = r['detail'].split(); throws[n].setdefault(w[0], {'kind': w[1], 'path': []})['path'].append((r['t'], vec(w[3]), vec(w[5])))
        if r['kind'] == 'm-land': w = r['detail'].split(); throws[n].setdefault(w[0], {'kind': w[1], 'path': []})['end'] = (r['t'], vec(w[3]), w[4])
# Over a worse line (tools/bad-line.py) the message that something hit can get lost: a guest then sees it fly on the same way for a moment, and may miss one that flew for a tenth of a second. The way itself must be right all the same.
worse = os.path.exists(os.path.join(sys.argv[1], 'line.txt'))
if throws['host']:
    ids = set(throws['host']); ends = {i: throws['host'][i].get('end') for i in ids}; hits = [i for i in ids if ends[i] and ends[i][2] == 'HIT']
    say(f"   host: {len(ids)} things thrown")
    def off_line(p, path):
        best = 9e9
        for (_, a, _), (_, b, _) in zip(path, path[1:]):
            d = tuple(q - s for q, s in zip(b, a)); L = sum(c * c for c in d); u = 0 if L < 1e-9 else max(0, min(1, sum((q - s) * c for q, s, c in zip(p, a, d)) / L)); best = min(best, math.dist(p, lerp(a, b, u)))
        return best
    for n in logs:
        if n == 'host' or not throws[n]: continue
        both = [i for i in ids if i in throws[n]]; end = [math.dist(ends[i][1], throws[n][i]['end'][1]) for i in both if ends[i] and 'end' in throws[n][i]]; same = sum(1 for i in both if ends[i] and 'end' in throws[n][i] and ends[i][2] == throws[n][i]['end'][2]); side, lag = [], []
        for i in both:
            hp = [(t, v, v) for t, _, v in throws['host'][i]['path']]
            if len(hp) < 3: continue
            if ends[i]: hp.append((ends[i][0], ends[i][1], ends[i][1]))
            if worse and math.dist(hp[0][1], hp[-1][1]) > .01: far = math.dist(hp[-2][1], hp[-1][1]) or 1; hp.append((hp[-1][0] + .3, *[lerp(hp[-2][1], hp[-1][1], 1 + 9 / far)] * 2))
            for t, _, v in throws[n][i]['path']:
                side.append(off_line(v, hp)); k = bisect.bisect([q[0] for q in hp], t)
                if 0 < k < len(hp): lag.append(math.dist(v, lerp(hp[k - 1][1], hp[k][1], (t - hp[k - 1][0]) / max(1e-6, hp[k][0] - hp[k - 1][0]))))
        start = min((r['t'] for r in logs[n] if r['kind'] == 'm-match'), default=0); due = [i for i in ids if throws['host'][i]['path'] and throws['host'][i]['path'][0][0] > start] or list(ids)
        ok = len([i for i in due if i in throws[n]]) >= (.8 if worse else .95) * len(due) and (not end or max(end) < .05) and same == len(end) and mid(side, .95) < (1.5 if worse else .35)  # a record that comes off a wall: the same, until the message about the wall is there
        verdict(ok, f"{n} saw {len(both)} of {len(ids)}; drawn beside the host's way median {mid(side):.2f}, 95 % {mid(side, .95):.2f} m; behind it at the same moment median {mid(lag):.2f} m")
def hurts(n):
    r = []
    for q in logs[n]:
        if q['kind'] == 'm-hurt': m = re.match(r'(\S+) ([\d.]+) left ([\d.]+) life (\w+) deaths (\d+)', q['detail']); r.append((q['t'], m.group(1), float(m.group(2)), m.group(4)))
    return r
if throws['host']:
    host = hurts('host'); pulls = [(r['t'], n, r['detail'].split()) for n, rows in logs.items() for r in rows if r['kind'] == 'm-shot']; board = {}
    for kind in ('shirtgun', 'records', 'axe'):
        mine = [p for p in pulls if p[2][0] == kind]; loss = []
        for i, (t, n, w) in enumerate(mine):
            nxt = min([p[0] for p in mine if p[0] > t and p[2][2] == w[2]] + [t + 1.6]); got = [h for h in host if h[1] == w[2] and t - .05 < h[0] < min(nxt, t + 1.6)]; got = [h for i, h in enumerate(got) if kind != 'axe' or i == 0 or h[0] - got[i - 1][0] < .45]; loss.append((n, w[2], [round(h[2], 1) for h in got]))  # the axe counts a second stroke after .5 s (Recovery)
        if mine and any(q['kind'] == 'night' for q in logs['host']):
            # Several shoot at the same monster: only what it lost can be counted, not by whom.
            hits = [h for h in host if any(h[1] == w[2] and 0 < h[0] - t < 1.2 for t, n, w in mine)]; say(f"   {kind} against monsters: {len(mine)} used by {sorted(set(p[1] for p in mine))}, {len(hits)} losses of the ones aimed at within 1.2 s: {sorted(round(h[2]) for h in hits)}")
        elif mine: once = sum(1 for l in loss if len(l[2]) == 1); none = sum(1 for l in loss if not l[2]); verdict(once >= .6 * len(mine) and once + none == len(mine), f"{kind}: {len(mine)} used, cost health once {once}, never {none}, more than once {len(mine) - once - none}; losses {sorted(set(x for l in loss for x in l[2]))}")
    for n in logs:
        if n == 'host': continue
        g = hurts(n); hs = {}; gs = {}
        for t, a, v, _ in host: hs[a] = hs.get(a, 0) + v
        for t, a, v, _ in g: gs[a] = gs.get(a, 0) + v
        night = any(r['kind'] == 'night-wave' for r in logs['host']); humans = sorted(a for a in set(hs) | set(gs) if a.startswith('botmove/')) if night else [a for a in actor.values()] or sorted(set(hs) | set(gs))  # players heal between two looks in a night, monsters do not
        verdict(all(abs(hs.get(a, 0) - gs.get(a, 0)) < (10 if worse else 1.5) for a in humans), f"{n} counts the same losses as the host: " + ', '.join(f"{who.get(a, a)} {hs.get(a, 0):.0f}/{gs.get(a, 0):.0f}" for a in humans))
# ---- guns on the floor: at the same places on every machine
places = {n: {} for n in logs}
for n, rows in logs.items():
    for r in rows:
        if r['kind'] == 'm-place': w = r['detail'].split(); places[n].setdefault(w[0], []).append([(q.split('@')[0], vec(q.split('@')[1])) for q in ' '.join(w[2:]).split(';') if '@' in q])
for gun, looks in places['host'].items():
    for n in logs:
        if n == 'host' or gun not in places[n]: continue
        a, b = looks[-1], list(places[n][gun][-1]); lost = []
        for kind, p in a:
            near = min((q for q in b if q[0] == kind), key=lambda q: math.dist(q[1], p), default=None)
            if near and math.dist(near[1], p) < .1: b.remove(near)
            else: lost.append(f"{kind}@{p[0]:.1f},{p[1]:.1f},{p[2]:.1f}" + (f" nearest {math.dist(near[1], p):.2f} m" if near else ''))
        verdict(not lost and not b, f"{n} sees the {len(a)} guns of these kinds that lie about ({gun} let go) where the host has them; missing or elsewhere {len(lost)} {lost[:4]}, too many {len(b)}")
# ---- the board: the same everywhere at the end of every match
def named(s):
    for a, n in who.items(): s = s.replace(a, n)
    return re.sub(r'actor-bot-|bot/', 'bot', s)
over = {n: [r['detail'] for r in rows if r['kind'] == 'm-over'] for n, rows in logs.items()}
for k, row in enumerate(over['host']):
    say(f"   end of match {named(row)[:300]}")
    for n in over:
        if n != 'host' and len(over[n]) and len(over[n]) >= len(over['host']) - k: j = k - len(over['host']) + len(over[n]); verdict(set(over[n][j].split()[1:]) == set(row.split()[1:]), f"{n} has the same board at the end of match {k + 1}" + ('' if set(over[n][j].split()[1:]) == set(row.split()[1:]) else ': ' + named(over[n][j])[:300]))
for n, rows in logs.items():
    for r in rows:
        if r['kind'] == 'm-left' and throws['host']:
            m = re.search(r'rows (\d+) drawn (\d+) stuck (\d+) heads (\d+) blind (\w+) ground (\d+)', r['detail']); clean = m and all(m.group(i) == '0' for i in (1, 2, 3, 4)) and m.group(5) == 'False'; first = r['detail'].startswith('start of match 1')
            verdict(clean, f"{n} {named(r['detail'])[:260]}")
        elif r['kind'] in ('m-give', 'm-took', 'm-place') : say(f"   {n} {r['elapsed']:.1f}s {r['kind']} {r['detail'][:200 if r['kind'] != 'm-place' else 24]}")
# ---- a gun let go of is gone (until the next life), a starter let go of in the last life is back in this one and stays
for n, rows in logs.items():
    own = [(r['t'], set(r['detail'].split(' ', 1)[-1].split(',')) - {''}) for r in rows if r['kind'] == 'm-own']
    if not own: continue
    births = [r['t'] for r in rows if r['kind'] == 'm-life' and r['detail'].startswith(actor[n] + ' ') and ' Alive ' in r['detail']]; ghosts, gone, given, refused, firsts = [], [], 0, 0, begun[n][0] if begun[n] else 0
    deaths = [r['t'] - .1 for r in rows if r['kind'] == 'm-life' and r['detail'].startswith(actor[n] + ' ') and ' Dead ' in r['detail']]  # the hands of the next life are filled at the death
    for r in rows:
        if r['kind'] != 'm-give': continue
        gun = r['detail'].split()[-1]; given += 1; end = min([b for b in births + begun[n] if b > r['t'] + .5] + [b for b in deaths if b > r['t'] - .1] or [9e12]); off = [t for t, o in own if r['t'] - .1 < t < min(end, r['t'] + 1.5) and gun not in o]; refused += not off; back = [t - r['t'] for t, o in own if off and off[0] < t < end - .3 and gun in o]
        if back: ghosts.append(f"{gun} after {back[0]:.1f} s")
        if r['detail'].startswith('spare'):
            life = [b for b in births if r['t'] < b < firsts + 200]
            if life: held = [o for t, o in own if life[0] + 3 < t < min([b for b in begun[n] if b > firsts + 1] + [life[0] + 60])]; gone = [1 for o in held if gun not in o]; now = [o for t, o in own if t < life[0] + 3][-1:]; (gone or not any(gun in o for o in now)) and ghosts.append(f"{gun} of the new life lost")
    fixes = sum('repaired local weapon custody' in l for l in open(os.path.join(folder, n + '.player.log'), errors='replace')); verdict(not ghosts and not fixes, f"{n} let go of {given} guns ({refused} refused by the game: in the air or no clear ground), back in the hand without being picked up: {ghosts or 'none'}; inventories repaired by force {fixes}")
# ---- clothes and wings
own = {}
for n, rows in logs.items():
    for r in rows:
        if r['kind'] == 'wear-own': w = r['detail'].split(); own[w[0]] = (n, w[1] if len(w) == 4 else '-', w[-1])
if any(r['kind'] == 'wear-glider' or r['kind'] == 'outfit-pick' for rows in logs.values() for r in rows):
    for n, rows in logs.items():
        last, card, wing, scenes = {}, {}, {}, {}
        for r in rows:
            w = r['detail'].split()
            if r['kind'] == 'wear-seen': last[w[0]] = w[2]; scenes.setdefault(w[0], {}).setdefault(w[1], w[2]); scenes[w[0]][w[1]] = w[2]; wing.setdefault(w[0], set()).add(w[-1])
            if r['kind'] == 'wear-card': card[w[0]] = w[1] if len(w) > 1 else ''
        for a, (m, style, glider) in own.items():
            if m != n and a in last: verdict(last[a] == style and card.get(a) == glider and wing[a] - {'-'} <= {glider}, f"{n} sees {m}: " + ', '.join(f'{k} {v}' for k, v in scenes[a].items()) + f"; card {card.get(a)}, wings drawn {sorted(wing[a] - {'-'}) or 'never open'}; worn {style}, {glider}")
for f in glob.glob(os.path.join(folder, '*.player.log')):
    seen = {}
    for l in open(f, errors='replace'):
        if 'Exception' in l and 'at ' != l[:3] and 'UnityOpenXR' not in l and 'ExtractStringFromExceptionInternal' not in l and 'ASHFALL NETBOT' not in l: seen[l.strip()[:200]] = seen.get(l.strip()[:200], 0) + 1
    for l, c in sorted(seen.items(), key=lambda x: -x[1])[:5]: say(f"   {os.path.basename(f)}: {c} x {l}"); bad += 1
say('PASS' if not bad else f'FAIL {bad}'); open(os.path.join(folder, 'check.txt'), 'w').write('\n'.join(out) + '\n'); sys.exit(bool(bad))
