#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// THE PIT in the menu: its poster on the home wall, the ten levels, the first start, WANTED, the sheet after a trip and the pause page, each with an
    /// empty, a half way and a full profile, alone, as host and as guest. Same rig as V030ProgressionCapture (board 2.25 m ahead, one eye
    /// of a Quest 3). Also: old profiles load, a checkpoint survives a restart, taps lead where they say.
    /// Run: tools/speed-pit/menu.sh &lt;name&gt; [parts]    parts: empty,half,full,secret,done,pause,room,party,settings,laser,old, 0.5.1: hard,circuit,look,beam,ring,own,pages; or game alone: the real loop, from the poster down and back
    /// </summary>
    [InitializeOnLoad]
    public static partial class V040PitMenuCapture // more parts: V051MenuCapture.cs
    {
        const string Key = "WarpSpeed.V040PitMenuCapture"; const BindingFlags Hidden = BindingFlags.Instance | BindingFlags.NonPublic;
        static V040PitMenuCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-pitMenu"); if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-pitMenu <dir> required"); Directory.CreateDirectory(output);
            foreach (var f in new[] { "success.txt", "error.txt", "report.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            string parts = R23PlayableBuild.Argument("-pitParts") ?? ""; if (parts == "game") { EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false; } else { EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); V020ZineGalleryCapture.DetachTrailSmoke(); }
            SessionState.SetString(Key, output); SessionState.SetString(Key + ".parts", parts); SessionState.SetString(Key + ".old", R23PlayableBuild.Argument("-pitProfiles") ?? ""); EditorApplication.isPlaying = true;
        }

        static readonly Stack<IEnumerator> stack = new Stack<IEnumerator>();
        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, ""); if (output.Length == 0) return;
            bool game = SessionState.GetString(Key + ".parts", "") == "game"; if (game && state == PlayModeStateChange.EnteredPlayMode) { string at = Path.Combine(output, "progress-root"); if (Directory.Exists(at)) Directory.Delete(at, true); Directory.CreateDirectory(at); ProgressionRuntime.RootOverride = at; ProgressionRuntime.Reset(); SpeedComfort.Choose(true); Ashfall.Integration.Playable.Speed.Pit.PitTest.Menu(output, pass => { File.WriteAllText(Path.Combine(output, pass ? "success.txt" : "error.txt"), "game\n"); EditorApplication.isPlaying = false; }); return; }
            if (game && state == PlayModeStateChange.EnteredEditMode) R23PlayableBuild.Xr().InitManagerOnStart = true;
            if (state == PlayModeStateChange.EnteredPlayMode) { stack.Clear(); stack.Push(Capture(output)); EditorApplication.update += Step; }
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2); }
        }
        static void Step()
        {
            bool more = false;
            try { while (stack.Count > 0) { var top = stack.Peek(); if (!top.MoveNext()) { stack.Pop(); continue; } var inner = top.Current as IEnumerator; if (inner != null) { stack.Push(inner); continue; } more = true; break; } }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(SessionState.GetString(Key, ""), "error.txt"), report + "\n" + e); more = false; }
            if (more) return; EditorApplication.update -= Step; stack.Clear(); EditorApplication.isPlaying = false;
        }

        static R23VrUI ui; static Camera eye; static string folder, root; static int failures; static readonly StringBuilder report = new StringBuilder();
        static void Need(bool ok, string what) { report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) failures++; }
        static IEnumerator Wait(float seconds, Action each = null) { float until = Time.realtimeSinceStartup + seconds; do { if (each != null) each(); yield return null; } while (Time.realtimeSinceStartup < until); }
        static void SetPage(R23UiPage page) { typeof(R23VrUI).GetMethod("SetPage", Hidden, null, new[] { typeof(R23UiPage) }, null).Invoke(ui, new object[] { page }); }
        static void Home() { SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); }
        static T Find<T>(string name) where T : ZineControl { foreach (var c in ui.ZineControls) if (c is T && c.name == name) return (T)c; return null; }
        static bool Says(string text) { foreach (var t in ui.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.text == text) return true; return false; }
        static bool Part(string text) { foreach (var q in ui.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (q.text != null && q.text.ToUpperInvariant().Contains(text)) return true; return false; }
        static bool Off<T>(string name) where T : ZineControl { var c = Find<T>(name); return c != null && c.State == ZineState.Disabled; }

        static IEnumerator Aim(ZineControl c, bool held, float seconds) { var from = eye.transform.position + new Vector3(.18f, -.35f, .1f); yield return Wait(seconds, () => { if (c != null) ui.UpdatePointer(1, from, c.transform.position - from, held); }); }
        static IEnumerator Tap(string name) { var c = Find<ZineControl>(name); Need(c != null, "there is " + name); if (c == null) yield break; yield return Aim(c, false, .06f); yield return Aim(c, true, .1f); yield return Aim(c, false, .06f); yield return Wait(.12f); }

        static HashSet<string> looseSizes = new HashSet<string>(); static void Sized(bool ok, string name, string what) { if (!ok && looseSizes.Contains(name)) report.AppendLine("note " + what); else Need(ok, what); }
        static IEnumerator Page(string name, Action open, bool wall = false)
        {
            open(); yield return Wait(.35f); foreach (var c in ui.ZineControls) if (c != null) c.Snap(); V020ZineGalleryCapture.Save(eye, Path.Combine(folder, name + ".png"));
            var sizes = new StringBuilder(); int bad = ui.ZineWallRoot == null ? 1 : ZineSizeCheck.Check(ui.ZineWallRoot, eye.transform.position, sizes, false); Sized(bad == 0, name, name + ": everything big enough (" + bad + ")"); if (bad > 0) report.Append(looseSizes.Contains(name) ? sizes.ToString().Replace("FAIL", "small") : sizes.ToString());
            int cut = 0; string which = ""; var texts = ui.GetComponentsInChildren<TMPro.TextMeshPro>(false);
            foreach (var t in texts) if (t.renderer != null && t.renderer.enabled && t.color.a > .01f && t.text.Length > 0) { bool over = t.isTextTruncated || t.isTextOverflowing || t.textWrappingMode == TMPro.TextWrappingModes.NoWrap && t.rectTransform.rect.width > .01f && t.GetPreferredValues(t.text).x > t.rectTransform.rect.width * 1.01f; if (over || t.text.Contains("MISSING")) { cut++; if (cut < 9) which += " [" + t.text + "]"; } }
            Need(cut == 0, name + ": no text cut off (" + cut + ")" + which); float lowest = 90f, widest = 0f;
            foreach (var c in ui.ZineControls) { if (c == null || !c.isActiveAndEnabled) continue; var b = eye.transform.parent.InverseTransformPoint(c.transform.TransformPoint(new Vector3(0, -c.Size.y * .5f, 0))) - eye.transform.localPosition; lowest = Mathf.Min(lowest, Mathf.Atan2(b.y, new Vector2(b.x, b.z).magnitude) * Mathf.Rad2Deg); var s = c.transform.TransformPoint(new Vector3(Mathf.Sign(c.transform.position.x) * c.Size.x * .5f, 0, 0)) - eye.transform.position; widest = Mathf.Max(widest, Mathf.Abs(Mathf.Atan2(s.x, s.z)) * Mathf.Rad2Deg); }
            Sized(lowest >= -22.01f, name, name + ": nothing to point at below -22 degrees (" + lowest.ToString("0.0") + "; outermost " + widest.ToString("0.0") + ")"); if (wall) Need(ui.HomeWall != null && Find<ZineControl>("Poster target Pit") != null, name + ": the poster hangs on the home wall");
        }

        /// <summary>A profile of its own for every part, as after a fresh start of the game.</summary>
        static void Fresh(string name, int stage) { ProgressionRuntime.RootOverride = Path.Combine(root, name); Directory.CreateDirectory(ProgressionRuntime.RootOverride); ProgressionRuntime.Reset(); SpeedComfort.Choose(true); R23VrUI.PitFixtureProfile(stage); PastPicks(); }
        static void PastPicks() { var s = ProgressionRuntime.Service; for (int i = 0; i < 60; i++) { s.GiveTurn(); if (s.PicksOwed <= 0) return; ProgressionRuntime.Take(ProgressionRuntime.Deal()[0].Id); } }
        static void Room(bool on, bool host, int members = 3)
        {
            if (!on) { ui.SetOnlineRoom(OnlineRoomState.Idle, "", ""); ui.SetLanLobby(R24LanLobbyState.Offline, "", "", new string[0], ""); ui.SetRoomStatus(R26RoomStatus.Offline); return; }
            ui.SetOnlineRoom(OnlineRoomState.RoomCode, "KW7HT9", ""); string[] roster = host ? new[] { "HOST   CORVID_77   T1   (YOU)", "PLAYER   PIXELRAT   T1", "PLAYER   MOTHMOUTH   T1" } : new[] { "HOST   CORVID_77   T1", "PLAYER   PIXELRAT   T1   (YOU)", "PLAYER   MOTHMOUTH   T1" };
            ui.SetLanLobby(host ? R24LanLobbyState.Hosting : R24LanLobbyState.Connected, "Connected", "WARP SPEED FRIENDS", roster, ""); ui.SetRoomStatus(new R26RoomStatus(R26RoomStage.Lobby, host, "forge:amp-sky", "team_respawn", members, 0, 8, 0, 0, 0, false));
        }

        static IEnumerator Capture(string output)
        {
            report.Clear(); failures = 0; folder = output; root = Path.Combine(output, "progress-root"); if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); string parts = SessionState.GetString(Key + ".parts", ""); Func<string, bool> on = p => parts.Length == 0 || ("," + parts + ",").Contains("," + p + ",");
            ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset(); SkyjackTest.LoadCourses(); SpeedComfort.Choose(true);
            var rig = new GameObject("Editor pit menu rig"); eye = V020ZineGalleryCapture.Eye("Pit menu eye", new Color(.10f, .09f, .10f)); eye.transform.SetParent(rig.transform, false); eye.transform.localPosition = new Vector3(0, 1.95f, 0); eye.transform.localRotation = Quaternion.Euler(8f, 0, 0);
            var unlit = Shader.Find("Universal Render Pipeline/Unlit"); var wall = GameObject.CreatePrimitive(PrimitiveType.Quad); wall.transform.position = new Vector3(0, 1.6f, 2.9f); wall.transform.localScale = new Vector3(8f, 5f, 1f); wall.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.16f, .14f, .15f) };
            var anchor = new GameObject("Lobby menu anchor").transform; anchor.position = new Vector3(0, 1.30f, 2.25f); ui = rig.AddComponent<R23VrUI>(); ui.Initialize(eye); ui.MatchStartRequested += delegate { }; ui.SetMenuAnchor(anchor);
            ui.SetMapOptions(new[] { new R23MapOption("forge:amp-sky", "AMP SKY"), new R23MapOption("forge:demo-arena", "QUARRY LIGHT"), new R23MapOption("forge:backstage", "BACKSTAGE") }); ui.BeginLoading("AMP SKY"); yield return null; ui.ShowReady(); ui.SetSelectedMap("forge:amp-sky"); ui.TonightRequested += delegate { }; ui.TapeRequested += delegate { }; ui.GigRequested += delegate { }; SpeedGigs.Runs = g => g.Tier < 3;
            var hand = eye.transform.position + new Vector3(.18f, -.35f, .1f); yield return Wait(5.4f, () => ui.UpdatePointer(1, hand, Vector3.forward, false)); int homes = 0, restarts = 0; ui.MainMenuRequested += delegate { homes++; }; ui.RestartRequested += delegate { restarts++; };
            string gaps = R23VrUI.PitFixtureGaps(); Need(gaps.Length == 0, "every card has a picture and clean words (" + R23VrUI.PitFixtureCards + " cards) " + gaps);

            if (on("empty"))
            {
                Fresh("empty", 0); yield return Page("empty-home", Home, true); Need(R23VrUI.PitFixtureNewcomer && Says("START HERE") && Says("LEVEL 0") && Says("LEARN TO PLAY") && Find<ZineTearTab>("Tear tab GO DOWN") != null, "the wall points a new player to level 0"); Need(R23VrUI.PitFixtureTrip(false) == "on-air 0 1", "and its tab starts level 0, room 1, MEDIUM (" + R23VrUI.PitFixtureTrip(false) + ")"); Need(R23VrUI.PitFixtureOpen == "01", "levels 0 and 1 are open from the start (" + R23VrUI.PitFixtureOpen + ")");
                { var over = Find<ZineControl>("Poster target Records"); yield return Aim(over, false, .7f); yield return Page("first-look-aside", () => { }); var shade = over == null ? null : over.transform.parent.Find("Shade"); Need(shade != null && !shade.GetComponent<Renderer>().enabled, "the shade goes when one points at another poster"); yield return Tap("Poster target Records"); Need(Find<ZineControl>("Poster target Pit") == null, "and that poster still opens"); yield return Tap("Chip BACK"); Need(Says("START HERE"), "back on the wall level 0 still waits"); }
                R23VrUI.PitFixturePoint(0, 4); yield return Page("first-half-way", Home, true); Need(Says("CONTINUE LEVEL 0") && Says("START HERE"), "half way through level 0 the wall leads back to it"); yield return Tap("Chip LEARN LATER"); yield return Page("first-waved-away", () => { }, true); Need(!R23VrUI.PitFixtureNewcomer && !Says("START HERE"), "waved away once, it hangs as for everybody"); ProgressionRuntime.Reset(); Home(); yield return Wait(.2f); Need(!Says("START HERE"), "also after a restart of the game");
                Fresh("empty2", 0); Home(); R23VrUI.PitFixtureReport(4); yield return Page("first-beaten", Home); Need(Says("LEVEL CLEAR") && Find<ZineTearTab>("Tear tab PIT ON") != null, "level 0 beaten: the sheet, and the way on"); yield return Tap("Chip BACK"); PastPicks(); NoGift(); yield return Page("first-beaten-home", Home, true); Need(!Says("START HERE") && R23VrUI.PitFixtureTrip(false).StartsWith("lost-and-found"), "then the wall shows level 1"); Fresh("empty3", 0); Home();
                for (int i = 0; i < 12; i++) { yield return Tap("Chip OWN RULES"); yield return Tap("Sticker MODE"); yield return Tap("Chip BACK"); string cut = ""; foreach (var t in ui.HomeWall.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.isTextTruncated || t.isTextOverflowing) cut += " [" + t.text + "]"; if (cut.Length > 0) Need(false, "QUICK MATCH, every mode fits:" + cut); if (i == 3) yield return Page("empty-home-mode", () => { }, true); }
                yield return Tap("Poster target Pit"); yield return Page("empty-floors", () => { }); { int ten = 0; for (int i = 0; i < 10; i++) if (Find<ZineControl>("Poster target Level " + i) != null) ten++; Need(ten == 10 && Says("BEAT LEVEL 3"), "all ten levels hang there, the locked ones say what opens them (" + ten + ")"); } Need(Find<ZineTearTab>("Tear tab GO DOWN") != null && Find<ZineTearTab>("Tear tab GO DOWN").State != ZineState.Disabled, "GO DOWN is open");
                yield return Tap("Poster target Level 1"); Need(!Off<ZineTearTab>("Tear tab GO DOWN"), "level 1 is open too"); yield return Tap("Poster target Level 2"); yield return Page("empty-level-2", () => { }); Need(Off<ZineTearTab>("Tear tab GO DOWN"), "level 2 is locked until level 1 is beaten");
                yield return Tap("Poster target Level 4"); yield return Page("empty-level-4", () => { }); Need(Off<ZineTearTab>("Tear tab GO DOWN"), "the tour is locked until level 3 is beaten");
                yield return Tap("Chip WANTED"); yield return Page("empty-wanted", () => { }); Need(Says("NOT BEATEN YET") && !Says("SUNNY") && !Says("ODD SOCK"), "nobody is named before you met them");
            }
            if (on("half"))
            {
                Fresh("half", 1); yield return Page("half-home", Home, true); yield return Page("half-floors", () => ui.OpenPit(-1)); Need(Find<ZineTearTab>("Tear tab CONTINUE") != null, "CONTINUE stands on the floor you are on");
                yield return Tap("Chip START OVER"); yield return Tap("Level EASY"); yield return Tap("Chip START OVER"); yield return Page("half-start-over", () => { }); Need(Says("SURE? FROM ROOM 1"), "START OVER asks once more");
                yield return Tap("Poster target Level 1"); yield return Page("half-level-1", () => { }); yield return Tap("Poster target Level 0"); yield return Page("half-level-0", () => { }); Need(!Off<ZineTearTab>("Tear tab GO DOWN") && !R23VrUI.PitFixtureNewcomer, "somebody from an older version may play level 0, and is not pushed"); yield return Page("half-wanted-1", () => ui.OpenWanted(1, "brollybat")); yield return Page("half-wanted-2", () => ui.OpenWanted(2, null)); yield return Tap("Poster target cordonbleugh"); Need(Says("NOT BEATEN YET") && !Says("BLEUGH"), "a dark card keeps its secret"); yield return Tap("Wanted level 3"); yield return Tap("Chip BACK"); Need(Find<ZineControl>("Poster target Level 1") != null, "BACK leads from WANTED to the levels"); yield return Tap("Chip BACK"); Need(Find<ZineControl>("Poster target Pit") != null, "and home");
                string before = R23VrUI.PitFixtureTrip(false); ProgressionRuntime.Reset(); string after = R23VrUI.PitFixtureTrip(false); Need(before == "death-by-catering 4 2" && after == before, "a checkpoint survives a restart of the game (" + before + " / " + after + ")");
            }
            if (on("full"))
            {
                Fresh("full", 2); yield return Page("full-home", Home, true); yield return Page("full-floors", () => ui.OpenPit(-1)); string[] chosen = { "hotair", "baggageclaim", "colonelkernel", "bighush" }; for (int f = 0; f < 4; f++) { int floor = f; yield return Page("full-level-" + f, () => ui.OpenPit(floor)); yield return Page("full-wanted-" + f, () => ui.OpenWanted(floor, chosen[floor])); }
                string[] stars = { "angler", "supernova" }; for (int f = 4; f < R23VrUI.PitFixtureFloors; f++) { int floor = f; yield return Page("full-level-" + f, () => ui.OpenPit(floor)); yield return Page("full-wanted-" + f, () => ui.OpenWanted(floor, floor - 4 < stars.Length ? stars[floor - 4] : null)); }
                R23VrUI.PitFixturePoint(1, 9); R23VrUI.PitFixturePoint(3, 9); yield return Page("full-point-1", () => ui.OpenPit(1)); yield return Page("full-point-3", () => ui.OpenPit(3));
            }
            if (on("secret") && R23VrUI.PitFixtureFloors > 9)
            {
                Fresh("secret", 3); yield return Page("secret-home", Home, true); yield return Page("secret-floors", () => ui.OpenPit(-1)); Need(!Part("SWEET"), "the last stop has no name before level 8 is beaten"); string much = R23VrUI.PitFixtureCards.ToString();
                yield return Tap("Poster target Level 9"); yield return Page("secret-level-9", () => { }); Need(Off<ZineTearTab>("Tear tab GO DOWN") && Says("?") && !Part("SWEET") && !Part("GO HOME"), "it is locked, and still nobody says what it is");
                yield return Tap("Chip WANTED"); yield return Page("secret-wanted", () => { }); Need(Find<ZineControl>("Wanted level 8") != null && Find<ZineControl>("Wanted level 9") == null && Part("BLOCK PARTY"), "WANTED has no page for it");
                yield return Page("secret-wanted-9", () => ui.OpenWanted(9, null)); Need(!Part("SWEET") && !Part("DUST"), "not even for whoever asks for it");
                R23VrUI.PitFixtureBeat(8); yield return Page("secret-open", () => ui.OpenPit(9)); Need(Part("SWEET") && !Off<ZineTearTab>("Tear tab GO DOWN"), "level 8 beaten: it has a name, and one can go"); yield return Tap("Chip WANTED"); yield return Page("secret-open-wanted", () => { }); Need(Find<ZineControl>("Wanted level 9") != null && R23VrUI.PitFixtureCards.ToString() != much, "and faces to find");
            }
            if (on("done"))
            {
                Fresh("done", 1); ProgressionRuntime.Service.Profile.KeepPit("death-by-catering", null); R23VrUI.PitFixtureReport(0); yield return Page("done-floor", Home); Need(!R23VrUI.PitFixtureWaiting && Find<ZineTearTab>("Tear tab PIT ON") != null, "the sheet opens by itself, once"); yield return Tap("Chip WANTED"); yield return Tap("Chip BACK"); Need(Find<ZineTearTab>("Tear tab PIT ON") != null, "BACK leads from WANTED to the results"); yield return Tap("Chip BACK");
                Fresh("done1", 1); R23VrUI.PitFixtureReport(1); yield return Page("done-home", Home); Fresh("done2", 2); R23VrUI.PitFixtureReport(2); yield return Page("done-all", Home); Fresh("done3", 0); R23VrUI.PitFixtureReport(3); yield return Page("done-nothing", Home);
            }
            if (on("pause"))
            {
                Fresh("pause", 1); yield return Page("pause-alone", () => ui.PitFixturePause(2, 4)); foreach (string gone in new[] { "Chip RACK", "Chip MAP", "Chip TEAMS", "Chip RULES" }) Need(Find<ZineControl>(gone) == null, "no " + gone + " down there"); yield return Tap("Chip RESTART ROOM"); Need(restarts == 1, "RESTART ROOM asks the loop once (" + restarts + ")");
                yield return Page("pause-home", () => ui.PitFixturePause(2, 4, true)); Need(homes == 0, "HOME asks first"); yield return Page("pause-first-room", () => ui.PitFixturePause(1, 0)); Room(true, true); yield return Page("pause-host", () => ui.PitFixturePause(1, 5)); yield return Page("pause-host-home", () => ui.PitFixturePause(1, 5, true)); Room(true, false); yield return Page("pause-guest", () => ui.PitFixturePause(1, 5)); Need(Off<ZineChip>("Chip RESTART ROOM"), "a guest cannot restart the room"); yield return Page("pause-guest-home", () => ui.PitFixturePause(1, 5, true)); Room(false, false); ui.PitFixturePause(-1, 0); Home();
            }
            if (on("room"))
            {
                Fresh("room", 1); Room(true, true); yield return Page("room-host", () => { ui.ShowReady(); ui.OpenFriends(); }); yield return Tap("Room pit"); yield return Page("room-host-floors", () => { }); Need(Find<ZineTearTab>("Tear tab CONTINUE") != null && Find<ZineTearTab>("Tear tab CONTINUE").State != ZineState.Disabled, "the host continues for everybody");
                yield return Tap("Chip BACK"); Room(true, false); yield return Page("room-guest", () => { ui.ShowReady(); ui.OpenFriends(); }); yield return Tap("Room pit"); yield return Page("room-guest-floors", () => { }); Need(Off<ZineTearTab>("Tear tab CONTINUE") && Off<ZineChip>("Level HARD") && Find<ZineChip>("Chip START OVER") == null, "a guest sees that the host picks"); R23VrUI.PitFixtureReport(0); yield return Page("room-guest-done", Home); Need(Off<ZineTearTab>("Tear tab PIT ON"), "after a trip the host picks again"); Room(false, false); ui.PitFixtureWall(); Home();
            }
            if (on("party"))
            {
                Fresh("party0", 0); yield return Page("party-locked", () => ui.OpenPit(R23VrUI.PitFixtureParty)); Need(Off<ZineTearTab>("Tear tab GO DOWN") && Find<ZineControl>("Poster target Party") != null, "THE AFTERPARTY waits for level 1");
                Fresh("party1", 1); yield return Page("party-first", () => ui.OpenPit(R23VrUI.PitFixtureParty)); Need(Find<ZineTearTab>("Tear tab GO DOWN") != null && !Off<ZineTearTab>("Tear tab GO DOWN"), "after level 1 it is open"); yield return Tap("Poster target Level 1"); yield return Tap("Poster target Party"); Need(Says("NONE YET"), "its poster opens its own panel");
                string was = ""; bool twice = false; for (int i = 0; i < 40; i++) { string now = R23VrUI.PartyFixtureTrip(2); if (now == was) twice = true; was = now; ProgressionRuntime.Service.Profile.PartyBand = int.Parse(now.Split(' ')[1]); } Need(!twice && was.StartsWith("after-party ") && was.EndsWith(" 2"), "never the same line-up twice (" + was + ")");
                Fresh("party2", 2); R23VrUI.PartyFixture(-1); yield return Page("party-best", () => ui.OpenPit(R23VrUI.PitFixtureParty)); yield return Page("party-floors", () => ui.OpenPit(2)); yield return Tap("Poster target Party"); yield return Tap("Level HARD"); yield return Page("party-hard", () => { });
                for (int k = 0; k < 3; k++) { Fresh("partydone" + k, 1); R23VrUI.PartyFixture(k); yield return Page("party-done-" + k, Home); Need(!R23VrUI.PitFixtureWaiting && Find<ZineTearTab>("Tear tab PIT ON") != null, "the evening's sheet opens by itself, once"); } yield return Tap("Chip WANTED"); yield return Tap("Chip BACK"); Need(Find<ZineTearTab>("Tear tab PIT ON") != null, "BACK leads from WANTED to the evening"); yield return Tap("Chip BACK");
                Fresh("partypause", 1); yield return Page("party-pause", () => ui.PartyFixturePause(false)); yield return Page("party-pause-home", () => ui.PartyFixturePause(true)); Room(true, false); yield return Page("party-guest", () => { ui.ShowReady(); ui.OpenPit(R23VrUI.PitFixtureParty); }); Need(Off<ZineTearTab>("Tear tab GO DOWN"), "a guest waits for the host"); Room(true, true); yield return Page("party-host", () => { ui.ShowReady(); ui.OpenPit(R23VrUI.PitFixtureParty); }); Need(!Off<ZineTearTab>("Tear tab GO DOWN"), "the host takes everybody in"); Room(false, false); ui.PitFixturePause(-1, 0); Home();
            }
            if (on("settings"))
            {
                // 0.4.1: PIT WALK SPEED after WALK SPEED, on whichever page of MOVEMENT they are.
                Fresh("settings", 1); bool row = false; for (int k = 0; k < 3; k++) { int lanes = k; yield return Page("settings-" + k, () => { SetPage(R23UiPage.Ready); typeof(R23VrUI).GetField("settingsTab", Hidden).SetValue(ui, 1); typeof(R23VrUI).GetField("settingsLanePage", Hidden).SetValue(ui, lanes); SetPage(R23UiPage.Settings); }); row |= Says("PIT WALK SPEED"); } Need(row, "the settings have PIT WALK SPEED"); ui.PitFixtureWall(); Home();
            }
            if (on("laser"))
            {
                // 0.4.1 ("the laser is hidden behind the menu"): both hands point at the sheet while the picture is taken.
                Fresh("laser", 1); ui.PitFixtureWall(); var pages = new Dictionary<string, Action> { { "home", Home }, { "pit", () => ui.OpenPit(2) }, { "wanted", () => ui.OpenWanted(2, null) }, { "settings", () => { SetPage(R23UiPage.Ready); SetPage(R23UiPage.Settings); } } };
                foreach (var page in pages)
                {
                    page.Value(); yield return Wait(.35f); foreach (var c in ui.ZineControls) if (c != null) c.Snap(); var from = new[] { eye.transform.position + new Vector3(-.2f, -.4f, .15f), eye.transform.position + new Vector3(.2f, -.4f, .15f) }; bool hit = false;
                    ZineControl left = null, right = null; foreach (var c in ui.ZineControls) if (c != null && c.isActiveAndEnabled) { if (left == null || c.transform.position.x < left.transform.position.x) left = c; if (right == null || c.transform.position.x > right.transform.position.x) right = c; }
                    yield return Wait(.2f, () => { hit = ui.UpdatePointer(0, from[0], left.transform.position - from[0], false) & ui.UpdatePointer(1, from[1], right.transform.position - from[1], false); }); V020ZineGalleryCapture.Save(eye, Path.Combine(folder, "laser-" + page.Key + ".png"));
                    int seen = 0; foreach (var line in ui.GetComponentsInChildren<LineRenderer>(false)) if (line.enabled && line.name.Contains("hand laser")) seen++; Need(hit && seen == 2, "laser on " + page.Key + " (" + seen + " beams)");
                }
                ui.PitFixtureWall(); Home();
            }
            if (on("old"))
            {
                string old = SessionState.GetString(Key + ".old", ""); var files = Directory.Exists(old) ? Directory.GetFiles(old, "*.json") : new string[0]; Need(files.Length > 0, "old profiles to try (" + files.Length + ")"); int n = 0;
                foreach (var file in files) { string at = Path.Combine(root, "old" + n++); Directory.CreateDirectory(Path.Combine(at, "progress")); File.Copy(file, Path.Combine(at, "progress", "profile.json"), true); ProgressionRuntime.RootOverride = at; ProgressionRuntime.Reset(); var p = ProgressionRuntime.Service.Profile; long xp = p.Xp; PastPicks(); Need(xp > 0 && ProgressionRuntime.Store.LoadedFrom != "fresh", Path.GetFileName(file) + " loads (" + xp + " XP, from " + ProgressionRuntime.Store.LoadedFrom + ")"); if (n == files.Length) yield return Page("old-home", () => { ui.PitFixtureWall(); Home(); }, true); else { Home(); yield return null; } ui.OpenPit(-1); yield return null; ui.OpenWanted(2, null); yield return null; R23VrUI.PitFixtureProfile(1); ProgressionRuntime.Reset(); Need(ProgressionRuntime.Service.Profile.Xp >= xp && R23VrUI.PitFixtureTrip(false).StartsWith("death-by-catering 4"), "and keeps its XP and a new checkpoint"); }
            }
            yield return More(on); File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString()); File.WriteAllText(Path.Combine(output, failures == 0 ? "success.txt" : "error.txt"), failures + " failures\n");
        }
    }
}
#endif
