#!/usr/bin/env python3
"""Checker for ENCORE online harness runs (tools/encore-mp.sh): reads <role>.jsonl (NetBot log) and
<role>.player.log for every role (host, guest1, ...; or solo) in a run directory.

Multiplayer checks:
  peer-count               every expected member left logs
  no-exceptions            no exception in any NetBot log or Player.log
  roster-seed-match        same seed and roster (slot, human/bot, name, actor) everywhere; distinct own slots; one host
  racetime-sync            RaceTime agrees within --max-clock-diff (0.15 s) between members at the same UTC instant
  world-clock-sync         the course's world clock (hazards, music) agrees likewise
  peer-progress-advance    every member saw every other racer's progress advance (humans everywhere, bots on guests)
  events-sent-recv-no-echo each event a member sent was received exactly once by every other member and never by its
                           sender. Key = (kind, racer, target, id, acc): Hit claims (acc=0, from the shooter) and accepts
                           (acc=1, from the target's owner; host for bots) are counted separately
  results-board-agreement  identical finish order, slots and times on every results board; same DNF set
  all-finished-clean       every member's bot finished 3 laps with 0 respawns
Solo (--mode solo): no exceptions, telemetry, 3 laps, 0 respawns, blade swung or pedals stomped, rivals advanced.

Exit 0 when every check passes, 1 otherwise, 2 for usage errors.
"""
import argparse
import datetime
import json
import math
import os
import re
import sys

EXCEPTION_RE = re.compile(
    r"(?:[A-Za-z0-9_.]*Exception(?::|\b(?= in | at ))|Fatal Error|Segmentation fault|\bCRASH\b)")
# Lines that name exceptions without being one (NetBot summaries quote check names; Unity prints these at boot).
BENIGN_RE = re.compile(r"(?:ASHFALL NETBOT |ENCORE-MP|OpenXR|XRGeneralSettings|libopenxr|Oculus|"
                       r"Failed to load display subsystem|No active UnityEngine\.XR)")


def kv(text):
    out = {}
    for tok in text.strip().split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
    return out


def num(v, default=None):
    try:
        f = float(v)
        return f if math.isfinite(f) else default
    except (TypeError, ValueError):
        return default


def iso(s):
    if not s:
        return None
    try:
        s = s[:-1] + "+00:00" if s.endswith("Z") else s
        # .NET "o" format has 7 fractional digits; Python accepts at most 6.
        s = re.sub(r"(\.\d{6})\d+", r"\1", s)
        return datetime.datetime.fromisoformat(s).timestamp()
    except ValueError:
        return None


def load_peer(log_dir, role):
    peer = {"role": role, "roster": None, "samples": [], "peers": [], "events": [], "results": None,
            "summary": None, "exceptions": [], "notes": [], "untapped": False, "last_utc": None}
    jsonl = os.path.join(log_dir, role + ".jsonl")
    player = os.path.join(log_dir, role + ".player.log")

    def ingest(msg, utc):
        i = msg.find("ENCORE-MP")
        if i < 0:
            return
        msg = msg[i:].strip()
        head, _, rest = msg.partition(" ")
        d = kv(rest)
        if head == "ENCORE-MP":
            t, u = num(d.get("t")), num(d.get("utc"), utc)
            if t is None or u is None:
                return
            peer["samples"].append({"utc": u, "t": t, "slot": int(d.get("slot", -1)), "progress": num(d.get("progress"), 0.0),
                                    "clockUtc": num(d.get("clockUtc"), u), "maxDt": num(d.get("maxDt")),
                                    "lap": int(d.get("lap", 1)), "place": int(d.get("place", 0)), "clock": num(d.get("clock")),
                                    "racing": d.get("racing", "1") == "1"})
        elif head == "ENCORE-MP-ROSTER":
            slots = []
            for item in filter(None, d.get("slots", "").split(",")):
                p = item.split(":")
                if len(p) >= 3:
                    slots.append((int(p[0]), p[1], p[2], p[3] if len(p) > 3 else "-"))
            peer["roster"] = {"seed": d.get("seed"), "own": int(d.get("own", -1)), "host": d.get("isHost") == "1", "slots": slots}
        elif head == "ENCORE-MP-PEERS":
            obs = {}
            for item in filter(None, d.get("peers", "").split(",")):
                p = item.split(":")
                if len(p) >= 2 and num(p[1]) is not None:
                    obs[int(p[0])] = num(p[1])
            peer["peers"].append(obs)
        elif head == "ENCORE-MP-EVT":
            peer["events"].append({"dir": d.get("dir"), "key": (d.get("kind"), d.get("racer"), d.get("target"), d.get("id"), d.get("acc", "0")),
                                   "utc": utc})
        elif head == "ENCORE-MP-RESULTS":
            board = []
            for item in filter(None, d.get("board", "").split(",")):
                p = item.split(":")
                if len(p) >= 5:
                    board.append({"place": int(p[0]), "slot": int(p[1]), "name": p[2],
                                  "finish": None if p[3] == "DNF" else num(p[3]), "progress": num(p[4], 0.0)})
            peer["results"] = {k: d.get(k) for k in d if k != "board"}
            peer["results"]["board"] = board

    saw_jsonl = os.path.isfile(jsonl)
    if saw_jsonl:
        with open(jsonl, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f, 1):
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                kind, detail, utc = row.get("kind", ""), row.get("detail") or "", iso(row.get("utc"))
                if utc is not None:
                    peer["last_utc"] = utc
                if kind == "exception":
                    peer["exceptions"].append(f"{role}.jsonl:{n}: {detail.splitlines()[0] if detail else kind}")
                elif kind in ("encore-todo",):
                    peer["notes"].append(detail)
                elif kind == "encore-untapped":
                    peer["untapped"] = True
                elif kind == "summary":
                    peer["summary"] = row
                if "ENCORE-MP" in detail:
                    ingest(detail, utc)
    if os.path.isfile(player):
        with open(player, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f, 1):
                if not saw_jsonl and "ENCORE-MP" in line:
                    ingest(line, None)
                if EXCEPTION_RE.search(line) and not BENIGN_RE.search(line):
                    peer["exceptions"].append(f"{role}.player.log:{n}: {line.strip()[:200]}")
    if not saw_jsonl and not os.path.isfile(player):
        return None
    peer["samples"].sort(key=lambda s: s["utc"])
    return peer


