#!/usr/bin/env python3
"""A worse internet line for multiplayer tests: takes the game's packets, holds them back, mixes them up, loses some.

  tools/bad-line.py <delay ms each way>,<jitter ms>,<percent lost> [from ip:port] [to ip:port]
tools/encore-mp.sh starts it itself with ENCORE_MP_LINE=45,10,1 (guests then join 127.0.0.2 instead of 127.0.0.1, and tools/bad-line-host.c keeps the host to 127.0.0.1, so that the port is free here). Only for this computer's own addresses.
With BAD_LINE_FIRST=1 the very first answer of the host to each guest is lost, and nothing else: the case Unity Transport 6.6.0 gets wrong (0.5.5, UnityTransportAdapter.KnockAgain).
45,10,1 is an ordinary connection across the country over a relay; 90,30,3 is a bad evening.
"""
import os, sys, socket, selectors, time, heapq, random, signal
delay, jitter, lost = (float(x) for x in sys.argv[1].split(',')); at = lambda s: (s.rsplit(':', 1)[0], int(s.rsplit(':', 1)[1]))
here = at(sys.argv[2] if len(sys.argv) > 2 else '127.0.0.2:24760'); there = at(sys.argv[3] if len(sys.argv) > 3 else '127.0.0.1:24760'); assert here[0].startswith('127.') and there[0].startswith('127.')
rng = random.Random(52); sel = selectors.DefaultSelector(); door = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); door.bind(here); door.setblocking(False); sel.register(door, selectors.EVENT_READ, None)
first = os.environ.get('BAD_LINE_FIRST') == '1'; answered = set(); guests, queue, n, stats = {}, [], 0, dict(passed=0, lost=0, bytes=0); print('line open', here, '->', there, 'delay %g +- %g ms each way, %g %% lost' % (delay, jitter, lost), flush=True)
def stop(*_): print('line closed', stats, 'guests', len(guests), flush=True); sys.exit(0)
signal.signal(signal.SIGTERM, stop); signal.signal(signal.SIGINT, stop); said = time.time()
while True:
    now = time.perf_counter()
    while queue and queue[0][0] <= now:
        _, _, sock, to, data = heapq.heappop(queue)
        try: sock.sendto(data, to)
        except OSError: pass
    wait = max(0, min(.2, queue[0][0] - now)) if queue else .2
    for key, _ in sel.select(wait):
        for _ in range(64):
            try: data, who = key.fileobj.recvfrom(65535)
            except (BlockingIOError, ConnectionRefusedError): break
            if key.data is None: # from a guest
                if who not in guests: s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(('127.0.0.1', 0)); s.setblocking(False); guests[who] = s; sel.register(s, selectors.EVENT_READ, who)
                out, to = guests[who], there
            else: out, to = door, key.data
            if first and key.data is not None and key.data not in answered: answered.add(key.data); stats['lost'] += 1; continue
            if rng.random() * 100 < lost: stats['lost'] += 1; continue
            stats['passed'] += 1; stats['bytes'] += len(data); n += 1; heapq.heappush(queue, (time.perf_counter() + max(0, delay + rng.uniform(-jitter, jitter)) / 1000, n, out, to, data))
    if time.time() - said > 30: said = time.time(); print(time.strftime('%H:%M:%S'), stats, flush=True)
