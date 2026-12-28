"""Did an evening with friends (tools/encore-mp.sh --routine club) go the same way on every headset?"""
import glob, json, os, re, sys

out = sys.argv[1]; bad = 0; finals = {}; sheets = {}; waves = {}
for path in sorted(glob.glob(os.path.join(out, "*.jsonl"))):
    who = os.path.basename(path)[:-6]
    if who.endswith(".perf"):
        continue
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip().startswith("{")]
    last = [r for r in rows if r["kind"] == "summary"]
    if not last:
        print(f"FAIL {who}: no summary"); bad += 1; continue
    fails = last[-1].get("failedChecks") or []; print(("FAIL" if fails else "ok  "), who, "passed", ",".join(last[-1].get("passedChecks") or []), "FAILED " + ",".join(fails) if fails else "")
    bad += bool(fails)
    finals[who] = next((r["detail"] for r in rows if r["kind"] == "club-final"), "")
    sheets[who] = [r["detail"] for r in rows if r["kind"] == "club-sheet"]
    print("     ", next((r["detail"] for r in rows if r["kind"] == "club-numbers"), ""))
    waves[who] = [r["detail"] for r in rows if r["kind"] == "night-wave" and not r["detail"].startswith("0 ")]
    stage = ""; places = []
    for r in rows:
        if r["kind"] == "club-stage": stage = r["detail"].split()[0]
        at = re.search(r"\| v=\d+ at (\([^)]*\))", r["detail"]) if r["kind"] == "club" and stage == "Match" else None
        if at: places.append(at[1])
    if len(places) > 7:
        print("     ", "in fights:", len(set(places)), "places in", len(places), "looks")
        if len(set(places)) < len(places) / 3: print(f"FAIL {who} hardly moved: this evening tested nothing"); bad += 1
    for r in rows:
        if r["kind"] in ("night-final", "night-boss", "night-end"):
            print("     ", r["kind"], r["detail"])
        if r["kind"] == "exception":
            print("FAIL", who, r["detail"][:400]); bad += 1
    log = os.path.join(out, who + ".player.log")
    if os.path.exists(log):
        seen = {}
        for l in open(log, encoding="utf-8", errors="replace"):
            # Two lines every desktop player writes: no headset library here, and Unity's own stack printer.
            if "Exception" in l and not any(k in l for k in ("SearchDatabase", "UnityOpenXR", "ExtractStringFromExceptionInternal")):
                seen[l.strip()[:200]] = seen.get(l.strip()[:200], 0) + 1
        for l, n in list(seen.items())[:8]:
            print(f"FAIL {who}: {n}x {l}"); bad += 1
if not finals:
    print("FAIL nobody left a record"); bad += 1
if len(set(finals.values())) > 1:
    print("FAIL the headsets do not agree on the final table"); bad += 1
# A night is the same bill on every headset (whoever came late or left early saw a part of it).
bills = [w for w in waves.values() if w]
if bills and any(a != b for w in bills for a, b in zip(w, max(bills, key=len))):
    print("FAIL the headsets do not agree on the waves"); bad += 1
if any(bills) and len(bills) != len(waves):
    print("FAIL a headset never saw a wave"); bad += 1
for who, w in waves.items():
    if w: print("night", who, "|", " / ".join(w))
for who, f in finals.items():
    print("table", who, "|", f); [print("      sheet", s) for s in sheets[who]]
print("CLUB PASS" if not bad else f"CLUB FAIL ({bad})"); sys.exit(1 if bad else 0)
