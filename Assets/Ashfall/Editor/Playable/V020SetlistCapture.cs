#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;
using TMPro;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 PLAN step 5 verification: the production R23VrUI MATCH RULES page (the setlist and its six MORE RULES sheets) and
    /// the room lobby flyer, in an empty scene with the board where the lobby hangs it (2.25 m, eye .65 m above the anchor), at
    /// Quest 3 per-eye resolution. Drives the real pointer: mode stickers, lane arrows both ways, strips, START, END ROOM confirm.
    /// Renders the guest view of both pages from the same state a guest receives (Connected lobby, host's rules), checks that
    /// roster pings and countdown ticks update the flyer in place (no rebuild), ZineSizeCheck, and nothing pointable below -22 deg.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020SetlistCapture.Run -setlistOutput &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V020SetlistCapture
    {
        const string Key = "WarpSpeed.V020SetlistCapture";
        static V020SetlistCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-setlistOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-setlistOutput <dir> required");
            Directory.CreateDirectory(output);
            foreach (var f in new[] { "success.txt", "error.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            V020ZineGalleryCapture.DetachTrailSmoke();
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }

        static readonly System.Collections.Generic.Stack<IEnumerator> stack = new System.Collections.Generic.Stack<IEnumerator>();
        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { stack.Clear(); stack.Push(Capture(output)); EditorApplication.update += Step; }
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2); }
        }

        static void Step()
        {
            string output = SessionState.GetString(Key, "");
            bool more;
            try
            {
                more = false;
                while (stack.Count > 0)
                {
                    var top = stack.Peek();
                    if (!top.MoveNext()) { stack.Pop(); continue; }
                    if (top.Current is IEnumerator inner) { stack.Push(inner); continue; }
                    more = true; break;
                }
            }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString() + "\n" + report); more = false; }
            if (more) return;
            EditorApplication.update -= Step; stack.Clear();
            EditorApplication.isPlaying = false;
        }

        static R23VrUI ui;
        static Camera eye;
        static readonly StringBuilder report = new StringBuilder();
        static int failures, starts;

        static void Need(bool ok, string what) { report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) failures++; }
        static IEnumerator Wait(float seconds, Action each = null)
        {
            float until = Time.realtimeSinceStartup + seconds;
            while (Time.realtimeSinceStartup < until) { if (each != null) each(); yield return null; }
        }
        static R24PlayableMatchRules Rules { get { return ui.SelectedMatchRules ?? R24PlayableMatchRules.ForPreset("team_revive", "forge:sodium-knot"); } }

        static IEnumerator Capture(string output)
        {
            report.Clear(); failures = 0; starts = 0;
            var root = new GameObject("Editor setlist rig");
            eye = V020ZineGalleryCapture.Eye("Setlist eye", new Color(.10f, .09f, .10f));
            eye.transform.SetParent(root.transform, false);
            eye.transform.localPosition = new Vector3(0, 1.95f, 0);
            eye.transform.localRotation = Quaternion.Euler(5f, 0, 0);
            var unlit = Shader.Find("Universal Render Pipeline/Unlit");
            var wall = GameObject.CreatePrimitive(PrimitiveType.Quad);
            wall.transform.position = new Vector3(0, 1.6f, 2.9f); wall.transform.localScale = new Vector3(8f, 5f, 1f);
            wall.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.16f, .14f, .15f) };
            var floor = GameObject.CreatePrimitive(PrimitiveType.Quad);
            floor.transform.position = new Vector3(0, 0, 2f); floor.transform.localScale = new Vector3(8f, 8f, 1f); floor.transform.rotation = Quaternion.Euler(90, 0, 0);
            floor.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.09f, .08f, .09f) };
            var anchor = new GameObject("Lobby menu anchor (R23Lobby: .65 m below the eye, 2.25 m ahead)").transform;
            anchor.position = new Vector3(0, 1.30f, 2.25f);

            ui = root.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.SetMenuAnchor(anchor);
            ui.MatchStartRequested += delegate (R24PlayableMatchRules r) { starts++; };
            ui.SetMapOptions(new[] { new R23MapOption("forge:sodium-knot", "SODIUM KNOT"), new R23MapOption("forge:shaft", "SHAFT"), new R23MapOption("forge:spillway", "THE SPILLWAY") });
            ui.ShowReady();
            ui.SetSelectedMap("forge:sodium-knot");
            var hand = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            yield return Wait(5.4f, () => ui.UpdatePointer(1, hand, Vector3.forward, false));

            // ---- the setlist, offline host
            ui.OpenMatchRules();
            yield return Wait(.3f);
            Shot(output, "setlist-team-revive");
            CheckWall("setlist");
            Need(Find<ZineSticker>("Sticker TEAM REVIVE") != null && Find<ZineSticker>("Sticker TEAM REVIVE").Chosen, "TEAM REVIVE sticker chosen");
            foreach (var lane in new[] { "Lane MAP", "Lane BOTS", "Lane REVIVE TIME", "Lane FRIENDLY FIRE" }) Need(Find<ZineLane>(lane) != null, lane + " present");
            Need(Find<ZineLane>("Lane DUAL WIELD") == null, "no DUAL WIELD lane (0.2.0 b3: general dual wielding removed)");
            Need(Find<ZineTearTab>("Tear tab START") != null && Find<ZineTearTab>("Tear tab START").State != ZineState.Disabled, "START tear enabled offline");

            bool dual = Rules.FriendlyFire;
            yield return TapArrow(Find<ZineLane>("Lane FRIENDLY FIRE"), 1);
            Need(Rules.FriendlyFire != dual, "FRIENDLY FIRE ▸ toggles the rule (" + dual + " -> " + Rules.FriendlyFire + ")");
            float downed = Rules.DownedSeconds;
            yield return TapArrow(Find<ZineLane>("Lane REVIVE TIME"), -1);
            Need(Rules.DownedSeconds < downed, "REVIVE TIME ◂ steps down (" + downed + " -> " + Rules.DownedSeconds + ")");
            yield return TapArrow(Find<ZineLane>("Lane REVIVE TIME"), 1);
            Need(Mathf.Abs(Rules.DownedSeconds - downed) < .01f, "REVIVE TIME ▸ steps back up (" + Rules.DownedSeconds + ")");
            yield return TapArrow(Find<ZineLane>("Lane MAP"), 1);
            Need(ui.SelectedMapId == "forge:shaft", "MAP ▸ picks the next map without loading it (" + ui.SelectedMapId + ")");
            yield return TapArrow(Find<ZineLane>("Lane MAP"), -1);
            Need(ui.SelectedMapId == "forge:sodium-knot", "MAP ◂ steps back (" + ui.SelectedMapId + ")");

            string[] stickers = { "Sticker DEATHMATCH", "Sticker FREE-FOR-ALL", "Sticker WAVES" };
            string[] presets = { "team_respawn", "free_for_all", "waves" };
            for (int i = 0; i < stickers.Length; i++)
            {
                yield return Tap(Find<ZineSticker>(stickers[i]));
                yield return Wait(.2f);
                Need(Rules.PresetId == presets[i] && Rules.FriendlyFire != dual, stickers[i] + " sets the mode and keeps the other rules (" + Rules.PresetId + ")");
                Shot(output, "setlist-" + presets[i].Replace('_', '-'));
                CheckWall("setlist " + presets[i]);
            }
            Need(Find<ZineLane>("Lane ROUND") != null && Find<ZineLane>("Lane ROUND").State == ZineState.Disabled, "WAVES: ROUND lane disabled with a reason");
            yield return Tap(Find<ZineSticker>("Sticker DEATHMATCH"));
            yield return Wait(.2f);
            long time = Rules.TimeLimit;
            yield return TapArrow(Find<ZineLane>("Lane ROUND"), 1);
            Need(Rules.TimeLimit > time, "DEATHMATCH ROUND ▸ adds time (" + time + " -> " + Rules.TimeLimit + ")");

            // ---- MORE RULES sheets
            string[] strips = { "COMBAT", "MOVEMENT", "ITEMS", "BUILDS & AMMO", "RESPAWN & ZONE", "STARTING KIT" };
            string[] stripChips = { "COMBAT", "MOVEMENT", "ITEMS", "BUILDS", "RESPAWN", "STARTING KIT" };
            for (int s = 0; s < strips.Length; s++)
            {
                yield return Tap(Find<ZineChip>("Chip " + stripChips[s]));
                Need(ui.ZineWallRoot != null && ui.ZineWallRoot.name == "V020 rules strip " + strips[s], "Chip " + stripChips[s] + " opens the " + strips[s] + " sheet");
                yield return Wait(.2f);
                Shot(output, "strip-" + (s + 1) + "-" + strips[s].ToLowerInvariant().Replace(" & ", "-").Replace(' ', '-'));
                CheckWall("strip " + strips[s]);
                if (strips[s] == "MOVEMENT")
                    foreach (var gone in new[] { "Lane CATCH", "Lane WAKE", "Lane CHORUS", "Lane PROPS" }) Need(Find<ZineLane>(gone) == null, "FALLKEEPER rule gone: " + gone);
                if (strips[s] == "ITEMS")
                {
                    int items = 0; foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZineChip>()) if (c.Chosen) items++;
                    Need(items >= 16, "ITEMS: a page of item stickers on, ringed (" + items + ")");
                    var first = FindPrefix<ZineChip>("Chip GRAPPLE GUN");
                    yield return Tap(first);
                    yield return Wait(.2f);
                    Need(!Rules.ItemEnabled("grapple"), "ITEMS: tapping a sticker switches the item off");
                    Shot(output, "strip-3-items-one-off");
                    CheckWall("items one off");
                    var next = FindPrefix<ZineChip>("Chip PAGE 2");
                    if (next != null) { yield return Tap(next); yield return Wait(.2f); Shot(output, "strip-3-items-page-2"); CheckWall("items page 2"); }
                }
                if (strips[s] == "STARTING KIT")
                {
                    string kit = Rules.Pretty("start_items");
                    yield return TapArrow(Find<ZineLane>("Lane SLOT 1"), 1);
                    Need(Rules.Pretty("start_items") != kit, "STARTING KIT: SLOT 1 ▸ changes the first item (" + kit + " -> " + Rules.Pretty("start_items") + ")");
                }
                yield return Tap(Find<ZineChip>("Chip BACK TO SETLIST"));
                yield return Wait(.2f);
            }
            Shot(output, "setlist-changed-dots");
            CheckWall("setlist changed dots");

            // ---- match running: everything locked, RESTART + hazard END MATCH
            ui.SetPauseRoundActive(true);
            yield return Wait(.2f);
            Shot(output, "setlist-match-running");
            CheckWall("setlist match running");
            Need(Find<ZineTearTab>("Tear tab START") == null && Find<ZineTearTab>("Tear tab END MATCH") != null && Find<ZineTearTab>("Tear tab END MATCH").Hazard, "Match running: END MATCH hazard tear, no START");
            Need(Find<ZineLane>("Lane FRIENDLY FIRE").State == ZineState.Disabled, "Match running: lanes locked");
            ui.SetPauseRoundActive(false);
            yield return Tap(Find<ZineTearTab>("Tear tab START"));
            Need(starts == 0, "A tap on START does not start (tear tabs need a hold)");
            yield return Hold(Find<ZineTearTab>("Tear tab START"), .6f);
            Need(starts == 1, "Holding START starts one match (" + starts + ")");

            // ---- room flyer, host (same state the session publishes: code, roster rows, room status)
            ui.SetOnlineRoom(OnlineRoomState.RoomCode, "KW7HT9", "");
            string[] roster = { "HOST   CORVID_77   T1   (YOU)", "PLAYER   PIXELRAT   T1", "PLAYER   MOTHMOUTH   T1", "PLAYER   JUNE_B   T2", "PLAYER   LOWTIDE   T2" };
            ui.SetLanLobby(R24LanLobbyState.Hosting, "Hosting", "WARP SPEED FRIENDS", roster, "");
            ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Lobby, true, "forge:sodium-knot", "team_respawn", 5, 0, 8, 0, 0, 0, false));
            ui.ShowReady(); ui.OpenFriends();
            yield return Wait(.3f);
            Shot(output, "flyer-host");
            CheckWall("flyer host");
            Need(Find<ZineTearTab>("Tear tab " + "ENTER WARM-UP") != null || Find<ZineTearTab>("Tear tab START MATCH") != null, "Host flyer: START tear");
            Need(FindText("K") && FindText("W") && FindText("9"), "Host flyer: room code letters");
            var flyer = ui.ZineWallRoot;
            ui.SetLanLobby(R24LanLobbyState.Hosting, "Hosting · 31 ms", "WARP SPEED FRIENDS", roster, "");
            yield return null;
            Need(ui.ZineWallRoot == flyer && flyer != null, "Roster status tick updates the flyer in place (no rebuild)");
            ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Starting, true, "forge:sodium-knot", "team_respawn", 5, 5, 8, 3, 1, 1, false));
            yield return null;
            flyer = ui.ZineWallRoot;
            ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Starting, true, "forge:sodium-knot", "team_respawn", 5, 5, 8, 2, 1, 1, false));
            yield return null;
            Need(ui.ZineWallRoot == flyer && StatusContains("MATCH STARTS IN 2"), "Countdown tick updates the flyer status in place (" + StatusText() + ")");
            Shot(output, "flyer-host-countdown");
            CheckWall("flyer countdown");
            ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Lobby, true, "forge:sodium-knot", "team_respawn", 5, 0, 8, 0, 0, 0, false));
            yield return Wait(.2f);
            yield return Hold(Find<ZineTearTab>("Tear tab END ROOM FOR EVERYONE"), .6f);
            yield return Wait(.2f);
            Shot(output, "flyer-host-end-confirm");
            CheckWall("flyer end confirm");
            Need(Find<ZineTearTab>("Tear tab YES, END THE ROOM") != null && Find<ZineTearTab>("Tear tab YES, END THE ROOM").Hazard && Find<ZineChip>("Chip KEEP THE ROOM") != null, "END ROOM asks once more on hazard tape");
            yield return Tap(Find<ZineChip>("Chip KEEP THE ROOM"));
            yield return Wait(.2f);
            Need(Find<ZineTearTab>("Tear tab END ROOM FOR EVERYONE") != null, "KEEP THE ROOM backs out");

            // ---- guest views: what a joined player sees (Connected lobby, host's rules applied from the wire)
            var hostRules = Rules;
            string[] guestRoster = { "HOST   CORVID_77   T1", "PLAYER   PIXELRAT   T1   (YOU)", "PLAYER   MOTHMOUTH   T1", "PLAYER   JUNE_B   T2", "PLAYER   LOWTIDE   T2" };
            ui.SetLanLobby(R24LanLobbyState.Connected, "Connected", "WARP SPEED FRIENDS", guestRoster, "");
            ui.ApplyLanMatchRules(hostRules);
            ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Lobby, false, "forge:sodium-knot", "team_respawn", 5, 0, 8, 0, 0, 0, false));
            ui.ShowReady(); ui.OpenFriends();
            yield return Wait(.3f);
            Shot(output, "flyer-guest");
            CheckWall("flyer guest");
            bool anyStart = false; foreach (var t in ui.ZineWallRoot.GetComponentsInChildren<ZineTearTab>()) if (t.State != ZineState.Disabled && !t.Hazard) anyStart = true;
            Need(!anyStart && FindPrefix<ZineTearTab>("Tear tab WAITING FOR CORVID") != null, "Guest flyer: no START, WAITING FOR the host");
            ui.OpenMatchRules();
            yield return Wait(.3f);
            Shot(output, "setlist-guest");
            CheckWall("setlist guest");
            int enabledLanes = 0; foreach (var l in ui.ZineWallRoot.GetComponentsInChildren<ZineLane>()) if (l.State != ZineState.Disabled) enabledLanes++;
            Need(enabledLanes == 0 && FindPrefix<ZineStamp>("Stamp THE HOST PICKS") != null, "Guest setlist: every lane disabled, THE HOST PICKS stamp (" + enabledLanes + " enabled)");
            Need(Find<ZineSticker>("Sticker DEATHMATCH") != null && Find<ZineSticker>("Sticker DEATHMATCH").Chosen, "Guest setlist shows the host's mode");

            File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "setlist + flyer " + report.ToString().Split('\n').Length + " checks\n");
            else File.WriteAllText(Path.Combine(output, "error.txt"), failures + " failures\n" + report);
        }

        static string StatusText()
        {
            foreach (var t in ui.ZineWallRoot.GetComponentsInChildren<TextMeshPro>()) if (t.text.StartsWith("MATCH STARTS", StringComparison.Ordinal) || t.text.StartsWith("ROOM LOBBY", StringComparison.Ordinal)) return t.text;
            return "";
        }
        static bool StatusContains(string s) { return StatusText().Contains(s); }
        static bool FindText(string value) { foreach (var t in ui.ZineWallRoot.GetComponentsInChildren<TextMeshPro>()) if (t.text == value) return true; return false; }

        static void CheckWall(string what)
        {
            var sizes = new StringBuilder();
            int bad = ZineSizeCheck.Check(ui.ZineWallRoot, eye.transform.position, sizes, false);
            report.Append(sizes);
            Need(bad == 0, "ZineSizeCheck " + what + " (" + bad + " failures)");
            float lowest = 90f, highest = -90f, widest = 0f;
            foreach (var c in ui.ZineControls)
            {
                if (c == null) continue;
                var bottom = c.transform.TransformPoint(new Vector3(0, -c.Size.y * .5f, 0)) - eye.transform.position;
                var top = c.transform.TransformPoint(new Vector3(0, c.Size.y * .5f, 0)) - eye.transform.position;
                lowest = Mathf.Min(lowest, Mathf.Atan2(bottom.y, new Vector2(bottom.x, bottom.z).magnitude) * Mathf.Rad2Deg);
                highest = Mathf.Max(highest, Mathf.Atan2(top.y, new Vector2(top.x, top.z).magnitude) * Mathf.Rad2Deg);
                var side = c.transform.TransformPoint(new Vector3(c.Size.x * .5f, 0, 0)) - eye.transform.position;
                widest = Mathf.Max(widest, Mathf.Abs(Mathf.Atan2(side.x, side.z) * Mathf.Rad2Deg));
            }
            Need(lowest >= -22.01f, what + ": nothing pointable below -22 degrees (lowest " + lowest.ToString("0.0") + ", highest " + highest.ToString("0.0") + ", widest +-" + widest.ToString("0.0") + ")");
            // No ellipsis anywhere (DESIGN: text that does not fit is a layout bug), no control over another control, and
            // no loose text over a control.
            var root = ui.ZineWallRoot;
            var cut = new StringBuilder();
            foreach (var t in root.GetComponentsInChildren<TextMeshPro>(false)) { t.ForceMeshUpdate(); if (t.isTextTruncated) cut.Append(" \"").Append(t.text).Append('"'); }
            Need(cut.Length == 0, what + ": no truncated text" + cut);
            var rects = new List<KeyValuePair<ZineControl, Rect>>();
            foreach (var c in ui.ZineControls)
                if (c != null && c.gameObject.activeInHierarchy && c.transform.IsChildOf(root)) rects.Add(new KeyValuePair<ZineControl, Rect>(c, WallRect(root, c.transform, -c.Size * .5f, c.Size * .5f)));
            var overlaps = new StringBuilder();
            for (int a = 0; a < rects.Count; a++)
                for (int b = a + 1; b < rects.Count; b++)
                    if (Shrink(rects[a].Value, .004f).Overlaps(Shrink(rects[b].Value, .004f))) overlaps.Append(" [").Append(rects[a].Key.name).Append(" x ").Append(rects[b].Key.name).Append(']');
            foreach (var t in root.GetComponentsInChildren<TextMeshPro>(false))
            {
                if (t.text.Length == 0 || t.GetComponentInParent<ZineControl>() != null) continue;
                var bounds = t.textBounds;
                if (bounds.size.x <= 0f) continue;
                var r = WallRect(root, t.transform, bounds.min, bounds.max);
                foreach (var kv in rects) if (Shrink(r, .003f).Overlaps(Shrink(kv.Value, .003f))) overlaps.Append(" [text \"").Append(t.text).Append("\" x ").Append(kv.Key.name).Append(']');
            }
            Need(overlaps.Length == 0, what + ": nothing overlaps" + overlaps);
            var list = typeof(R23VrUI).GetField("buttons", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).GetValue(ui) as ICollection;
            Need(list != null && list.Count == 0, what + ": no R23 buttons left (" + (list == null ? -1 : list.Count) + ")");
        }

        static Rect WallRect(Transform root, Transform t, Vector2 min, Vector2 max)
        {
            Vector2 lo = new Vector2(float.MaxValue, float.MaxValue), hi = new Vector2(float.MinValue, float.MinValue);
            foreach (var corner in new[] { new Vector3(min.x, min.y), new Vector3(max.x, min.y), new Vector3(min.x, max.y), new Vector3(max.x, max.y) })
            {
                Vector2 q = root.InverseTransformPoint(t.TransformPoint(corner));
                lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q);
            }
            return Rect.MinMaxRect(lo.x, lo.y, hi.x, hi.y);
        }
        static Rect Shrink(Rect r, float by) { return Rect.MinMaxRect(r.xMin + by, r.yMin + by, r.xMax - by, r.yMax - by); }

        static T Find<T>(string name) where T : Component
        {
            if (ui.ZineWallRoot == null) return null;
            foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<T>(false)) if (c.name == name) return c;
            return null;
        }
        static T FindPrefix<T>(string prefix) where T : Component
        {
            if (ui.ZineWallRoot == null) return null;
            foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<T>(false)) if (c.name.StartsWith(prefix, StringComparison.Ordinal)) return c;
            return null;
        }

        static IEnumerator AimAt(ZineControl c, Vector3 local, bool held, float seconds)
        {
            if (c == null) { Need(false, "control present"); yield break; }
            var origin = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            yield return Wait(seconds, () => { if (c != null) ui.UpdatePointer(1, origin, c.transform.TransformPoint(local) - origin, held); });
        }
        static IEnumerator Tap(ZineControl c)
        {
            yield return AimAt(c, Vector3.zero, false, .05f);
            yield return AimAt(c, Vector3.zero, true, .08f);
            yield return AimAt(c, Vector3.zero, false, .05f);
        }
        /// <summary>A tap on a lane's ◂ (-1) or ▸ (+1) arrow.</summary>
        static IEnumerator TapArrow(ZineLane lane, int direction)
        {
            var local = lane == null ? Vector3.zero : new Vector3(direction > 0 ? lane.Size.x * .46f : lane.Size.x * .02f, 0, 0);
            if (lane != null)
            {
                // The left arrow sits right of the caption: aim between the caption's end and the value.
                var probe = lane.transform.TransformPoint(local);
                for (float x = -lane.Size.x * .5f; x < lane.Size.x * .5f && direction < 0; x += lane.Size.x * .01f)
                    if (lane.ArrowAt(lane.transform.TransformPoint(new Vector3(x, 0, 0))) == -1) { local = new Vector3(x + lane.Size.x * .03f, 0, 0); break; }
            }
            yield return AimAt(lane, local, false, .05f);
            yield return AimAt(lane, local, true, .08f);
            yield return AimAt(lane, local, false, .05f);
            yield return Wait(.15f);
        }
        static IEnumerator Hold(ZineControl c, float seconds)
        {
            yield return AimAt(c, Vector3.zero, false, .05f);
            if (c == null) yield break;
            yield return AimAt(c, Vector3.zero, true, seconds);
            if (c == null) yield break; // a finished tear rebuilds the page
            yield return AimAt(c, Vector3.zero, false, .05f);
        }

        static void Shot(string output, string name)
        {
            foreach (var c in ui.ZineControls) if (c != null) c.Snap();
            V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"));
        }
    }
}
#endif
