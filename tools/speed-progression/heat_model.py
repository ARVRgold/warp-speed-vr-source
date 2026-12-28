#!/usr/bin/env python3
"""HEAT and WARP tuning model (spec section 3). Plays weak, average and strong players through a race and a bot match
and reports how often WARP is earned and how long each HEAT step lasts.

Race event rates start from the 0.2.7 track (47 rings and 14 hazard sites a lap) and the ENCORE smoke races of
Dec 21, 2026. Kill rates are the ones in Pacing.cs. Everything marked "guess" is a guess until the headset test.
Standard library only; fixed seeds."""
import random, statistics as st

GAIN = dict(ring=2, gold=10, hit=8, near=7, dodge=5,                       # race points
            damage=18, kill=12, speedkill=18, pad=5)                       # combat points (damage: per 100 dealt)
RATE = dict(groove=3, draft=3, skim=3, road=5)                             # points per second
DRAIN = dict(fast=1.0, mid=1.5, slow=2.0)   # per second: above 30 m/s, 12 to 30, below 12
HOLD = 3.0                                  # seconds without drain after any gain
FULL, WARP_SECONDS = 100, 4.0
HIT_COST = dict(race=10, fight=0)           # a bot match hit already costs health
DEATH_KEEPS = .5                            # you come back with half your HEAT

# race: per-lap counts and shares of time. groove share applies from lap 2 (guess). near = share of 14 hazard sites passed close (guess).
RACE = {
 'weak':    dict(lap=135, ring=40, gold=1, hit=1,  near=.20, dodge=1, taken=3.0, draft=.05, groove=.08, slow=.06, mid=.20),
 'average': dict(lap=125, ring=47, gold=3, hit=3,  near=.40, dodge=2, taken=2.0, draft=.08, groove=.20, slow=.02, mid=.10),
 'strong':  dict(lap=112, ring=47, gold=5, hit=5,  near=.60, dodge=3, taken=1.0, draft=.12, groove=.35, slow=.00, mid=.04),
}
# combat: per-minute counts and shares of time (all shares are guesses).
FIGHT = {
 'weak':    dict(damage=1.1, kill=.4, speed=.0, pad=2.0, taken=2.5, death=.9, road=.04, skim=.03, slow=.45, mid=.35),
 'average': dict(damage=1.8, kill=1.0, speed=.25, pad=4.0, taken=2.0, death=.6, road=.10, skim=.08, slow=.25, mid=.40),
 'strong':  dict(damage=2.6, kill=1.75, speed=.36, pad=6.0, taken=1.5, death=.35, road=.18, skim=.15, slow=.10, mid=.35),
}

def run(seconds, rates, shares, slow, mid, rng, death=0.0, hit=0):
    """rates(t) -> {event: per second}; shares(t) -> {rate name: share of time}."""
    dt, heat, hold, warp, warps, t = .1, 0., 0., 0., [], 0.
    steps = [0.] * 5
    while t < seconds:
        steps[4 if heat >= FULL else int(heat // 25)] += dt
        if warp > 0:
            warp -= dt
        else:
            got = sum(GAIN[k] for k, r in rates(t).items() if k in GAIN and rng.random() < r * dt)
            got += sum(RATE[k] * dt for k, s in shares(t).items() if rng.random() < s)
            if got: heat += got; hold = HOLD
            elif hold > 0: hold -= dt
            else:
                x = rng.random()
                heat -= dt * (DRAIN['slow'] if x < slow else DRAIN['mid'] if x < slow + mid else DRAIN['fast'])
            if rng.random() < rates(t).get('taken', 0) * dt: heat -= hit
            if rng.random() < death * dt: heat *= DEATH_KEEPS
            heat = max(0, heat)
            if heat >= FULL: heat, warp = 0, WARP_SECONDS; warps.append(t)
        t += dt
    return warps, [s / seconds for s in steps]

def race(p, rng):
    L = p['lap']
    rates = {'ring': p['ring']/L, 'gold': p['gold']/L, 'hit': p['hit']/L, 'near': 14*p['near']/L, 'dodge': p['dodge']/L, 'taken': p['taken']/L}
    return run(3*L, lambda t: rates, lambda t: {'draft': p['draft'], 'groove': p['groove'] if t > L else 0}, p['slow'], p['mid'], rng, hit=HIT_COST['race'])

def fight(p, rng):
    rates = {'damage': p['damage']/60, 'kill': (p['kill']-p['speed'])/60, 'speedkill': p['speed']/60, 'pad': p['pad']/60, 'taken': p['taken']/60}
    return run(480, lambda t: rates, lambda t: {'road': p['road'], 'skim': p['skim']}, p['slow'], p['mid'], rng, p['death']/60, HIT_COST['fight'])

for title, table, play in (('RACE, 3 laps', RACE, race), ('BOT MATCH, 8 minutes', FIGHT, fight)):
    print(title)
    for who, p in table.items():
        rng = random.Random(7); out = [play(p, rng) for _ in range(400)]
        n = [len(w) for w, _ in out]; first = [w[0] for w, _ in out if w]
        line = f"  {who:8} WARPs per event: mean {st.mean(n):.1f}, middle 80% {sorted(n)[40]} to {sorted(n)[359]}"
        line += f"; none in {100*sum(x == 0 for x in n)/len(n):.0f}%; first at {st.median(first):.0f} s" if first else "; never"
        if table is RACE:
            by = [st.mean(sum(1 for x in w if int(x // p['lap']) == k) for w, _ in out) for k in range(3)]
            line += "; by lap " + " / ".join(f"{b:.1f}" for b in by)
        print(line); print("           time at HEAT 0/1/2/3: " + " / ".join(f"{100*st.mean(s[k] for _, s in out):.0f}%" for k in range(4)))