def roles_in(log_dir):
    roles = set()
    for name in os.listdir(log_dir):
        if name.endswith(".perf.jsonl"):
            continue
        for suffix in (".jsonl", ".player.log"):
            if name.endswith(suffix):
                roles.add(name[: -len(suffix)])
    return sorted(roles, key=lambda r: ({"solo": 0, "host": 1}.get(r, 2), r))


def at(samples, utc, field, max_gap=2.5, key="utc"):
    """Linear interpolation of a sample field at a UTC instant; None outside the series or across a gap."""
    lo, hi = 0, len(samples) - 1
    if hi < 1 or utc < samples[0][key] or utc > samples[-1][key]:
        return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if samples[mid][key] <= utc:
            lo = mid
        else:
            hi = mid
    a, b = samples[lo], samples[hi]
    if a[field] is None or b[field] is None:
        return None
    span = b[key] - a[key]
    if span <= 0 or span > max_gap:
        return None
    return a[field] + (utc - a[key]) / span * (b[field] - a[field])


def sync(peers, field, tol, only_racing=True, key="utc"):
    """Pairwise |field_A - field_B| at the UTC instants of A's samples (B interpolated). key: the UTC the field was read at."""
    diffs = []
    for i, pa in enumerate(peers):
        for pb in peers[i + 1:]:
            for s in pa["samples"]:
                if s[field] is None or (only_racing and not s["racing"]):
                    continue
                v = at(pb["samples"], s[key], field, key=key)
                if v is not None:
                    diffs.append(abs(s[field] - v))
    if len(diffs) < 5:
        return False, f"only {len(diffs)} overlapping samples (need >= 5)"
    diffs.sort()
    return diffs[-1] <= tol, f"max={diffs[-1]:.4f}s p95={diffs[int(.95 * (len(diffs) - 1))]:.4f}s n={len(diffs)} (limit {tol:.2f}s)"


