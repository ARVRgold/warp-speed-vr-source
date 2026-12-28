#!/usr/bin/env python3
"""Lists what players reported in Warp Speed ("report a player", 0.3.2). Reads only, changes nothing.

  tools/player-reports.py                 every report, newest first
  tools/player-reports.py --days 7        only the last seven days
  tools/player-reports.py --ids           with the full player ids (needed to ban somebody in the Unity dashboard)
  tools/player-reports.py --environment staging

The game keeps each report in Unity Cloud Save, in the data of the player who sent it, under the name report_<id>. This script
walks through all players that have data and reads those. It needs a service account key of the Unity project in two environment
variables, WS_UNITY_KEY_ID and WS_UNITY_SECRET. The key is never written to disk and never printed. Run without it for the steps.

Unity's documentation behind it:
  https://docs.unity.com/en-us/oas-cloud-save-admin/1.0.0                 players with data, items of a player
  https://docs.unity.com/en-us/oas-unity-client/1.0.0                     environments of a project
  https://docs.unity.com/en-us/services-web-apis/service-account-auth     service accounts, Basic authentication
  https://docs.unity.com/en-us/iap/webshop/permissions                    why "Unity Environments Viewer" is needed as well
"""
import argparse, base64, collections, datetime, json, os, pathlib, re, sys, time, unicodedata
import urllib.error, urllib.parse, urllib.request

SERVICE = "https://services.api.unity.com"
HOWTO = """No Unity key found, so there is nothing to read yet. Once, about five minutes:

  1. Open https://cloud.unity.com and sign in with the account that owns the game.
  2. Account menu (top right) > Manage organization > Administration > Service Accounts > Create service account.
     Name it "report reader".
  3. On its page: Manage project roles > this project > Next, and tick two roles: "Cloud Save Viewer" and, under Admin,
     "Unity Environments Viewer". Both only read; neither can change anything.
  4. Same page: Keys > Create key. Unity shows a Key ID and a Secret key, the secret only this one time.
     Keep both in a password manager, not in a file of this project.
  5. In a terminal (read does not show the secret and keeps it out of the shell history):

       read -r  -p "Key ID: " WS_UNITY_KEY_ID; read -rs -p "Secret: " WS_UNITY_SECRET; echo
       export WS_UNITY_KEY_ID WS_UNITY_SECRET
       tools/player-reports.py
"""


class Stop(Exception):
    """Something the owner has to know, in plain words."""


