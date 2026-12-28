#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.1, more parts for tools/speed-pit/menu.sh. hard: how hard on the pause page and in the settings. circuit: the two halves behind THE CIRCUIT.
    /// look: FOVEATION. beam: the laser in consecutive frames at several distances and angles, measured with and without it. ring: an unsteady hand
    /// on the gap between two posters. own: a copy of a player's profile (environment ASHFALL_OWN_PROFILE, a path outside the repository). pages: every page once.
    /// </summary>
    public static partial class V040PitMenuCapture
    {
        static void Set(string field, object value) { typeof(R23VrUI).GetField(field, Hidden).SetValue(ui, value); }
        static void SettingsTab(int tab, int page) { SetPage(R23UiPage.Ready); Set("settingsTab", tab); Set("settingsLanePage", page); SetPage(R23UiPage.Settings); }
        static void View(string name) { if (ui.Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); var t = typeof(R23VrUI).GetNestedType("WallView", BindingFlags.NonPublic); typeof(R23VrUI).GetMethod("ShowWall", Hidden).Invoke(ui, new[] { Enum.Parse(t, name) }); }

        /// <summary>The page of a gun a new level brought is not what this looks at.</summary>
        static void NoGift() { Set("pickTaken", null); ((System.Collections.ICollection)typeof(R23VrUI).GetField("newGuns", BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic).GetValue(ui)).GetType().GetMethod("Clear").Invoke(typeof(R23VrUI).GetField("newGuns", BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic).GetValue(ui), null); }

        static IEnumerator More(Func<string, bool> on)
        {
            if (on("hard"))
            {
                foreach (string file in System.IO.Directory.GetFiles("Assets/Ashfall/Integration/Playable/Speed/Pit", "*.cs", System.IO.SearchOption.AllDirectories)) if (System.IO.File.ReadAllText(file).Contains("\"howhard\"") && !file.EndsWith("PitCareerLevel.cs", System.StringComparison.Ordinal)) Need(false, "the word for a new difficulty belongs to nobody else: " + file); Fresh("hard", 1); ui.PitFixturePause(2, 4); yield return Wait(.2f); Need(Find<ZineChip>("Level HARD") != null && Part("FROM THE NEXT WAVE ON"), "the pause page says how hard it is, and from when a change counts"); yield return Tap("Level EASY"); Need(Says("EASY FROM THE NEXT WAVE ON"), "EASY chosen: the page says from when"); yield return Page("hard-easy", () => { });
                Room(true, false); ui.PitFixturePause(2, 4); yield return Wait(.2f); Room(false, false); ui.PitFixturePause(-1, 0); Home();
                for (int page = 0; page < 3; page++) { SettingsTab(1, page); yield return Wait(.25f); if (Says("PIT DIFFICULTY")) break; } Need(Says("PIT DIFFICULTY"), "the settings have PIT DIFFICULTY"); int was = ProgressionRuntime.Service.Profile.PitLevel; ZineControl lane = null; foreach (var c in ui.ZineControls) if (c is ZineLane && c.name.Contains("PIT DIFFICULTY")) lane = c;
                Need(lane != null, "its row answers"); if (lane != null) { var from = eye.transform.position + new Vector3(.18f, -.35f, .1f); var arrow = lane.transform.TransformPoint(new Vector3(lane.Size.x * .47f, 0, 0)); foreach (bool held in new[] { false, true, false }) yield return Wait(.12f, () => ui.UpdatePointer(1, from, arrow - from, held)); yield return Wait(.1f); Need(ProgressionRuntime.Service.Profile.PitLevel == was + 1, "its arrow makes it harder (" + was + " to " + ProgressionRuntime.Service.Profile.PitLevel + ")"); yield return Page("hard-settings", () => { }); } ui.PitFixtureWall(); Home();
            }
            if (on("circuit"))
            {
                Fresh("circuit", 1); Home(); yield return Wait(.2f); yield return Tap("Poster target Circuit"); yield return Page("circuit-shows", () => { }); Need(Find<ZineTearTab>("Tear tab PLAY GIG") != null && Find<ZineControl>("Sticker MODE") == null, "the shows open first"); yield return Tap("Chip QUICK MATCH"); yield return Page("circuit-quick", () => { }); Need(Find<ZineControl>("Sticker MODE") != null && Find<ZineControl>("Quick match map") != null && Find<ZineControl>("Chip RULES") != null, "QUICK MATCH: map, mode and rules, each its own button");
                for (int i = 0; i < 12; i++) { yield return Tap("Sticker MODE"); foreach (var t in ui.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.isTextTruncated || t.isTextOverflowing) Need(false, "every mode fits on the page: " + t.text); } yield return Tap("Chip SHOWS"); Need(Find<ZineTearTab>("Tear tab PLAY GIG") != null, "and back to the shows"); yield return Tap("Chip BACK"); yield return Tap("Poster target Quick match"); Need(Find<ZineControl>("Sticker MODE") != null, "the right half of the poster leads there at once"); yield return Tap("Chip BACK");
            }
            if (on("look"))
            {
                Fresh("look", 1); for (int page = 0; page < 3; page++) { SettingsTab(3, page); yield return Wait(.25f); if (Says("FOVEATION")) break; } Need(Says("FOVEATION") && Says("AUTO"), "the settings have FOVEATION, on AUTO"); ZineControl lane = null; foreach (var c in ui.ZineControls) if (c is ZineLane && c.name.Contains("FOVEATION")) lane = c; if (lane != null) yield return Aim(lane, false, .5f); yield return Page("look-foveation", () => { }); ui.PitFixtureWall(); Home();
            }
            if (on("beam")) yield return Beam();
            if (on("ring")) yield return Ring();
            if (on("own")) yield return Own();
            if (on("pages")) yield return Pages();
            if (on("friends")) yield return Friends();
            if (on("stick")) yield return StickJet();
        }

        // ---------------------------------------------------------------- the laser

        const int BeamW = 1680, BeamH = 1760; // what a Quest 3 draws for one eye
        static Texture2D shot;
        static Color32[] Shoot(string file = null)
        {
            var target = RenderTexture.GetTemporary(BeamW, BeamH, 24, RenderTextureFormat.Default, RenderTextureReadWrite.Default, 4); eye.targetTexture = target; eye.Render(); RenderTexture.active = target; if (shot == null) shot = new Texture2D(BeamW, BeamH, TextureFormat.RGB24, false); shot.ReadPixels(new Rect(0, 0, BeamW, BeamH), 0, 0); shot.Apply(); if (file != null) File.WriteAllBytes(Path.Combine(folder, file + ".png"), shot.EncodeToPNG()); eye.targetTexture = null; RenderTexture.active = null; RenderTexture.ReleaseTemporary(target); return shot.GetPixels32();
        }
        static LineRenderer Line(int hand) { foreach (var l in ui.GetComponentsInChildren<LineRenderer>(true)) if (l.name == "R23 interactive hand laser " + hand) return l; return null; }
        static Transform Dot(int hand) { foreach (var t in ui.GetComponentsInChildren<Transform>(true)) if (t.name == "UI pointer " + hand) return t; return null; }
        static Vector2 Pixel(Vector3 at) { var v = eye.WorldToViewportPoint(at); return new Vector2(v.x * BeamW, v.y * BeamH); }

        /// <summary>How much of the line can be seen, from where it comes into the picture to its end: at each step the largest difference between the picture with and without it, 0 to 255.</summary>
        static List<float> Seen(Color32[] with, Color32[] without, Vector2 a, Vector2 b)
        {
            const int steps = 160; var seen = new List<float>(); var along = (b - a).normalized; var side = new Vector2(-along.y, along.x);
            for (int i = 0; i < steps; i++) { var at = Vector2.Lerp(a, b, (float)i / (steps - 1)); if (at.x < 4f || at.y < 4f || at.x > BeamW - 5f || at.y > BeamH - 5f) continue; float most = 0f; for (float s = -2.5f; s <= 2.5f; s += .5f) { int x = Mathf.RoundToInt(at.x + side.x * s), y = Mathf.RoundToInt(at.y + side.y * s); if (x < 0 || y < 0 || x >= BeamW || y >= BeamH) continue; var p = with[y * BeamW + x]; var q = without[y * BeamW + x]; most = Mathf.Max(most, Mathf.Max(Mathf.Abs(p.r - q.r), Mathf.Max(Mathf.Abs(p.g - q.g), Mathf.Abs(p.b - q.b)))); } seen.Add(most); }
            return seen;
        }

        static IEnumerator Beam()
        {
            Fresh("beam", 1); ui.PitFixtureWall(); Home(); yield return Wait(.4f); foreach (var c in ui.ZineControls) if (c != null) c.Snap(); var rest = eye.transform.localPosition; var turn = eye.transform.localRotation; var rng = new System.Random(7);
            foreach (var way in new[] { "home", "pit" })
            {
                if (way == "pit") { ui.OpenPit(2); yield return Wait(.4f); foreach (var c in ui.ZineControls) if (c != null) c.Snap(); }
                foreach (float near in new[] { 0f, .9f, -1.1f }) foreach (float beside in new[] { 0f, 1.3f, -1.3f })
                {
                    var stand = rest + new Vector3(beside, 0, near); eye.transform.localPosition = stand; var middle = new Vector3(0, 1.62f, 2.25f); eye.transform.rotation = Quaternion.LookRotation(middle - eye.transform.position); string name = way + "-" + (2.25f - near).ToString("0.0") + "m" + (beside == 0f ? "" : beside > 0f ? "-right" : "-left"); int hand = beside < 0f ? 0 : 1; // both hands
                    float worst = 255f, wide = 0f, off = 0f, oldWorst = 255f; int lost = 0, oldLost = 0, all = 0;
                    for (int frame = 0; frame < 4; frame++)
                    {
                        var aim = middle + new Vector3(-.55f + .37f * frame / 3f, .12f, 0); var from = eye.transform.position + eye.transform.rotation * new Vector3(hand == 1 ? .2f : -.2f, -.38f, .12f); var to = aim - from; to = Quaternion.Euler((float)rng.NextDouble() * .3f - .15f, (float)rng.NextDouble() * .3f - .15f, 0) * to; yield return null; ui.UpdatePointer(hand, from, to, false); ui.UpdatePointer(1 - hand, from, to, false, false); var line = Line(hand); var dot = Dot(hand); if (line == null || !line.enabled || !dot.gameObject.activeSelf) { Need(false, "laser " + name + ": there is a line and a dot"); yield break; }
                        bool keep = near == 0f && beside == 0f || frame == 0; Shoot(keep ? "beam-" + name + "-" + frame : null); Vector3 a = line.GetPosition(0), b = line.GetPosition(1); off = Mathf.Max(off, Vector2.Distance(Pixel(b), Pixel(dot.position))); var pa = Pixel(a); var pb = Pixel(b); wide = Mathf.Max(wide, 0f);
                        dot.gameObject.SetActive(false); var with = Shoot(); line.enabled = false; var without = Shoot(); line.enabled = true; float w0 = line.startWidth, w1 = line.endWidth; line.startWidth = .002f; line.endWidth = .001f; var before = Shoot(keep && near == 0f && beside == 0f ? "beam-old-" + name + "-" + frame : null); line.startWidth = w0; line.endWidth = w1; dot.gameObject.SetActive(true);
                        foreach (float s in Seen(with, without, pa, pb)) { all++; worst = Mathf.Min(worst, s); if (s < 40f) lost++; } foreach (float s in Seen(before, without, pa, pb)) { oldWorst = Mathf.Min(oldWorst, s); if (s < 40f) oldLost++; }
                    }
                    Need(lost * 50 <= all && off < 1.5f, "laser " + name + ": the line is seen all the way (" + (100f - 100f * lost / all).ToString("0.0") + " % of it, before " + (100f - 100f * oldLost / all).ToString("0.0") + " %), it ends " + off.ToString("0.0") + " pixels from the dot; weakest spot " + worst.ToString("0") + ", before " + oldWorst.ToString("0") + " of 255");
                }
                eye.transform.localPosition = rest; eye.transform.localRotation = turn;
            }
            ui.PitFixtureWall(); Home();
        }

        /// <summary>A hand that trembles on the gap between two posters, and one that wanders across a poster with buttons: the line may never go, no ring may be wiped and drawn again.</summary>
        static IEnumerator Ring()
        {
            Fresh("ring", 1); ui.PitFixtureWall(); Home(); yield return Wait(.4f); var from = eye.transform.position + new Vector3(.2f, -.4f, .15f); var one = Find<ZineControl>("Poster target Pit"); var two = Find<ZineControl>("Poster target Records"); Need(one != null && two != null, "two posters side by side"); if (one == null || two == null) yield break; var gap = (one.transform.TransformPoint(new Vector3(one.Size.x * .5f, 0, 0)) + two.transform.TransformPoint(new Vector3(-two.Size.x * .5f, 0, 0))) * .5f;
            float half = Mathf.Abs(one.transform.TransformPoint(new Vector3(one.Size.x * .5f, 0, 0)).x - gap.x); // the hand trembles 2 cm onto the poster on either side
            foreach (var way in new[] { "gap", "wander" })
            {
                int frames = 0, dark = 0, restarts = 0, stutters = 0, shorter = 0; float longest = 0f, before = Time.realtimeSinceStartup, slowest = 0f; float begin = Time.realtimeSinceStartup; var ring = one.GetComponentInChildren<MeshRenderer>(true); foreach (var r in one.GetComponentsInChildren<MeshRenderer>(true)) if (r.name == "Marker ring") ring = r; var trail = new List<string>(); string trailLast = null; bool was = false; yield return Wait(.5f, () => ui.UpdatePointer(1, from, one.transform.position - from, false)); was = ring.enabled; begin = before = Time.realtimeSinceStartup; float side = 0f;
                yield return Wait(3f, () =>
                {
                    float now = Time.realtimeSinceStartup, took = now - before; before = now; longest = Mathf.Max(longest, took); slowest = Mathf.Max(took, slowest - took * .5f); /* a stutter still counts a moment later */ float t = now - begin; Vector3 at = way == "gap" ? gap + new Vector3((half + .02f) * Mathf.Sin(t * 41f), .01f * Mathf.Sin(t * 29f), 0) : one.transform.position + new Vector3(one.Size.x * .47f * Mathf.Sin(t * 2.1f), one.Size.y * .75f * Mathf.Sin(t * 1.3f) - one.Size.y * .12f, 0);
                    ui.UpdatePointer(1, from, at - from, false); frames++; var line = Line(1); if (!line.enabled || !Dot(1).gameObject.activeSelf) dark++; string aimed = ""; foreach (var c in ui.ZineControls) if (c != null && (c.State == ZineState.Hover || c.State == ZineState.Pressed)) aimed += c.name.Replace("Poster target ", "") + " "; if (aimed != trailLast) { trail.Add(t.ToString("0.000") + " " + (aimed == "" ? "nothing" : aimed) + " x " + ((at.x - gap.x) * 1000f).ToString("0.0")); trailLast = aimed; }
                    if (!was && ring.enabled) { if (slowest > .06f) stutters++; else { restarts++; report.AppendLine("     drawn again at " + t.ToString("0.000") + ", aimed at before: " + string.Join(" | ", trail.GetRange(Mathf.Max(0, trail.Count - 14), Mathf.Min(14, trail.Count)))); } } was = ring.enabled; float len = Vector3.Distance(line.GetPosition(1), at); if (len > .06f) shorter++; side += Mathf.Abs(at.x);
                });
                Need(dark == 0 && shorter == 0 && restarts == 0, "laser " + way + ": " + frames + " frames, " + dark + " without line or dot, " + shorter + " that end elsewhere, ring wiped " + restarts + " times" + (stutters > 0 ? ", and " + stutters + " times while this computer stuttered" : "") + "; longest frame " + (longest * 1000f).ToString("0") + " ms");
            }
            ui.PitFixtureWall(); Home();
        }

        // ---------------------------------------------------------------- a player's own progress

        static IEnumerator Own()
        {
            string file = Environment.GetEnvironmentVariable("ASHFALL_OWN_PROFILE"); Need(!string.IsNullOrEmpty(file) && File.Exists(file), "a profile to try"); if (string.IsNullOrEmpty(file) || !File.Exists(file)) yield break; string at = Path.Combine(root, "own"); Directory.CreateDirectory(Path.Combine(at, "progress")); File.Copy(file, Path.Combine(at, "progress", "profile.json"), true); ProgressionRuntime.RootOverride = at; ProgressionRuntime.Reset(); var p = ProgressionRuntime.Service.Profile; long xp = p.Xp; int stars = p.AllPitStars, race = 0; PastPicks(); var line = new StringBuilder("own: from " + ProgressionRuntime.Store.LoadedFrom + ", " + xp + " XP, " + stars + " pit stars, open " + R23VrUI.PitFixtureOpen + ", goes on with " + R23VrUI.PitFixtureTrip(false) + "; stars by level");
            for (int i = 0; i < R23VrUI.PitFixtureFloors; i++) { string slug = R23VrUI.PitFixtureSlug(i); int bits = p.PitStarBits(slug); line.Append(" " + i + ":" + ((bits & 1) + (bits >> 1 & 1) + (bits >> 2 & 1))); race += (bits & 1) + (bits >> 1 & 1) + (bits >> 2 & 1); } report.AppendLine("     " + line); Need(ProgressionRuntime.Store.LoadedFrom != "fresh" && race == stars && stars > 0, "every star is found under its new number (" + race + " of " + stars + ")"); Need(!R23VrUI.PitFixtureNewcomer, "who has played is not pushed to level 0");
            yield return Page("own-home", () => { ui.PitFixtureWall(); Home(); }, true); yield return Page("own-floors", () => ui.OpenPit(-1)); for (int i = 1; i <= 4; i++) { int r = i; yield return Page("own-record-" + r, () => ui.OpenRecords(r)); } ProgressionRuntime.Save(); ProgressionRuntime.Reset(); Need(ProgressionRuntime.Service.Profile.Xp >= xp && ProgressionRuntime.Service.Profile.AllPitStars == stars, "saved and loaded again: the same"); ui.PitFixtureWall(); Home();
        }

        // ---------------------------------------------------------------- every page once

        /// <summary>The longest line of the tape beside the stamp DOUBLE: shuffled until a race is the last song.</summary>
        static IEnumerator RaceLast()
        {
            looseSizes.Add("page-mixtape-race"); int last = -1; for (int i = 0; i < 9; i++) if (Find<ZineControl>("Song kind " + i) != null) last = i; bool race = false;
            for (int i = 0; i < 30 && !race; i++) { var kind = Find<ZineControl>("Song kind " + last); foreach (var t in kind.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.text == "RACE") race = true; if (!race) yield return Tap("Song kind " + last); }
            Need(race, "a race as the last song of the tape"); yield return Page("page-mixtape-race", () => { });
        }
        static IEnumerator Pages()
        {
            var small = new HashSet<string> { "page-jacket", "page-toybox", "page-mixtape", "page-rules", "page-friends", "page-credits", "page-maps" }; looseSizes = small; // laid out before 0.5.1 with their own sizes: written down, not judged
            Fresh("pages", 2); foreach (string v in new[] { "Records", "Circuit", "Jacket", "Toybox", "Mixtape", "Rack" }) { string view = v; yield return Page("page-" + v.ToLowerInvariant(), () => View(view)); if (v == "Mixtape") yield return RaceLast(); }
            ui.PitFixtureWall(); Home(); yield return Page("page-gear", () => ui.OpenWeapons()); yield return Page("page-outfits", () => ui.OpenAppearance()); yield return Page("page-maps", () => ui.OpenMaps()); yield return Page("page-rules", () => ui.OpenMatchRules()); yield return Page("page-friends", () => ui.OpenFriends()); ui.PitFixtureWall(); Home(); yield return Page("page-stats", () => ui.OpenStats());
            for (int tab = 0; tab < 7; tab++) for (int page = 0; page < 2; page++) { int t = tab, n = page; SettingsTab(t, n); yield return Wait(.1f); if (page > 0 && (int)typeof(R23VrUI).GetField("settingsLanePage", Hidden).GetValue(ui) == 0) continue; yield return Page("page-settings-" + t + "-" + n, () => { }); }
            ui.PitFixtureWall(); Home(); yield return Page("page-credits", () => ui.OpenCredits()); ui.PitFixtureWall(); Home();
        }
    }
}
#endif