def check_multiplayer(peers, a):
    out = []
    rec = lambda n, ok, d: out.append((n, ok, d))
    rec("peer-count", len(peers) >= a.members, f"{len(peers)} members ({', '.join(p['role'] for p in peers)}), expected {a.members}")
    exc = [e for p in peers for e in p["exceptions"]]
    rec("no-exceptions", not exc, "none" if not exc else f"{len(exc)}; first: {exc[0]}")
    for p in peers:
        for note in p["notes"]:
            rec("net-api-ready", False, f"{p['role']}: {note}")
            break

    missing = [p["role"] for p in peers if p["roster"] is None]
    if missing:
        rec("roster-seed-match", False, "no ENCORE-MP-ROSTER from " + ", ".join(missing))
    else:
        ref = peers[0]["roster"]
        bad = [f"{p['role']} seed={p['roster']['seed']} slots={p['roster']['slots']}" for p in peers
               if (p["roster"]["seed"], p["roster"]["slots"]) != (ref["seed"], ref["slots"])]
        owns = {p["roster"]["own"] for p in peers}
        hosts = sum(p["roster"]["host"] for p in peers)
        want_hosts = 1 if any(p["role"] == "host" for p in peers) else 0
        humans = [s for s in ref["slots"] if s[1] == "H"]
        ok = not bad and len(owns) == len(peers) and hosts == want_hosts and len(humans) >= len(peers)
        rec("roster-seed-match", ok, (f"seed={ref['seed']} racers={len(ref['slots'])} humans={len(humans)} own={sorted(owns)} hosts={hosts}")
            if ok else "; ".join(bad) or f"own={sorted(owns)} hosts={hosts} humans={len(humans)}")

    ok, d = sync(peers, "t", a.max_clock_diff)
    rec("racetime-sync", ok, d)
    ok, d = sync(peers, "clock", a.max_clock_diff, key="clockUtc")
    rec("world-clock-sync", ok, d)
    hitches = [(p["role"], s["t"], s["maxDt"]) for p in peers for s in p["samples"] if s["maxDt"] and s["maxDt"] > .25]
    if any(s["maxDt"] is not None for p in peers for s in p["samples"]):
        worst = max(((p["role"], s["t"], s["maxDt"]) for p in peers for s in p["samples"] if s["maxDt"] is not None), key=lambda h: h[2])
        print(f"  [INFO] frame hitches > 0.25 s while racing: {len(hitches)}; worst {worst[0]} {worst[2]:.3f} s at t={worst[1]:.1f}")

    fails, pairs = [], 0
    for p in peers:
        ro = p["roster"]
        if ro is None:
            continue
        for slot, kind, name, _ in ro["slots"]:
            if slot == ro["own"]:
                continue
            seen = [o[slot] for o in p["peers"] if slot in o]
            if kind == "B" and ro["host"] and not seen:
                continue  # the host simulates bots itself; its net may not hand its own bot states back
            pairs += 1
            gain = max(seen) - min(seen) if len(seen) >= 2 else 0
            if gain < a.min_progress_gain:
                fails.append(f"{p['role']} saw slot {slot} ({name}) advance {gain:.0f} m in {len(seen)} samples")
    rec("peer-progress-advance", pairs > 0 and not fails,
        f"{pairs} (observer, racer) pairs each advanced >= {a.min_progress_gain:.0f} m" if pairs and not fails
        else "; ".join(fails[:4]) or "no observations")

    untapped = [p["role"] for p in peers if p["untapped"]]
    sends = {}  # key -> list of (role, utc)
    recvs = {}  # (key, role) -> count
    for p in peers:
        for e in p["events"]:
            if e["dir"] == "send":
                sends.setdefault(e["key"], []).append((p["role"], e["utc"]))
            elif e["dir"] == "recv":
                recvs[(e["key"], p["role"])] = recvs.get((e["key"], p["role"]), 0) + 1
    problems = []
    total_sent = sum(len(v) for v in sends.values())
    total_recv = sum(recvs.values())
    for (key, role), n in recvs.items():
        if key not in sends:
            problems.append(f"{role} received {key} that nobody sent")
    keys = set(sends) | {k for k, _ in recvs}
    for key in keys:
        for p in peers:
            # Expected: one copy of every send of this key by another member, if this member was still logging.
            exp = [u for r, u in sends.get(key, []) if r != p["role"]]
            settled = [u for u in exp if u is None or p["last_utc"] is None or u + a.settle <= p["last_utc"]]
            got = recvs.get((key, p["role"]), 0)
            if got > len(exp):
                own = sum(1 for r, _ in sends.get(key, []) if r == p["role"])
                problems.append(f"{p['role']} got {key} {got}x, others sent it {len(exp)}x" + (" (echo of its own send)" if own else ""))
            elif got < len(settled):
                problems.append(f"{p['role']} got {key} {got}x, others sent it {len(settled)}x")
    if untapped:
        problems.insert(0, "race net not tapped on " + ", ".join(untapped) + " (start path must call R25NetBot.TapEncoreNet)")
    if total_sent == 0 and not a.allow_no_events:
        problems.append("no ENCORE-MP-EVT lines")
    rec("events-sent-recv-no-echo", not problems,
        f"sent={total_sent} received={total_recv} distinct={len(sends)}; every send received once by every other member"
        if not problems else f"{len(problems)} problems; " + "; ".join(problems[:4]))

    missing = [p["role"] for p in peers if not p["results"] or not p["results"]["board"]]
    if missing:
        rec("results-board-agreement", False, "no ENCORE-MP-RESULTS from " + ", ".join(missing))
    else:
        ref = peers[0]
        fin = lambda b: [(r["slot"], r["finish"]) for r in b if r["finish"] is not None]
        dnf = lambda b: sorted(r["slot"] for r in b if r["finish"] is None)
        rb = ref["results"]["board"]
        bad = []
        for p in peers[1:]:
            b = p["results"]["board"]
            fa, fb = fin(rb), fin(b)
            if [s for s, _ in fa] != [s for s, _ in fb]:
                bad.append(f"finish order {ref['role']}={[s for s, _ in fa]} {p['role']}={[s for s, _ in fb]}")
            else:
                for (s, x), (_, y) in zip(fa, fb):
                    if abs(x - y) > a.max_finish_diff:
                        bad.append(f"slot {s} finish {ref['role']}={x:.3f} {p['role']}={y:.3f}")
            if dnf(rb) != dnf(b):
                bad.append(f"DNF {ref['role']}={dnf(rb)} {p['role']}={dnf(b)}")
        board = ", ".join(f"{r['place']}.{r['name']}=" + ("DNF" if r["finish"] is None else f"{r['finish']:.2f}") for r in rb)
        rec("results-board-agreement", not bad, f"same on {len(peers)} members: {board}" if not bad else "; ".join(bad[:4]))

    rows = []
    for p in peers:
        r = p["results"] or {}
        rows.append((p["role"], r.get("laps"), r.get("retries"), r.get("seconds"), r.get("place"), f"{r.get('swings')}+{r.get('pedals')}", r.get("hits")))
    clean = all(r[1] is not None and int(r[1]) >= 3 and r[2] == "0" for r in rows)
    rec("all-finished-clean", clean, "; ".join(f"{r[0]} laps={r[1]} retries={r[2]} t={r[3]} place={r[4]} swings+pedals={r[5]} hits={r[6]}" for r in rows))
    return out