class StayHere(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # the key goes to Unity's address and nowhere else
        return None


class Unity:
    def __init__(self, service, key, secret):
        self.service = service.rstrip("/")
        self.login = "Basic " + base64.b64encode(f"{key}:{secret}".encode()).decode()
        self.opener = urllib.request.build_opener(StayHere)
        self.asked = 0

    def get(self, path, query=None):
        url = self.service + path + ("?" + urllib.parse.urlencode(query) if query else "")
        for attempt in range(3):
            self.asked += 1
            request = urllib.request.Request(url, headers={"Authorization": self.login, "Accept": "application/json", "User-Agent": "report-reader"})
            try:
                with self.opener.open(request, timeout=30) as answer:
                    return json.loads(answer.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:
                    wait = e.headers.get("Retry-After", "")
                    time.sleep(min(60, int(wait) if wait.isdigit() else 5))
                    continue
                raise Stop({
                    401: "Unity does not accept this key. Check WS_UNITY_KEY_ID and WS_UNITY_SECRET, or create a new key.",
                    403: "The key works but may not read this. Give the service account two project roles for this project: \"Cloud Save Viewer\" and \"Unity Environments Viewer\".",
                    404: "Unity does not know this project or environment, or Cloud Save was never switched on for it (dashboard: Products > Cloud Save > Launch).",
                    429: "Unity asks to slow down (1000 questions in half an hour). Try again later.",
                }.get(e.code, f"Unity answered with error {e.code}. Try again later.")) from None
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                raise Stop("Unity cannot be reached. Is this computer online?") from None
            except (ValueError, UnicodeDecodeError):
                raise Stop("Unity answered something that is not the expected list. The service may have changed.") from None
        raise Stop("Unity asks to slow down. Try again later.")

    def pages(self, path, query):
        """Every row of a list. Of the link to the next page only the query is used, so it cannot lead to another address."""
        seen = set()
        while True:
            page = self.get(path, query)
            if not isinstance(page, dict):
                raise Stop("Unity answered something that is not the expected list. The service may have changed.")
            yield from (r for r in page.get("results") or [] if isinstance(r, dict))
            following = urllib.parse.urlsplit(str((page.get("links") or {}).get("next") or "")).query
            if not following or following in seen:
                return
            seen.add(following)
            query = dict(query, **dict(urllib.parse.parse_qsl(following)))


def clean(value, longest=200):
    """Words from players: no control characters (they could steer the terminal), one line."""
    text = value if isinstance(value, str) else "" if value is None else str(value)
    return "".join(c if c.isprintable() else "?" for c in text)[:longest]


def width(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def cell(text, wide):
    if width(text) > wide:
        while width(text) > wide - 1:
            text = text[:-1]
        text += "…"
    return text + " " * (wide - width(text))


def project_id(given):
    if given:
        return given
    settings = pathlib.Path(__file__).resolve().parent.parent / "ProjectSettings/ProjectSettings.asset"
    found = re.search(r"^\s*cloudProjectId:\s*([0-9a-fA-F-]{36})\s*$", settings.read_text(encoding="utf-8"), re.M) if settings.exists() else None
    if not found:
        raise Stop("No Unity project id in ProjectSettings/ProjectSettings.asset. Give it with --project.")
    return found.group(1)


def environment_id(unity, project, wanted):
    rows = list(unity.pages(f"/unity/v1/projects/{urllib.parse.quote(project, safe='')}/environments", {}))
    for row in rows:
        if row.get("name") == wanted if wanted else row.get("isDefault"):
            return row["id"]
    for row in rows:
        if not wanted and row.get("name") == "production":
            return row["id"]
    raise Stop("There is no environment " + (f"\"{wanted}\"" if wanted else "\"production\"") + ". This project has: " + (", ".join(clean(r.get("name")) for r in rows) or "none") + ".")


def read_all(unity, project, environment):
    base = f"/cloud-save/v1/data/projects/{urllib.parse.quote(project, safe='')}/environments/{urllib.parse.quote(environment, safe='')}/players"
    reports, strange, stopped = [], 0, None
    try:
        for player in unity.pages(base, {"limit": 100}):
            who = str(player.get("id") or "")
            if not who:
                continue
            for item in unity.pages(f"{base}/{urllib.parse.quote(who, safe='')}/items", {"prefix": "report_"}):
                value = item.get("value")
                try:
                    if not str(item.get("key", "")).startswith("report_"):
                        continue
                    when = datetime.datetime.fromisoformat(value["utc"].replace("Z", "+00:00"))
                    if when.tzinfo is None:
                        when = when.replace(tzinfo=datetime.timezone.utc)
                    reports.append((when, who, value))
                except (TypeError, KeyError, ValueError, AttributeError):
                    strange += 1
    except Stop as e:
        if not reports:
            raise
        stopped = str(e)
    reports.sort(key=lambda r: r[0], reverse=True)
    return reports, strange, stopped


def show(reports, ids):
    columns = [("WHEN (UTC)", 16), ("REASON", 16), ("REPORTED", 18), ("BY", 18), ("ROOM", 8), ("LIST", 7), ("MAP", 22), ("MODE", 16), ("BUILD", 8)]
    if ids:
        columns += [("REPORTED ID", 40), ("BY ID", 40)]
    print("  ".join(cell(name, wide) for name, wide in columns).rstrip())
    for when, who, r in reports:
        row = [when.strftime("%Y-%m-%d %H:%M"), clean(r.get("reason")), clean(r.get("reportedName")), clean(r.get("reporterName")), clean(r.get("room")), "public" if r.get("publicRoom") is True else "private", clean(r.get("map")), clean(r.get("mode")), clean(r.get("build"))]
        if ids:
            row += [clean(r.get("reportedId")), clean(who)]
        print("  ".join(cell(text, wide) for text, (_, wide) in zip(row, columns)).rstrip())
    # Who comes up again and again, counted by the players who complained: ten reports from one angry player are one voice.
    voices, names = collections.defaultdict(set), {}
    for when, who, r in reports:
        voices[clean(r.get("reportedId"))].add(who)
        names.setdefault(clean(r.get("reportedId")), clean(r.get("reportedName")))
    often = sorted(((len(v), k) for k, v in voices.items() if len(v) > 1), reverse=True)
    if often:
        print("\nReported by more than one player:")
        for count, player in often[:10]:
            print(f"  {cell(names[player], 18)}  by {count} players" + (f"  {player}" if ids else ""))


def main():
    parser = argparse.ArgumentParser(description="Lists what players reported in Warp Speed. Reads only.", epilog="Needs WS_UNITY_KEY_ID and WS_UNITY_SECRET in the environment; run it without them for the steps.")
    parser.add_argument("--days", type=float, help="only reports of the last so many days")
    parser.add_argument("--ids", action="store_true", help="show the full player ids")
    parser.add_argument("--environment", help="name of the Unity environment (default: the project's default one)")
    parser.add_argument("--project", help="Unity project id (default: the one in ProjectSettings)")
    parser.add_argument("--service", default=SERVICE, help=argparse.SUPPRESS)  # tests: a server on this computer
    options = parser.parse_args()
    key, secret = os.environ.get("WS_UNITY_KEY_ID", "").strip(), os.environ.get("WS_UNITY_SECRET", "").strip()
    if not key or not secret:
        print(HOWTO)
        return 2
    if options.service != SERVICE and urllib.parse.urlsplit(options.service).hostname != "127.0.0.1":
        raise Stop("--service is only for tests on this computer.")
    unity = Unity(options.service, key, secret)
    project = project_id(options.project)
    reports, strange, stopped = read_all(unity, project, environment_id(unity, project, options.environment))
    if options.days is not None:
        since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=options.days)
        reports = [r for r in reports if r[0] >= since]
    if reports:
        show(reports, options.ids)
    print(f"\n{len(reports)} report{'' if len(reports) == 1 else 's'}" + (f" in the last {options.days:g} days" if options.days is not None else "") + ".")
    if strange:
        print(f"{strange} more could not be read (not in the shape the game writes).")
    if stopped:
        print("NOT THE WHOLE LIST: " + stopped)
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        print(e, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
    except BrokenPipeError:
        sys.exit(0)
