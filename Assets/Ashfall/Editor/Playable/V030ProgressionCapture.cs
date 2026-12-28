#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Collections;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Stats;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0 M1 (spec section 13, interface captures): the production home wall with the TOUR banner at levels 1, 7 and 30,
    /// the setlist, map picker and GEAR sheet with locks and NEW stamps, and the results tally with a level-up. Same rig as
    /// the old home wall capture (board 2.25 m ahead, Quest 3 per-eye resolution). The profile lives in &lt;output&gt;/progress-root.
    /// Checks: ZineSizeCheck on the wall, nothing pointable below -22 degrees, locked items not pickable, the tally drawn.
    /// Run: -executeMethod Ashfall.Editor.Playable.V030ProgressionCapture.Run -progressionOutput &lt;dir&gt; [-progressionOnly room]
    /// room: only RECORD 4 and the pages of a room that races (V040RoomCapture.cs).
    /// </summary>
    [InitializeOnLoad]
    public static partial class V030ProgressionCapture
    {
        const string Key = "WarpSpeed.V030ProgressionCapture";
        static V030ProgressionCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-progressionOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-progressionOutput <dir> required");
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
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseString(Key);
                EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2);
            }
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
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); more = false; }
            if (more) return;
            EditorApplication.update -= Step; stack.Clear();
            EditorApplication.isPlaying = false;
        }

        static R23VrUI ui;
        static Camera eye;
        static readonly StringBuilder report = new StringBuilder();
        static int failures; static string folder;
        static void Need(bool ok, string what) { report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) failures++; Debug.Log("PROGRESSION CAPTURE " + (ok ? "ok   " : "FAIL ") + what); }

        static IEnumerator Wait(float seconds, Action each = null)
        {
            float until = Time.realtimeSinceStartup + seconds;
            while (Time.realtimeSinceStartup < until) { if (each != null) each(); yield return null; }
        }

        /// <summary>Every pick the profile has earned, as if a match lay between each two.</summary>
        static void TakeAll()
        {
            var s = ProgressionRuntime.Service;
            for (int guard = 0; guard < 60; guard++) { s.GiveTurn(); if (s.PicksOwed <= 0) return; ProgressionRuntime.Take(ProgressionRuntime.Deal()[0].Id); }
        }

        static void SetLevel(int level, long extra)
        {
            var s = ProgressionRuntime.Service;
            s.Profile.Xp = s.Catalog.TotalFor(level) + extra;
            s.CatchUp();
            ProgressionRuntime.Save();
        }

        /// <summary>The BACK chips call the same private SetPage.</summary>
        static void SetPage(R23UiPage page)
        {
            typeof(R23VrUI).GetMethod("SetPage", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic, null, new[] { typeof(R23UiPage) }, null).Invoke(ui, new object[] { page });
        }

        /// <summary>Opens a page, takes its picture and checks sizes and reach.</summary>
        static IEnumerator Page(string name, Action open)
        {
            open(); yield return Wait(.5f); Shot(folder, name); CheckSheet(name);
        }

        static IEnumerator Home(string output, string name, int level)
        {
            SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); // always the wall itself, not the page that was open on it
            
            yield return Wait(.4f);
            Need(ui.HomeWall != null && ui.HomeWall.Find("Tour banner") != null, name + ": TOUR banner on the home wall");
            Need(ProgressionRuntime.Service.Level == level, name + ": profile at level " + level + " (" + ProgressionRuntime.Service.Level + ")");
            Shot(output, name);
            CheckWall(name);
        }

        static IEnumerator Capture(string output)
        {
            report.Clear(); failures = 0; folder = output;
            string root = Path.Combine(output, "progress-root");
            if (Directory.Exists(root)) Directory.Delete(root, true);
            Directory.CreateDirectory(root);
            ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset(); SkyjackTest.LoadCourses();

            var rig = new GameObject("Editor home wall rig");
            eye = V020ZineGalleryCapture.Eye("Home wall eye", new Color(.10f, .09f, .10f));
            eye.transform.SetParent(rig.transform, false);
            eye.transform.localPosition = new Vector3(0, 1.95f, 0);
            eye.transform.localRotation = Quaternion.Euler(8f, 0, 0);
            var unlit = Shader.Find("Universal Render Pipeline/Unlit");
            var wall = GameObject.CreatePrimitive(PrimitiveType.Quad);
            wall.transform.position = new Vector3(0, 1.6f, 2.9f); wall.transform.localScale = new Vector3(8f, 5f, 1f);
            wall.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.16f, .14f, .15f) };
            var floor = GameObject.CreatePrimitive(PrimitiveType.Quad);
            floor.transform.position = new Vector3(0, 0, 2f); floor.transform.localScale = new Vector3(8f, 8f, 1f); floor.transform.rotation = Quaternion.Euler(90, 0, 0);
            floor.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.09f, .08f, .09f) };
            var anchor = new GameObject("Lobby menu anchor").transform;
            anchor.position = new Vector3(0, 1.30f, 2.25f);

            ui = rig.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.MatchStartRequested += delegate { }; // stands in for the game loop, so PLAY NOW looks the way players see it
            ui.SetMenuAnchor(anchor);
            ui.SetMapOptions(new[] { new R23MapOption("forge:amp-sky", "AMP SKY"), new R23MapOption("forge:demo-arena", "QUARRY LIGHT"),
                new R23MapOption("forge:screamline", "SCREAMLINE"), new R23MapOption("forge:starwell", "STARWELL"), new R23MapOption("forge:shaft", "SHAFT"),
                new R23MapOption("forge:cloudweir", "CLOUDWEIR"), new R23MapOption("forge:backstage", "BACKSTAGE") });
            ui.BeginLoading("AMP SKY");
            yield return null;
            ui.ShowReady();
            ui.SetSelectedMap("forge:amp-sky");
            
            var hand = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            yield return Wait(5.4f, () => ui.UpdatePointer(1, hand, Vector3.forward, false));

            ui.TonightRequested += delegate { }; ui.TapeRequested += delegate { }; ui.GigRequested += delegate { };
            SpeedGigs.Runs = g => g.Tier < 3;
            var service = ProgressionRuntime.Service; var profile = service.Profile;

            if (R23PlayableBuild.Argument("-progressionOnly", "") == "room") { SpeedComfort.Choose(true); SetLevel(30, 1200); TakeAll(); yield return RoomPages(); Report(output); yield break; }
            if (R23PlayableBuild.Argument("-progressionOnly", "") == "toybox") { SpeedComfort.Choose(true); SetLevel(30, 1200); TakeAll(); yield return Page("toybox", () => ui.OpenToybox()); Report(output); yield break; }

            // 0. The one question before anything else.
            PlayerPrefs.DeleteKey("speed.comfort"); SpeedComfort.Forget();
            yield return Page("comfort", () => { SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); });
            Need(FindText(ui.transform, "HOW DO YOU WANT TO FLY?"), "The comfort question comes first");
            SpeedComfort.Choose(true);

            // 1. A new player: level 1, the default mode is DEATHMATCH.
            Need(service.Level == 1 && ProgressionRuntime.Store.LoadedFrom == "fresh", "Fresh profile at level 1");
            Need(R23VrUI.DefaultPresetId == "team_respawn", "A new player starts on DEATHMATCH (" + R23VrUI.DefaultPresetId + ")");
            yield return Home(output, "home-level-01", 1);
            Need(ProgressionRuntime.IsMapUnlocked(ui.SelectedMapId), "QUICK MATCH offers a map that is open at level 1 (" + ui.SelectedMapId + ")");
            if (Ashfall.Integration.Playable.Builder.R26Builder.Instance != null) Need(FindStamp(ui.HomeWall, "LEVEL 6"), "BUILD stamped LEVEL 6 while locked");
            else report.AppendLine("skip BUILD (no builder in the capture scene)");

            yield return Page("setlist-level-01", () => ui.OpenMatchRules());
            Need(LockedCount<ZineSticker>("Sticker ") >= 3, "Setlist: modes locked at level 1 (" + LockedCount<ZineSticker>("Sticker ") + ")");

            yield return Page("maps-level-01", () => ui.OpenMaps());
            int mapCards = 0, mapsGated = 0;
            foreach (var c in ui.ZineControls) if (c != null && c is ZinePhotoCard && c.name.StartsWith("Map card ", StringComparison.Ordinal)) { mapCards++; if (!ProgressionRuntime.IsMapUnlocked(c.name.Substring(9))) mapsGated++; }
            Need(mapCards > 2 && LockedCount<ZinePhotoCard>("Map card ") == mapsGated && mapsGated >= mapCards - 2,
                "Maps: all but the two starting maps locked at level 1 (" + LockedCount<ZinePhotoCard>("Map card ") + " of " + mapCards + ")");

            yield return Page("gear-level-01", () => ui.OpenWeapons());
            int lockedGuns = LockedCount<ZinePhotoCard>("Gear card ");
            Need(lockedGuns > 0, "GEAR: locked guns shown (" + lockedGuns + ")");
            yield return Page("gliders-level-01", () => ui.OpenGliders());
            Need(LockedCount<ZinePhotoCard>("Glider card ") == 9, "GLIDERS: nine locked at level 1, four of them from THE PIT (" + LockedCount<ZinePhotoCard>("Glider card ") + ")");

            // 2. A tally that levels up: the pick opens by itself on the wall, and nowhere before.
            profile.Xp = service.Catalog.TotalFor(3) - 300; service.CatchUp(); ProgressionRuntime.Save();
            var e = new ProgressionEvent { Kind = ProgressionEvent.Match, Mode = "team_respawn", Place = "map:amp-sky", Seconds = 480, ActiveSeconds = 470, Finished = true, Opponents = 6, Difficulty = "hard", Win = true, Assists = 3, SpeedKills = 2, HeadshotKills = 1, StreaksEarned = 1, MultiKills = 2 };
            for (int i = 0; i < 9; i++) e.AddKill("mk18");
            var award = ProgressionRuntime.Award(e);
            Need(award != null && award.LeveledUp && award.Opened.Count > 0, "Tally fixture levels up and opens things");
            ui.SetResultsTally(award);
            ui.SetPlaying(); yield return Wait(.2f);
            ui.SetLocalMatchLifeState("dead", 0f, true); yield return Wait(.5f);
            Shot(output, "results-tally");
            Need(FindText(ui.transform, "+" + award.Total.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture) + " XP"), "Results sheet shows the XP total");
            ui.SetLocalMatchLifeState(null, 0f); ui.SetResultsTally(null); yield return Wait(.3f);
            SetPage(R23UiPage.Ready); yield return Wait(.32f); Shot(output, "picks-slapping", false);
            yield return Wait(1.2f); Shot(output, "picks");
            int owed = service.PicksOwed; Need(owed == 1, "One pick on the table, however many levels it was (" + owed + " at level " + service.Level + ")");
            int offered = 0; foreach (var c in ui.ZineControls) if (c != null && c.name.StartsWith("Pick ", StringComparison.Ordinal)) offered++;
            Need(offered == 3, "Three cards on the table (" + offered + ")");
            ui.TakePick(0); yield return Wait(.9f); Shot(output, "pick-taken");
            Need(service.PicksOwed == 0 && service.Level > 2, "The next one waits for the next match or race");
            typeof(R23VrUI).GetField("picksLater", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).SetValue(ui, true);
            yield return Home(output, "home-pick-waiting", service.Level);

            // 3. Some way in: races flown, a rival who wants you, gigs, patches.
            SetLevel(7, 740);
            TakeAll();
            profile.BookRace("soundhole", 2, 342.18, 108.44, 330); profile.BookTrial("soundhole", 103.21);
            for (int i = 0; i < 5; i++) profile.BookRival("TREBLE", i != 1); profile.BookRival("BASS", false);
            profile.BookGig("first_night", true, 7); profile.BookGig("noise_complaint", true, 3); profile.Beat("conductor");
            foreach (var id in new[] { "terminal_velocity", "paper_plane", "icarus", "podium", "winner", "warp_core", "drive_by", "mosh", "road_crew", "low_pass", "top_of_the_bill" }) profile.AddCounter("patch:" + id, 1);
            profile.AddCounter("groove_m", 3170); service.CatchUp(); ProgressionRuntime.Save();
            yield return Home(output, "home-level-07", 7);
            Need(FindText(ui.HomeWall, "COME ALONE"), "A rival's challenge hangs on the banner");
            yield return Page("gear-level-07", () => ui.OpenWeapons());
            Need(LockedCount<ZinePhotoCard>("Gear card ") < lockedGuns, "GEAR: fewer locks at level 7");
            yield return Page("rack-level-07", () => ui.OpenRackNow());
            Need(ui.RackOpen && FindText(ui.transform, "THE RACK"), "THE RACK opens from the wall");
            yield return Page("records-1", () => ui.OpenRecords(1));
            yield return Page("records-2", () => ui.OpenRecords(2));
            yield return Page("circuit", () => ui.OpenCircuit("noise_complaint"));
            yield return Page("circuit-boss", () => ui.OpenCircuit("riot"));
            yield return Page("jacket", () => ui.OpenJacket(null));
            yield return Page("jacket-earned", () => ui.OpenJacket("icarus"));
            yield return Page("toybox", () => ui.OpenToybox());
            yield return Page("mixtape", () => ui.OpenMixtape(Mixtape.Read("R|soundhole;B|forge:backstage;L|forge:amp-sky|katanas")));
            profile.SetNote("champion", "BASS"); yield return Page("mixtape-five", () => ui.OpenMixtape(Mixtape.Read("R|ghost-train;B|forge:no-vacancy;L|forge:amp-sky|katanas;R|tape-deck;F|forge:backstage")));

            // The new STATS sheet with nothing on it, then with a few nights of playing behind it.
            yield return Page("stats-empty", () => ui.StatsFixture(new List<R26StatsMatch>(), 0, false));
            yield return Page("stats-empty-guns", () => ui.StatsFixture(new List<R26StatsMatch>(), 2, false));
            profile.AddCounter("kills", 1284); profile.AddCounter("deaths", 733); profile.AddCounter("speed_kills", 318); profile.AddCounter("headshot_kills", 402); profile.AddCounter("streaks_earned", 57);
            profile.AddCounter("gold_rings", 146); profile.AddCounter("warps", 88); profile.AddCounter("race_wins", 21); profile.AddCounter("podiums", 34); profile.AddCounter("wins", 40); profile.AddCounter("races_finished", 41);
            profile.MaxCounter("top_speed", 84); profile.MaxCounter("longest_glide", 1260); profile.MaxCounter("low_pass", 212); profile.MaxCounter("biggest_climb", 97); profile.AddCounter("active_seconds", 41000);
            profile.AddMastery("mk18", 640); profile.AddMastery("awp", 130);
            var log = StatsLog();
            string[] tabs = { "me", "races", "guns", "matches", "session" };
            for (int i = 0; i < tabs.Length; i++) { int tab = i; yield return Page("stats-" + tabs[i], () => ui.StatsFixture(log, tab, false)); }
            yield return Page("stats-score-sheet", () => ui.StatsFixture(log, 3, true));
            var settingsTab = typeof(R23VrUI).GetField("settingsTab", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            yield return Page("settings-sound", () => { settingsTab.SetValue(ui, 0); SetPage(R23UiPage.Settings); });
            yield return Page("settings-move", () => { settingsTab.SetValue(ui, 1); SetPage(R23UiPage.Ready); SetPage(R23UiPage.Settings); });
            Need(FindText(ui.transform, "FLYING VIEW"), "STEADY / FULL SEND can be changed later");

            // 4. Level 30: everything open.
            SetLevel(30, 1200); TakeAll();
            yield return Home(output, "home-level-30", 30);
            Need(service.Next() == null, "Level 30 opens everything");
            yield return Page("rack-level-30", () => { SetPage(R23UiPage.Ready); ui.OpenRackNow(); });
            yield return Page("rack-taken", () => ui.RackTake("ump", 0));
            Need(SpeedStartingLoadout.Primary == "ump", "One tap on the rack changes the kit (" + SpeedStartingLoadout.Primary + ")");
            yield return Page("gliders-level-30", () => ui.OpenGliders());
            // The wardrobe the game itself hands over (R23PlayableLoop), one of them worn.
            var styles = (Ashfall.Integration.Playable.Appearance.R23AppearanceStyle[])typeof(R23VrUI).Assembly.GetType("Ashfall.Integration.Playable.Appearance.R23OriginalOutfits")
                .GetMethod("Choices", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, null);
            var looks = new List<R23AppearanceOption>(); foreach (var s in styles) looks.Add(new R23AppearanceOption(s.Id, s.Label, true, s.SourceIndex));
            ui.SetAppearanceOptions(looks); ui.SetAppearanceStatus(looks[4].Id, false);
            yield return Page("outfits-level-30", () => ui.OpenAppearance());
            yield return Page("settings-you", () => { ProgressionRuntime.Service.Profile.SetNote("tag_patch", null); settingsTab.SetValue(ui, 5); SetPage(R23UiPage.Ready); SetPage(R23UiPage.Settings); });
            yield return Page("settings-you-patch", () => { foreach (var patch in ProgressionRuntime.Service.Catalog.Patches) if (ProgressionRuntime.Service.PatchEarned(patch.Id)) { ProgressionRuntime.Service.Profile.SetNote("tag_patch", patch.Id); break; } SetPage(R23UiPage.Ready); SetPage(R23UiPage.Settings); });
            yield return RoomPages();
            Report(output);
        }

        static void Report(string output)
        {
            File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "progression capture " + report.ToString().Split('\n').Length + " checks\n");
            else File.WriteAllText(Path.Combine(output, "error.txt"), failures + " failures\n" + report);
        }

        /// <summary>Eighteen matches on four maps, a dozen guns, one bot who has it in for you.</summary>
        static List<R26StatsMatch> StatsLog()
        {
            var list = new List<R26StatsMatch>(); var rng = new System.Random(30);
            string[] maps = { "AMP SKY", "QUARRY LIGHT", "SCREAMLINE", "BACKSTAGE" }, modes = { "Offline Deathmatch", "Offline Free for all", "Team revive", "Waves" }, ids = { "team_respawn", "free_for_all", "revive", "waves" };
            string[] guns = { "mk18", "awp", "drum12", "xbow", "lever", "gl40", "m1014", "cx4", "katana" }, bots = { "TREBLE", "REED", "BASS", "TENOR", "ALTO", "WOLFGANG VON LONGNAME" };
            for (int i = 0; i < 18; i++)
            {
                int mode = i % 4, kills = 4 + rng.Next(28);
                var m = new R26StatsMatch { MatchId = "fixture-" + i, MapName = maps[rng.Next(4)], ModeName = modes[mode], Mode = ids[mode], Teams = mode == 1 ? 0 : 2, Round = 7, Completed = i != 5, Duration = 200 + rng.Next(400), StartedUtc = "2026-12-20T20:00:00Z", EndedUtc = "2026-12-2" + rng.Next(1, 3) + "T2" + rng.Next(0, 3) + ":1" + rng.Next(10) + ":00Z" };
                var me = new R26StatsPlayer { Actor = "player", Name = "SLAMDANCER", Kills = kills, Deaths = 3 + rng.Next(16), Outcome = i % 3 == 0 ? "loss" : "win", Placement = 1 + i % 3, NemesisName = "REED", NemesisKills = 1 + rng.Next(3), RevivesGiven = rng.Next(3) };
                for (int g = 0; g < 3; g++) { var w = me.Weapon(guns[rng.Next(guns.Length)], "firearm"); int shots = 40 + rng.Next(200), hits = (int)(shots * (.2 + rng.NextDouble() * .4)); w.Shots += shots; w.Hits += hits; w.Headshots += hits / 5; w.Kills += kills / 3; w.Damage += hits * 24; me.Shots += shots; me.Hits += hits; me.DamageDealt += hits * 24; me.Headshots += hits / 5; }
                m.Players.Add(me);
                if (i == 0) for (int b = 0; b < 7; b++) m.Players.Add(new R26StatsPlayer { Actor = "bot" + b, Name = bots[b % bots.Length], Kills = rng.Next(20), Deaths = rng.Next(20), Placement = b + 2, DamageDealt = rng.Next(3000), Shots = 300, Hits = rng.Next(200), Headshots = rng.Next(20) });
                list.Add(m);
            }
            return list;
        }

        static int LockedCount<T>(string prefix) where T : ZineControl
        {
            int n = 0;
            foreach (var c in ui.ZineControls)
                if (c != null && c is T && c.name.StartsWith(prefix, StringComparison.Ordinal) && (c is ZinePhotoCard card && card.Locked || c.State == ZineState.Disabled && c.DisabledReason.StartsWith("LEVEL ", StringComparison.Ordinal))) n++;
            return n;
        }

        static bool FindStamp(Transform root, string text)
        {
            if (root == null) return false;
            foreach (var st in root.GetComponentsInChildren<ZineStamp>(false)) if (st.Text == text) return true;
            return false;
        }
        static bool FindText(Transform root, string text)
        {
            foreach (var t in root.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.text == text) return true;
            return false;
        }

        static void CheckWall(string name)
        {
            var sizes = new StringBuilder();
            int bad = ZineSizeCheck.Check(ui.HomeWall, eye.transform.position, sizes, false);
            report.Append(sizes);
            Need(bad == 0, name + ": ZineSizeCheck on the home wall (" + bad + " failures)");
            CheckSheet(name);
        }

        static void CheckSheet(string name)
        {
            int cut = 0; string which = "";
            foreach (var t in ui.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.renderer != null && t.renderer.enabled && t.text.Contains("MISSING")) Need(false, name + ": the page says " + t.text);
            foreach (var t in ui.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.renderer != null && t.renderer.enabled && t.color.a > .01f && (t.isTextTruncated || t.isTextOverflowing)) { cut++; if (cut < 6) which += " [" + t.text + "]"; }
            Need(cut == 0, name + ": no text cut off (" + cut + ")" + which);
            float lowest = 90f, highest = -90f;
            foreach (var c in ui.ZineControls)
            {
                if (c == null || !c.isActiveAndEnabled) continue;
                var bottom = c.transform.TransformPoint(new Vector3(0, -c.Size.y * .5f, 0)) - eye.transform.position;
                var top = c.transform.TransformPoint(new Vector3(0, c.Size.y * .5f, 0)) - eye.transform.position;
                var scroll = c.GetComponentInParent<ZineScroll>(); // rows outside the window do not take the laser
                if (scroll != null)
                {
                    float y = scroll.Sheet.InverseTransformPoint(c.transform.position).y, half = c.Size.y * .5f;
                    if (y - half < scroll.WindowBottom - .02f || y + half > scroll.WindowTop + .02f) continue;
                }
                lowest = Mathf.Min(lowest, Mathf.Atan2(bottom.y, new Vector2(bottom.x, bottom.z).magnitude) * Mathf.Rad2Deg);
                highest = Mathf.Max(highest, Mathf.Atan2(top.y, new Vector2(top.x, top.z).magnitude) * Mathf.Rad2Deg);
            }
            Need(lowest >= -22.01f, name + ": nothing pointable below -22 degrees (lowest " + lowest.ToString("0.0") + ", highest " + highest.ToString("0.0") + ")");
        }

        static void Shot(string output, string name, bool settle = true)
        {
            if (settle) foreach (var c in ui.ZineControls) if (c != null) c.Snap();
            V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"));
        }
    }
}
#endif