def check_solo(peers, a):
    out = []
    rec = lambda n, ok, d: out.append((n, ok, d))
    if not peers:
        return [("solo-log", False, "no logs")]
    p = peers[0]
    rec("no-exceptions", not p["exceptions"], "none" if not p["exceptions"] else p["exceptions"][0])
    rec("roster-logged", p["roster"] is not None, f"{len(p['roster']['slots'])} racers" if p["roster"] else "missing")
    laps = sorted({s["lap"] for s in p["samples"]})
    rec("telemetry", len(p["samples"]) >= 10 and 3 in laps, f"{len(p['samples'])} samples, laps {laps}")
    r = p["results"]
    if not r:
        rec("results-logged", False, "no ENCORE-MP-RESULTS")
    else:
        rec("three-laps", int(r.get("laps", 0)) >= 3, f"laps={r.get('laps')} seconds={r.get('seconds')} place={r.get('place')}")
        rec("no-respawns", r.get("retries") == "0", f"retries={r.get('retries')} gold={r.get('gold')} minFuel={r.get('minFuel')}")
        rec("fought", int(r.get("swings", 0)) + int(r.get("pedals", 0)) > 0, f"swings={r.get('swings')} pedals={r.get('pedals')} hits={r.get('hits')} hitsTaken={r.get('hitsTaken')}")
    seen = {}
    for o in p["peers"]:
        for s, v in o.items():
            seen.setdefault(s, []).append(v)
    stalled = [s for s, v in seen.items() if max(v) - min(v) < a.min_progress_gain]
    rec("rivals-advanced", len(seen) >= 5 and not stalled, f"{len(seen)} rivals, stalled {stalled}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log_dir")
    ap.add_argument("--mode", choices=["lan", "relay", "solo"], default="lan")
    ap.add_argument("--members", type=int, default=3, help="members expected to leave logs (default 3)")
    ap.add_argument("--max-clock-diff", type=float, default=0.15)
    ap.add_argument("--max-finish-diff", type=float, default=0.02)
    ap.add_argument("--min-progress-gain", type=float, default=50.0)
    ap.add_argument("--settle", type=float, default=1.0, help="seconds a receiver must keep logging after a send to owe it")
    ap.add_argument("--allow-no-events", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.log_dir):
        print(f"ENCORE-MP-CHECK FAIL: no directory {a.log_dir}")
        return 2
    peers = [p for p in (load_peer(a.log_dir, r) for r in roles_in(a.log_dir)) if p]
    checks = check_solo(peers, a) if a.mode == "solo" else check_multiplayer(peers, a)
    print(f"ENCORE-MP-CHECK mode={a.mode} dir={a.log_dir} members={len(peers)}")
    failed = 0
    for name, ok, detail in checks:
        failed += not ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"ENCORE-MP-CHECK {'PASS' if not failed else 'FAIL'} ({len(checks) - failed}/{len(checks)} passed)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
