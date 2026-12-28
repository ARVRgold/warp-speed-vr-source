#!/usr/bin/env python3
"""tools/player-reports.py against a small stand-in for Unity on this computer (127.0.0.1). Never the real service."""
import base64, http.server, json, os, pathlib, subprocess, sys, threading, urllib.parse

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "player-reports.py"
KEY, SECRET, PROJECT = "test-key-id", "test-secret-5f1c", "11111111-2222-3333-4444-555555555555"
LOGIN = "Basic " + base64.b64encode(f"{KEY}:{SECRET}".encode()).decode()
count = 0


def report(i, by, name="Bob", reported="Bob-id-0000", reason="CHEATING", when="2026-12-20T20:%02d:00Z", **more):
    return {"key": f"report_{i:032x}", "value": dict({"id": f"{i:032x}", "utc": when % (i % 60), "reason": reason, "reporterId": "whatever they claim", "reporterName": by, "reportedId": reported, "reportedName": name, "room": "K7PQ2M", "publicRoom": True, "map": "forge:amp-sky", "mode": "FREE-FOR-ALL", "build": "0.3.2"}, **more)}


PLAYERS = {f"player-{i:03d}": [] for i in range(230)}                       # three pages of players, most without a report
PLAYERS["player-004"] = [report(i, "Ann", when="2026-12-19T20:%02d:00Z") for i in range(45)]  # three pages of reports
PLAYERS["player-150"] = [report(100, "Zoë 世界", name="\x1b[2J\x1b]0;evil\x07Bob\nnew line")]    # tries to steer the terminal
PLAYERS["player-229"] = [report(101, "Cat", name="A very long name that goes on and on"), {"key": "report_bad", "value": "not a report"}, {"key": "report_bad2", "value": {"utc": 5}}]
state = {"fail": None, "limit_once": False, "redirect": False, "auth_elsewhere": 0, "asked": 0}


class Unity(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body=None, headers=()):
        raw = json.dumps(body or {}).encode()
        self.send_response(code)
        for k, v in headers: self.send_header(k, v)
        self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path); q = dict(urllib.parse.parse_qsl(url.query)); state["asked"] += 1
        if url.path == "/elsewhere": state["auth_elsewhere"] += 1; return self.send(200)
        if self.headers.get("Authorization") != LOGIN: return self.send(401)
        if state["redirect"]: return self.send(302, headers=[("Location", "/elsewhere")])
        if state["fail"]: return self.send(state["fail"])
        if state["limit_once"]: state["limit_once"] = False; return self.send(429, headers=[("Retry-After", "1")])
        if url.path == f"/unity/v1/projects/{PROJECT}/environments":
            return self.send(200, {"results": [{"id": "env-s", "name": "staging", "isDefault": False}, {"id": "env-p", "name": "production", "isDefault": True}]})
        base = f"/cloud-save/v1/data/projects/{PROJECT}/environments/env-p/players"; names = sorted(PLAYERS)
        if url.path == base:
            at = names.index(q["start"]) if "start" in q else 0; size = int(q.get("limit", 20)); rest = names[at + size:]
            return self.send(200, {"results": [{"id": n, "accessClasses": {}} for n in names[at:at + size]], "links": {"next": f"https://somewhere.else.example/x?start={rest[0]}&limit={size}" if rest else None}})
        if url.path.startswith(base) and url.path.endswith("/items"):
            rows = [r for r in PLAYERS[url.path[len(base) + 1:-6]] if r["key"].startswith(q.get("prefix", ""))]
            if "after" in q: rows = rows[[r["key"] for r in rows].index(q["after"]) + 1:]
            return self.send(200, {"results": rows[:20], "links": {"next": f"{url.path}?after={rows[19]['key']}" if len(rows) > 20 else None}})
        self.send(404)


def need(ok, what, detail=""):
    global count
    if not ok: print("FAIL", what, detail); sys.exit(1)
    count += 1


def run(*args, key=KEY, secret=SECRET, service=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("WS_UNITY")}
    if key: env["WS_UNITY_KEY_ID"] = key
    if secret: env["WS_UNITY_SECRET"] = secret
    done = subprocess.run([sys.executable, str(SCRIPT), "--project", PROJECT, *(["--service", f"http://127.0.0.1:{server.server_port}"] if service else []), *args], env=env, capture_output=True, text=True, timeout=60)
    need(SECRET not in done.stdout + done.stderr and "Basic " not in done.stdout + done.stderr, "the key is never printed", done.stdout + done.stderr)
    need("Traceback" not in done.stderr, "no Python error on the screen", done.stderr)
    return done


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Unity); threading.Thread(target=server.serve_forever, daemon=True).start()
for k, s in ((None, None), (KEY, None), (None, SECRET)):
    r = run(key=k, secret=s, service=False); need(r.returncode == 2 and "Service Accounts" in r.stdout and "Cloud Save Viewer" in r.stdout and "Unity Environments Viewer" in r.stdout and state["asked"] == 0, "without the key: the steps, and nobody is asked", r.stdout)
r = run(); rows = r.stdout.splitlines()
need(r.returncode == 0 and "47 reports." in r.stdout, "all 47 reports over all pages", r.stdout + r.stderr); need("2 more could not be read" in r.stdout, "two broken ones are counted, not hidden")
need(rows[0].startswith("WHEN (UTC)") and rows[1].startswith("2026-12-20") and rows[3].startswith("2026-12-19"), "newest first", "\n".join(rows[:4])); need("\x1b" not in r.stdout and "\x07" not in r.stdout and any("?[2J?]0;evil?Bob?…" in x for x in rows), "a name cannot steer the terminal", repr(rows[1:3]))
need("…" in r.stdout and "Zoë 世界" in r.stdout, "long and odd names"); need("by 3 players" in r.stdout, "who was reported by several players", r.stdout[-300:]); need("Bob-id-0000" not in r.stdout, "ids only when asked for")
r = run("--ids"); need("Bob-id-0000" in r.stdout and "player-150" in r.stdout and "whatever they claim" not in r.stdout, "the sender's id is the one Unity knows, not the one in the report")
r = run("--days", "0.0001"); need("0 reports in the last" in r.stdout and r.returncode == 0, "--days"); r = run("--environment", "nope"); need(r.returncode == 1 and "staging, production" in r.stderr, "an unknown environment", r.stderr)
r = run("--environment", "staging"); need(r.returncode == 1 and "Cloud Save was never switched on" in r.stderr, "404 in plain words", r.stderr)
r = run(secret="wrong"); need(r.returncode == 1 and "does not accept this key" in r.stderr, "a wrong key", r.stderr)
for code, words in ((403, "Unity Environments Viewer"), (500, "error 500")):
    state["fail"] = code; r = run(); need(r.returncode == 1 and words in r.stderr, f"{code} in plain words", r.stderr)
state["fail"] = None; state["limit_once"] = True; r = run(); need("47 reports." in r.stdout, "waits when asked to slow down")
state["redirect"] = True; r = run(); need(r.returncode == 1 and state["auth_elsewhere"] == 0, "the key does not follow a redirect", r.stderr); state["redirect"] = False
r = subprocess.run([sys.executable, str(SCRIPT), "--service", "https://example.com"], env=dict(os.environ, WS_UNITY_KEY_ID=KEY, WS_UNITY_SECRET=SECRET), capture_output=True, text=True, timeout=30); need(r.returncode == 1 and "only for tests" in r.stderr, "the key goes to Unity or to this computer only", r.stderr)
server.shutdown(); print(f"PLAYER REPORTS PASS {count} checks")
