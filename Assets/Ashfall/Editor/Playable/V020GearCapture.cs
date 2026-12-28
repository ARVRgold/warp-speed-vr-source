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
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;
using TMPro;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 PLAN step 6 verification: the production GEAR clipboard sheet (Weapons page and the pre-match kit) in an empty
    /// scene with the board where the lobby hangs it (2.25 m, eye .65 m above the anchor), Quest 3 per-eye resolution,
    /// every new gun unhidden (R27WeaponArtGate.DeveloperOverride, as the dev menu). Pages through every primary and sidearm,
    /// taps guns (kit + stand), skins (wear), FAMILY, slot cards, MAP'S OWN KIT, RANDOM KIT, BACK, and the DROP IN tear;
    /// ZineSizeCheck, no truncated text, no overlaps, nothing below -22 deg, nothing past BACK. Restores the kit prefs.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020GearCapture.Run -gearOutput &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static partial class V020GearCapture
    {
        const string Key = "WarpSpeed.V020GearCapture";
        static V020GearCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-gearOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-gearOutput <dir> required");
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
            // Every new gun visible, as with the editor menu "Warp Speed > New guns: unhide (dev)".
            R27WeaponArtGate.DeveloperOverride = true;
            typeof(R26WeaponSkins).GetMethod("EnsureStarted", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, null);
            string kitPrimary = SpeedStartingLoadout.Primary, kitSidearm = SpeedStartingLoadout.Sidearm, kitItem = SpeedStartingLoadout.Item; bool kitOn = SpeedStartingLoadout.Enabled;
            var root = new GameObject("Editor gear rig");
            eye = V020ZineGalleryCapture.Eye("Gear eye", new Color(.10f, .09f, .10f));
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
            // Where the lobby's gallery stand shows the gun (R23Lobby: .45-1.2 m right of the board): a marker block, so the
            // captures show whether the sheet leaves it in view.
            var stand = GameObject.CreatePrimitive(PrimitiveType.Cube);
            stand.name = "Gallery stand marker"; stand.transform.position = new Vector3(.82f, 1.55f, 2.25f); stand.transform.localScale = new Vector3(.74f, .5f, .05f);
            stand.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.12f, .30f, .32f) };
            var anchor = new GameObject("Lobby menu anchor (R23Lobby: .65 m below the eye, 2.25 m ahead)").transform;
            anchor.position = new Vector3(0, 1.30f, 2.25f);

            ui = root.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.SetMenuAnchor(anchor);
            ui.MatchStartRequested += delegate (R24PlayableMatchRules r) { starts++; };
            ui.SetMapOptions(new[] { new R23MapOption("forge:sodium-knot", "SODIUM KNOT"), new R23MapOption("forge:shaft", "SHAFT") });
            var weapons = new List<R23WeaponOption>();
            foreach (var id in SpeedStartingLoadout.Primaries) weapons.Add(new R23WeaponOption(id, SpeedStartingLoadout.Label(id)));
            foreach (var id in SpeedStartingLoadout.Sidearms) weapons.Add(new R23WeaponOption(id, SpeedStartingLoadout.Label(id)));
            weapons.Add(new R23WeaponOption("s85", "S85"));
            ui.SetWeaponOptions(weapons);
            ui.ShowReady();
            ui.SetSelectedMap("forge:sodium-knot");
            var hand = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            yield return Wait(5.4f, () => ui.UpdatePointer(1, hand, Vector3.forward, false));
            float until = Time.realtimeSinceStartup + 60f;
            while (!R26WeaponSkins.Loaded && R26WeaponSkins.Failure == null && Time.realtimeSinceStartup < until) yield return null;
            Need(R26WeaponSkins.Loaded, "weapon skins loaded (" + (R26WeaponSkins.Failure ?? "ok") + ")");

            if (R23PlayableBuild.Argument("-gearMonsters") == "yes")
            {
                yield return Monsters(output); Write(output, "report.txt"); yield break;
            }
            var primaries = SpeedStartingLoadout.Primaries;
            Need(primaries.Length >= 23 && SpeedStartingLoadout.Sidearms.Length >= 14, "dev unhide: " + primaries.Length + " primaries, " + SpeedStartingLoadout.Sidearms.Length + " sidearms");
            foreach (var id in R27WeaponArtGate.NewGunIds)
            {
                // Launchers are primaries since 0.3.0 (they stay home in a race).
                if (R24LanLoadout.IsExplosiveLauncher(id))
                {
                    Need(Array.IndexOf(primaries, id) >= 0 && Array.IndexOf(primaries, "smaw") >= 0, "launcher " + id + " is a kit choice like smaw");
                    continue;
                }
                Need(Array.IndexOf(primaries, id) >= 0 || Array.IndexOf(SpeedStartingLoadout.Sidearms, id) >= 0, "new gun " + id + " is a kit choice");
            }
            // Release gating still holds with the dev unhide off: a gun awaiting its art is hidden, every other gun is not.
            R27WeaponArtGate.DeveloperOverride = false;
            try
            {
                foreach (var id in R27WeaponArtGate.NewGunIds)
                {
                    bool kit = Array.IndexOf(SpeedStartingLoadout.Primaries, id) >= 0 || Array.IndexOf(SpeedStartingLoadout.Sidearms, id) >= 0;
                    Need(R27WeaponArtGate.Hidden(id) == R27WeaponArtGate.AwaitingArtFor(id) && kit == !R27WeaponArtGate.AwaitingArtFor(id), "release gate with the dev unhide off: " + id + " (awaiting art " + R27WeaponArtGate.AwaitingArtFor(id) + ", kit choice " + kit + ")");
                }
            }
            finally { R27WeaponArtGate.DeveloperOverride = true; }
            primaries = SpeedStartingLoadout.Primaries;

            // ---- GEAR from the home wall: slot 1, page through every primary.
            SpeedStartingLoadout.SetPrimary("mk18"); SpeedStartingLoadout.Enabled = true;
            ui.OpenWeapons();
            yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Weapons && ui.GearSlot == 0 && ui.WeaponSkinViewed == "mk18", "GEAR opens slot 1 with the kit primary on the stand (" + ui.GearSlot + ", " + ui.WeaponSkinViewed + ")");
            // 0.2.0 b3: the catalogue scrolls (stick glide, laser drag, settles on a row); no PAGE lane.
            var scroll = ui.ZineScrollWindow;
            Need(scroll != null && Find<ZineLane>("Lane PAGE") == null && ui.GearPages == (ui.GearCatalogueCount + 2) / 3 && ui.GearCatalogueCount >= primaries.Length,
                "primary catalogue: " + ui.GearCatalogueCount + " guns in " + ui.GearPages + " rows of 3 in one scroll window, no PAGE lane");
            var seen = new HashSet<string>();
            var photos = new StringBuilder();
            Shot(output, "gear-primaries-top");
            CheckWall("gear primaries top");
            CheckInside("gear primaries top");
            yield return ScrollThrough("gear primaries", id => { if (seen.Add(id)) { var c = FindCard(id); photos.Append(id).Append(c != null && c.HasPhoto ? "=photo " : "=NO-PHOTO-YET "); } });
            report.AppendLine("cards: " + photos);
            var missing = new StringBuilder();
            foreach (var id in primaries) if (!seen.Contains(id)) missing.Append(' ').Append(id);
            Need(missing.Length == 0, "every primary scrolls into view" + missing);
            Shot(output, "gear-primaries-bottom");
            CheckWall("gear primaries bottom");
            yield return DragScroll("gear", "Gear sheet", () => SpeedStartingLoadout.Primary, output);
            yield return StickScroll(1f, 3f); yield return Wait(.6f);
            Need(ui.ZineScrollWindow.Offset < .001f && ui.ZineScrollWindow.Settled, "stick up glides back to the first row and settles (" + ui.ZineScrollWindow.Offset.ToString("0.000") + ")");

            // Tap a gun: it goes in the slot and on the stand; skins follow it. Scroll it into view first.
            for (int n = 0; n < 12 && !Visible("Gear card akm"); n++) { yield return StickScroll(-1f, .25f); yield return Wait(.5f); }
            yield return Tap(Find<ZinePhotoCard>("Gear card akm"));
            yield return Wait(.2f);
            Need(SpeedStartingLoadout.Primary == "akm" && ui.WeaponSkinViewed == "akm" && ui.CurrentViewedWeaponId == "akm", "tap AKM: kit primary + stand (" + SpeedStartingLoadout.Primary + ", " + ui.WeaponSkinViewed + ")");
            var skins = R26WeaponSkins.Options("akm");
            string worn0 = R26WeaponSkins.Effective("akm");
            Shot(output, "gear-akm");
            CheckWall("gear akm");
            int skinCards = 0, skinPhotos = 0;
            foreach (var card in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (card.name.StartsWith("Skin card ", StringComparison.Ordinal)) { skinCards++; if (card.HasPhoto) skinPhotos++; }
            Need(skins.Count == 0 || skinCards == Mathf.Min(3, skins.Count), "AKM skins shown as cards (" + skinCards + " of " + skins.Count + ", " + skinPhotos + " with photos)");
            Need(skinCards == skinPhotos, "every AKM skin card has a picture: the default skin uses the inventory icon (" + skinPhotos + " of " + skinCards + ")");
            if (skins.Count > 1)
            {
                string other = skins[0].Id == worn0 ? skins[1].Id : skins[0].Id;
                if (Find<ZinePhotoCard>("Skin card " + other) == null && Find<ZineLane>("Lane SKINS") != null) yield return TapArrow(Find<ZineLane>("Lane SKINS"), -1);
                yield return Tap(Find<ZinePhotoCard>("Skin card " + other));
                yield return Wait(.2f);
                Need(R26WeaponSkins.Effective("akm") == other, "tap a skin wears it (" + worn0 + " -> " + R26WeaponSkins.Effective("akm") + ")");
                Need(Find<ZinePhotoCard>("Skin card " + other) != null && Find<ZinePhotoCard>("Skin card " + other).Chosen, "worn skin card is stamped WEARING");
                Shot(output, "gear-akm-skin-worn");
                R26WeaponSkins.Select("akm", worn0);
                yield return Wait(.2f);
            }

            // FAMILY filter.
            int total = ui.GearCatalogueCount;
            yield return TapArrow(Find<ZineLane>("Lane FAMILY"), 1);
            Need(ui.GearCatalogueCount < total && ui.GearCatalogueCount > 0, "FAMILY ▸ filters the catalogue (" + total + " -> " + ui.GearCatalogueCount + ")");
            Shot(output, "gear-family-filter");
            CheckWall("gear family filter");
            yield return TapArrow(Find<ZineLane>("Lane FAMILY"), -1);
            Need(ui.GearCatalogueCount == total, "FAMILY ◂ back to ALL");

            // The new gun with art: PALLBEARER (pump12) shows its own icon and skin sheet.
            ui.BrowseWeapon("pump12");
            yield return Wait(.3f);
            var pumpCard = Find<ZinePhotoCard>("Gear card pump12");
            int pumpSkinPhotos = 0, pumpSkins = 0;
            foreach (var card in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (card.name.StartsWith("Skin card ", StringComparison.Ordinal)) { pumpSkins++; if (card.HasPhoto) pumpSkinPhotos++; }
            Need(pumpCard != null && pumpCard.HasPhoto, "pump12 card shows its own icon (page " + (ui.GearPage + 1) + ")");
            Need(pumpSkins == 0 || pumpSkinPhotos > 0, "pump12 skins use its skin sheet (" + pumpSkinPhotos + " of " + pumpSkins + " with photos)");
            Shot(output, "gear-pump12");
            CheckWall("gear pump12");
            CheckInside("gear pump12");

            // Slot 2 and slot 3.
            yield return Tap(Find<ZinePhotoCard>("Slot card 1"));
            yield return Wait(.2f);
            Need(ui.GearSlot == 1, "slot 2 card opens the sidearm catalogue (" + ui.GearSlot + ", " + ui.GearCatalogueCount + " on " + ui.GearPages + " pages)");
            var seenSide = new HashSet<string>();
            Shot(output, "gear-sidearms-top");
            CheckWall("gear sidearms top");
            CheckInside("gear sidearms top");
            yield return ScrollThrough("gear sidearms", id => seenSide.Add(id));
            var missingSide = new StringBuilder();
            foreach (var id in SpeedStartingLoadout.Sidearms) if (!seenSide.Contains(id)) missingSide.Append(' ').Append(id);
            Need(missingSide.Length == 0, "every sidearm scrolls into view" + missingSide);
            yield return StickScroll(1f, 3f); yield return Wait(.6f);
            for (int n = 0; n < 12 && !Visible("Gear card katana"); n++) { yield return StickScroll(-1f, .25f); yield return Wait(.5f); }
            yield return Tap(Find<ZinePhotoCard>("Gear card katana"));
            yield return Wait(.2f);
            Need(SpeedStartingLoadout.Sidearm == "katana", "tap KATANA: kit sidearm (" + SpeedStartingLoadout.Sidearm + ")");
            yield return Tap(Find<ZinePhotoCard>("Slot card 2"));
            yield return Wait(.2f);
            Need(ui.GearSlot == 2, "slot 3 card opens the items");
            yield return Tap(Find<ZinePhotoCard>("Gear card banana"));
            yield return Wait(.2f);
            Need(SpeedStartingLoadout.Item == "banana", "tap BANANA: kit item (" + SpeedStartingLoadout.Item + ")");
            Shot(output, "gear-items");
            CheckWall("gear items");

            // MAP'S OWN KIT sets the kit only (no match start).
            yield return Tap(Find<ZineChip>("Chip MAP'S OWN KIT"));
            yield return Wait(.2f);
            Need(!SpeedStartingLoadout.Enabled && starts == 0, "MAP'S OWN KIT turns the custom kit off and starts nothing");
            Shot(output, "gear-maps-own-kit");
            yield return Tap(Find<ZineChip>("Chip MAP'S OWN KIT"));
            yield return Wait(.2f);
            Need(SpeedStartingLoadout.Enabled, "MAP'S OWN KIT again: your kit back on");
            yield return Tap(Find<ZineChip>("Chip RANDOM KIT"));
            yield return Wait(.2f);
            Need(starts == 0 && SpeedStartingLoadout.Enabled, "RANDOM KIT starts nothing");

            yield return Tap(Find<ZineChip>("Chip BACK"));
            yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Ready, "BACK returns home (" + ui.Page + ")");

            // ---- OUTFITS tab: the polaroid wall (tap = wear, PAGE only pages, FIND key sheet, trail lanes).
            var outfitStyles = (Ashfall.Integration.Playable.Appearance.R23AppearanceStyle[])typeof(R23VrUI).Assembly.GetType("Ashfall.Integration.Playable.Appearance.R23OriginalOutfits")
                .GetMethod("Choices", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, null);
            var looks = new List<R23AppearanceOption>();
            foreach (var s in outfitStyles) looks.Add(new R23AppearanceOption(s.Id, s.Label, true, s.SourceIndex));
            ui.SetAppearanceOptions(looks);
            string pickedOutfit = null;
            Action<string> onPick = id => pickedOutfit = id;
            ui.AppearanceSelected += onPick;
            ui.OpenWeapons();
            yield return Wait(.4f);
            yield return Tap(Find<ZineIndexTab>("Index tab OUTFITS"));
            yield return Wait(.4f);
            int outfitRows = (looks.Count + 2) / 3;
            Need(ui.Page == R23UiPage.Appearance, "OUTFITS tab opens the outfit wall (" + ui.Page + ")");
            Need(ui.OutfitWallPages == outfitRows && ui.ZineScrollWindow != null && Find<ZineLane>("Lane PAGE") == null, "outfit wall: " + looks.Count + " outfits in " + ui.OutfitWallPages + " rows of 3 in one scroll window, no PAGE lane");
            shotDir = output;
            Shot(output, "outfits");
            CheckWall("outfits");
            CheckInside("outfits");
            var seenOutfits = new HashSet<string>(); int outfitCards = 0, outfitPhotos = 0;
            yield return ScrollThrough("outfits", id => { if (seenOutfits.Add(id)) { outfitCards++; var c = Find<ZinePhotoCard>("Outfit card " + id); if (c != null && c.HasPhoto) outfitPhotos++; } }, "Outfit card ");
            Need(seenOutfits.Count == looks.Count, "every outfit scrolls into view (" + seenOutfits.Count + " of " + looks.Count + ")");
            Need(outfitPhotos == outfitCards, "every outfit polaroid has a picture (" + outfitPhotos + " of " + outfitCards + "; missing ones print NO PHOTO YET)");
            Shot(output, "outfits-bottom");
            CheckWall("outfits bottom");
            yield return DragScroll("outfits", "Gear sheet", () => ui.WornAppearanceId, output);
            yield return StickScroll(1f, 4f); yield return Wait(.6f);
            Need(ui.ZineScrollWindow.Offset < .001f, "stick up glides the wall back to the first row");
            string wearBefore = ui.WornAppearanceId, wearId = null;
            foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false))
                if (c.name.StartsWith("Outfit card ", StringComparison.Ordinal) && c.name.Substring(12) != wearBefore && ui.ZineScrollWindow.InWindow(c.transform.position)) { wearId = c.name.Substring(12); }
            yield return Tap(Find<ZinePhotoCard>("Outfit card " + wearId));
            yield return Wait(.4f);
            Need(pickedOutfit == wearId && ui.WornAppearanceId == wearId, "tap a polaroid wears it (" + wearBefore + " -> " + ui.WornAppearanceId + ", event " + pickedOutfit + ")");
            var wornCard = Find<ZinePhotoCard>("Outfit card " + wearId);
            Need(wornCard != null && wornCard.Chosen, "the worn polaroid is stamped WEARING");
            int stamped = 0; foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (c.name.StartsWith("Outfit card ", StringComparison.Ordinal) && c.Chosen) stamped++;
            Need(stamped == 1, "one WEARING stamp on the wall (" + stamped + ")");
            var bigCard = Find<ZinePhotoCard>("Worn outfit card");
            Need(bigCard != null && bigCard.Chosen && bigCard.HasPhoto, "the big WEARING polaroid shows the worn outfit");
            Shot(output, "outfits-worn");
            CheckWall("outfits worn");
            int pattern0 = Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalPattern, colour0 = Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalColorChoice;
            yield return TapArrow(Find<ZineLane>("Lane TRAIL"), 1);
            yield return Wait(.2f);
            Need(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalPattern == (pattern0 + 1) % Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.PatternCount, "TRAIL lane steps the trail pattern");
            yield return TapArrow(Find<ZineLane>("Lane TRAIL"), -1);
            yield return TapArrow(Find<ZineLane>("Lane TRAIL COLOUR"), 1);
            yield return Wait(.2f);
            Need(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalColorChoice == (colour0 + 1) % Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.ColorNames.Length, "TRAIL COLOUR lane steps the trail colour");
            yield return TapArrow(Find<ZineLane>("Lane TRAIL COLOUR"), -1);
            yield return Wait(.2f);
            Need(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalPattern == pattern0 && Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.LocalColorChoice == colour0, "trail lanes stepped back (prefs restored)");
            yield return Tap(Find<ZineChip>("Chip FIND"));
            yield return Wait(.3f);
            Need(ui.OutfitFindOpen, "FIND opens the key sheet");
            Shot(output, "outfits-find");
            CheckWall("outfits find");
            CheckInside("outfits find");
            foreach (var k in new[] { "K", "O", "I" }) { yield return Tap(Find<ZineChip>("Key " + k)); yield return Wait(.15f); }
            yield return Tap(Find<ZineChip>("Key DONE"));
            yield return Wait(.3f);
            Need(!ui.OutfitFindOpen && ui.OutfitSearchQuery == "koi" && ui.FilteredOutfitCount == 1, "typing KOI then DONE shows the one match (" + ui.OutfitSearchQuery + ", " + ui.FilteredOutfitCount + ")");
            Shot(output, "outfits-find-koi");
            CheckWall("outfits find result");
            yield return Tap(Find<ZineChip>("Chip SHOW ALL"));
            yield return Wait(.3f);
            Need(ui.FilteredOutfitCount == looks.Count, "SHOW ALL clears the search (" + ui.FilteredOutfitCount + ")");
            yield return Tap(Find<ZineChip>("Chip BACK"));
            yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Ready, "BACK from OUTFITS returns home (" + ui.Page + ")");
            ui.AppearanceSelected -= onPick;

            // ---- PAINT tab: the freehand brush controls reskinned onto the sheet (no paint studio in this scene: the sheet still opens).
            var studioType = typeof(R23VrUI).Assembly.GetType("Ashfall.Integration.Playable.Builder.R26PaintStudio");
            Func<string, object> brush = f => studioType.GetField(f, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).GetValue(null);
            Action<string, object> setBrush = (f, v) => studioType.GetField(f, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).SetValue(null, v);
            var brushSaved = new Dictionary<string, object>();
            foreach (var f in new[] { "ColorIndex", "SizeIndex", "OpacityIndex", "HardnessIndex", "Erase", "Mirror" }) brushSaved[f] = brush(f);
            ui.OpenWeapons();
            yield return Wait(.4f);
            yield return Tap(Find<ZineIndexTab>("Index tab PAINT"));
            yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Weapons && ui.GearPaintOpen, "PAINT tab opens the brush sheet for the viewed gun (" + ui.Page + ", " + ui.GearPaintOpen + ")");
            var subject = Find<ZinePhotoCard>("Paint subject card");
            Need(subject != null && subject.HasPhoto, "PAINT shows the gun being painted");
            Shot(output, "paint-weapon");
            CheckWall("paint weapon");
            CheckInside("paint weapon");
            // Every brush control is hittable: the laser on its centre hovers it.
            var unhit = new StringBuilder(); int brushControls = 0;
            foreach (var c in new List<ZineControl>(ui.ZineControls))
            {
                if (c == null || c is ZineIndexTab || c.name == "Paint subject card") continue;
                brushControls++;
                yield return AimAt(c, Vector3.zero, false, .06f);
                if (c.State != ZineState.Hover && !c.Chosen) unhit.Append(' ').Append(c.name);
            }
            Need(unhit.Length == 0 && brushControls >= 32, "every brush control is hittable (" + brushControls + " controls)" + unhit);
            int size0 = (int)brush("SizeIndex"), opacity0 = (int)brush("OpacityIndex"), edge0 = (int)brush("HardnessIndex");
            yield return TapArrow(Find<ZineLane>("Lane SIZE"), 1); yield return Wait(.15f);
            yield return TapArrow(Find<ZineLane>("Lane OPACITY"), 1); yield return Wait(.15f);
            yield return TapArrow(Find<ZineLane>("Lane EDGE"), 1); yield return Wait(.15f);
            Need((int)brush("SizeIndex") == (size0 + 1) % 4 && (int)brush("OpacityIndex") == (opacity0 + 1) % 3 && (int)brush("HardnessIndex") == (edge0 + 1) % 3, "SIZE, OPACITY and EDGE lanes set the brush");
            bool mirror0 = (bool)brush("Mirror");
            yield return Tap(FindPrefix<ZineChip>("Chip MIRROR")); yield return Wait(.2f);
            Need((bool)brush("Mirror") == !mirror0, "MIRROR chip toggles mirror");
            setBrush("Erase", false); ui.SendMessage("Build", SendMessageOptions.DontRequireReceiver);
            yield return Tap(Find<ZineChip>("Chip ERASER")); yield return Wait(.2f);
            Need((bool)brush("Erase"), "ERASER chip turns the eraser on");
            yield return Tap(Find<ZineSticker>("Paint chip 3")); yield return Wait(.2f);
            var chip3 = Find<ZineSticker>("Paint chip 3");
            var chipMark = Find<Transform>("Chosen paint chip");
            Need((int)brush("ColorIndex") == 3 && !(bool)brush("Erase") && chip3 != null && chipMark != null && chipMark.parent == chip3.transform, "a paint chip picks the colour, turns the eraser off and wears the pink ring");
            Shot(output, "paint-weapon-chip");
            CheckWall("paint weapon after taps");
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Weapons && !ui.GearPaintOpen && Find<ZinePhotoCard>("Slot card 0") != null, "BACK from PAINT returns to the KIT sheet");
            yield return Tap(Find<ZineIndexTab>("Index tab OUTFITS")); yield return Wait(.4f);
            yield return Tap(Find<ZineIndexTab>("Index tab PAINT")); yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Appearance && ui.GearPaintOpen && Find<ZineChip>("Chip TURN OUTFIT") != null, "OUTFITS > PAINT opens the brush for the worn outfit, with TURN OUTFIT");
            Shot(output, "paint-outfit");
            CheckWall("paint outfit");
            CheckInside("paint outfit");
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Appearance && !ui.GearPaintOpen, "BACK from outfit PAINT returns to the outfit wall");
            foreach (var kv in brushSaved) setBrush(kv.Key, kv.Value);
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Ready, "BACK home (" + ui.Page + ")");

            // ---- PAUSE (PLAN step 7): the zine pause sheet, warm-up and running match; every action reaches its callback.
            int recal = 0, restarts = 0, ends = 0, homes = 0;
            System.Action onRecal = () => recal++, onRestart = () => restarts++, onEnd = () => ends++, onHome = () => homes++;
            ui.RecalibrationRequested += onRecal; ui.RestartRequested += onRestart; ui.MapLobbyRequested += onEnd; ui.MainMenuRequested += onHome;
            ui.SetPlaying(); ui.ToggleMenu();
            yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Pause && Find<Transform>("Pause sheet") != null, "menu button opens the zine pause sheet (" + ui.Page + ")");
            Shot(output, "pause-warmup");
            CheckWall("pause warm-up");
            Need(Find<ZineTearTab>("Tear tab RESUME") != null && Find<ZineChip>("Chip OUTFITS") != null && Find<ZineChip>("Chip MAP SELECT") != null, "warm-up pause: RESUME, OUTFITS, MAP SELECT");
            yield return Tap(Find<ZineChip>("Chip CALIBRATE HEIGHT")); yield return Wait(.2f);
            Need(recal == 1, "CALIBRATE HEIGHT asks for calibration (" + recal + ")");
            yield return Tap(Find<ZineChip>("Chip SETTINGS")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Settings, "SETTINGS opens settings (" + ui.Page + ")");
            ui.ToggleMenu(); ui.ToggleMenu(); yield return Wait(.3f);
            yield return Tap(Find<ZineChip>("Chip MATCH RULES")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.MatchRules, "MATCH RULES opens the setlist (" + ui.Page + ")");
            yield return MapSheet(output); // 0.2.1 zine MAP SELECT
            ui.ToggleMenu(); ui.ToggleMenu(); yield return Wait(.3f);
            ui.SetPauseRoundActive(true);
            yield return Wait(.4f);
            Shot(output, "pause-match");
            CheckWall("pause match");
            yield return Tap(Find<ZineChip>("Chip RESTART MATCH")); yield return Wait(.2f);
            Need(restarts == 1, "RESTART MATCH asks for a restart (" + restarts + ")");
            yield return Tap(Find<ZineChip>("Chip END MATCH")); yield return Wait(.2f);
            Need(ends == 1, "END MATCH asks for the map lobby (" + ends + ")");
            yield return Hold(FindPrefix<ZineTearTab>("Tear tab HOME"), .7f); yield return Wait(.3f);
            Need(homes == 0 && ui.Page == R23UiPage.Pause && Find<ZineTearTab>("Tear tab END MATCH AND GO HOME") != null && Find<ZineChip>("Chip CANCEL") != null, "HOME during a match asks first (zine confirmation sheet, " + homes + " sent)");
            Shot(output, "pause-home-confirm");
            CheckWall("home confirm");
            yield return Tap(Find<ZineChip>("Chip CANCEL")); yield return Wait(.3f);
            Need(homes == 0 && ui.Page == R23UiPage.Pause && Find<ZineTearTab>("Tear tab END MATCH AND GO HOME") == null && FindPrefix<ZineTearTab>("Tear tab HOME") != null, "CANCEL returns to the pause sheet and sends nothing");
            ui.ToggleMenu(); ui.ToggleMenu(); ui.SetPauseRoundActive(false); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Pause && ui.ZineWallRoot != null, "pause sheet again after the confirmation");
            yield return Hold(Find<ZineTearTab>("Tear tab RESUME"), .7f); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Playing, "RESUME tear closes the menu (" + ui.Page + ")");
            ui.ToggleMenu(); yield return Wait(.3f);
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Playing, "pause BACK closes the menu (" + ui.Page + ")");
            ui.ToggleMenu(); yield return Wait(.3f);
            yield return Hold(FindPrefix<ZineTearTab>("Tear tab HOME"), .7f); yield return Wait(.3f);
            Need(homes == 1, "HOME in warm-up goes home without asking (" + homes + ")");
            // ---- SETTINGS (PLAN step 7): six zine tabs; every lane changes the preference it names and is put back.
            string[] settingTabs = { "SOUND", "MOVE", "AIM & GUNS", "LOOK", "BUTTONS", "YOU" };
            ui.OpenSettings();
            yield return Wait(.4f);
            for (int t = 0; t < settingTabs.Length; t++)
            {
                yield return Tap(Find<ZineIndexTab>("Index tab " + settingTabs[t])); yield return Wait(.3f);
                string tabName = settingTabs[t].Replace(" & ", "-").ToLowerInvariant();
                Need(ui.Page == R23UiPage.Settings && ui.SettingsTab == t && Find<Transform>("Settings sheet") != null, "SETTINGS tab " + settingTabs[t] + " opens (" + ui.SettingsTab + ")");
                Shot(output, "settings-" + tabName);
                CheckWall("settings " + settingTabs[t]);
                var pageLane = Find<ZineLane>("Lane PAGE");
                int pageCount = pageLane == null ? 1 : pageLane.Values.Length;
                for (int pg = 0; pg < pageCount; pg++)
                {
                    if (pg > 0)
                    {
                        yield return TapArrow(Find<ZineLane>("Lane PAGE"), 1); yield return Wait(.2f);
                        Shot(output, "settings-" + tabName + "-page-" + (pg + 1));
                        CheckWall("settings " + settingTabs[t] + " page " + (pg + 1));
                    }
                    var laneNames = new List<string>();
                    foreach (var c in ui.ZineControls) { var l = c as ZineLane; if (l != null && l.name != "Lane PAGE") laneNames.Add(l.name.Substring(5)); }
                    if (laneNames.Count > 0)
                    {
                        string idle = ui.CurrentSettingsHelp;
                        yield return AimAt(Find<ZineLane>("Lane " + laneNames[0]), Vector3.zero, false, .1f);
                        Need(ui.CurrentSettingsHelp.Length > 0 && ui.CurrentSettingsHelp != idle, settingTabs[t] + ": pointing at " + laneNames[0] + " writes its help on the note");
                    }
                    foreach (var label in laneNames)
                    {
                        var lane = Find<ZineLane>("Lane " + label);
                        string before = ui.SettingsProbe(label);
                        if (lane == null || before == null) { Need(false, settingTabs[t] + " " + label + ": lane has a preference probe"); continue; }
                        if (!lane.Interactable) { yield return TapArrow(lane, 1); Need(ui.SettingsProbe(label) == before, settingTabs[t] + " " + label + ": locked lane changes nothing"); continue; }
                        int dir = 1;
                        yield return TapArrow(Find<ZineLane>("Lane " + label), dir);
                        if (ui.SettingsProbe(label) == before) { dir = -1; yield return TapArrow(Find<ZineLane>("Lane " + label), dir); }
                        string after = ui.SettingsProbe(label);
                        yield return TapArrow(Find<ZineLane>("Lane " + label), -dir);
                        string back = ui.SettingsProbe(label);
                        bool direct = back != before && ui.SettingsRestore(label, before);
                        string final = ui.SettingsProbe(label);
                        Need(after != before && final == before, settingTabs[t] + " " + label + ": " + before + " -> " + after + " -> " + back + (direct ? " (saved value sat between steps: put back directly -> " + final + ")" : ""));
                    }
                }
            }
            Shot(output, "settings-buttons-after");
            // Chips that leave the sheet, and the old entry points.
            ui.OpenWeaponSettings(); yield return Wait(.3f);
            Need(ui.SettingsTab == 2, "OpenWeaponSettings opens AIM & GUNS (" + ui.SettingsTab + ")");
            yield return Tap(Find<ZineIndexTab>("Index tab MOVE")); yield return Wait(.3f);
            int recalBefore = recal;
            yield return Tap(Find<ZineChip>("Chip SET HEIGHT")); yield return Wait(.2f);
            Need(recal == recalBefore + 1, "MOVE › SET HEIGHT asks for calibration");
            yield return Tap(Find<ZineIndexTab>("Index tab YOU")); yield return Wait(.3f);
            yield return Tap(Find<ZineChip>("Chip CREDITS")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Credits, "YOU › CREDITS opens the credits (" + ui.Page + ")");
            Shot(output, "credits-0"); for (int page = 1; page < 6; page++) { for (int step = 0; step < 6; step++) ui.ScrollCredits(-1f, .1f, true); yield return Wait(.3f); Shot(output, "credits-" + page); }
            ui.OpenSettings(); yield return Wait(.3f);
            Need(ui.SettingsTab == 5, "SETTINGS reopens on the last tab (" + ui.SettingsTab + ")");
            yield return Tap(FindPrefix<ZineChip>("Chip NAME")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Settings && ui.ZineWallRoot == null, "YOU › NAME opens the name keyboard");
            ui.OpenSettings(); yield return Wait(.3f);
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page != R23UiPage.Settings, "settings BACK leaves settings (" + ui.Page + ")");

            ui.RecalibrationRequested -= onRecal; ui.RestartRequested -= onRestart; ui.MapLobbyRequested -= onEnd; ui.MainMenuRequested -= onHome;
            // ---- 0.2.0 b3 (FEEDBACK item 4): dying in a local own-kit match shows the death screen with CHANGE KIT; its KIT sheet
            // changes the kit (applied by the loop on respawn, V020PlayableLoop.DeathKit.cs) and respawn closes it.
            {
                string kitBefore = SpeedStartingLoadout.Primary; bool kitEnabled = SpeedStartingLoadout.Enabled;
                SpeedStartingLoadout.Enabled = true;
                ui.DeathKitAllowed = () => false;
                ui.SetPlaying(); yield return Wait(.2f);
                ui.SetLocalMatchLifeState("respawning", 4f); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Playing, "no own kit (LAN round, map kit): respawning stays a HUD notice (" + ui.Page + ")");
                ui.SetLocalMatchLifeState("alive", 0f); yield return Wait(.2f);
                ui.DeathKitAllowed = () => true;
                ui.SetLocalMatchLifeState("respawning", 4f); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Dead && ui.DeathKitOffered, "local own-kit match: respawning shows the death screen (" + ui.Page + ")");
                Need(Find<ZineTearTab>("Tear tab CHANGE KIT") != null && FindPrefix<ZineTearTab>("Tear tab HOME") != null, "the zine death screen has CHANGE KIT and HOME tears");
                Shot(output, "death-screen");
                CheckWall("death screen");
                ui.OpenDeathKit(); yield return Wait(.4f);
                Need(ui.DeathKitOpen && ui.ZineWallRoot != null && Find<ZinePhotoCard>("Slot card 0") != null, "CHANGE KIT opens the KIT slots");
                var outfitsTab = Find<ZineIndexTab>("Index tab OUTFITS"); var paintTab = Find<ZineIndexTab>("Index tab PAINT"); var ownKit = Find<ZineChip>("Chip MAP'S OWN KIT");
                Need(outfitsTab != null && outfitsTab.State == ZineState.Disabled && paintTab != null && paintTab.State == ZineState.Disabled && ownKit != null && ownKit.State == ZineState.Disabled && Find<ZineTearTab>("Tear tab DROP IN") == null,
                    "death KIT sheet: OUTFITS, PAINT and MAP'S OWN KIT are off, no DROP IN");
                Shot(output, "death-kit");
                CheckWall("death kit");
                CheckInside("death kit");
                string pick = null;
                foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false))
                    if (c.name.StartsWith("Gear card ", StringComparison.Ordinal) && c.name.Substring(10) != kitBefore && Array.IndexOf(SpeedStartingLoadout.Primaries, c.name.Substring(10)) >= 0 && Visible(c.name)) { pick = c.name.Substring(10); break; }
                yield return Tap(Find<ZinePhotoCard>("Gear card " + pick)); yield return Wait(.3f);
                Need(pick != null && SpeedStartingLoadout.Primary == pick && ui.DeathKitOpen, "a gun tapped on the death KIT sheet becomes the kit primary (" + kitBefore + " -> " + SpeedStartingLoadout.Primary + ")");
                Shot(output, "death-kit-picked");
                yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Dead && !ui.DeathKitOpen && ui.DeathKitOffered, "BACK returns to the death screen (" + ui.Page + ")");
                ui.OpenDeathKit(); yield return Wait(.3f);
                ui.SetLocalMatchLifeState("alive", 0f); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Playing && !ui.DeathKitOpen, "respawn closes the death screen and its KIT sheet (" + ui.Page + ")");
                ui.SetLocalMatchLifeState("respawning", 4f); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Dead && !ui.DeathKitOpen, "the next death opens on the death screen, not the old KIT sheet");
                ui.SetLocalMatchLifeState(null, 0f); ui.DeathKitAllowed = null;
                SpeedStartingLoadout.SetPrimary(kitBefore); SpeedStartingLoadout.Enabled = kitEnabled;
                ui.SetPlaying(); yield return Wait(.2f);
            }

            // ---- 0.2.1: match results, the no-match YOU DIED modal and COULD NOT LOAD are zine sheets (V021VrUI.Results.cs).
            {
                int sheetRestarts = 0; Action onRestartSheet = delegate { sheetRestarts++; }; ui.RestartRequested += onRestartSheet;
                ui.SetPlaying(); yield return Wait(.2f);
                ui.SetLocalMatchLifeState("dead", 0f, true); yield return Wait(.4f);
                Need(ui.Page == R23UiPage.Dead && Find<ZineTearTab>("Tear tab RESTART MATCH") != null && FindPrefix<ZineTearTab>("Tear tab HOME") != null && ui.LocalMatchLifeCaption == "ROUND COMPLETE",
                    "results: zine sheet with RESTART MATCH and HOME tears (" + ui.Page + ", " + ui.LocalMatchLifeCaption + ")");
                Shot(output, "results");
                CheckWall("results");
                yield return Hold(Find<ZineTearTab>("Tear tab RESTART MATCH"), .9f); yield return Wait(.3f);
                Need(sheetRestarts == 1, "results RESTART MATCH tear sends one restart (" + sheetRestarts + ")");
                ui.SetLocalMatchLifeState(null, 0f); yield return Wait(.4f);
                Need(ui.Page == R23UiPage.Dead && Find<ZineTearTab>("Tear tab RESTART") != null && FindPrefix<ZineTearTab>("Tear tab HOME") != null,
                    "no-match YOU DIED: zine sheet with RESTART and HOME tears (" + ui.Page + ")");
                Shot(output, "legacy-death");
                CheckWall("legacy death");
                yield return Hold(Find<ZineTearTab>("Tear tab RESTART"), .9f); yield return Wait(.3f);
                Need(sheetRestarts == 2, "YOU DIED RESTART tear sends one restart (" + sheetRestarts + ")");
                ui.RestartRequested -= onRestartSheet;
                ui.ShowFailure("forge:sodium-knot could not be read: the map file is missing its geometry chunk 3 of 7"); yield return Wait(.4f);
                Need(ui.Page == R23UiPage.Error && Find<ZineChip>("Chip BACK") != null, "COULD NOT LOAD: zine sheet with BACK (" + ui.Page + ")");
                Shot(output, "error");
                CheckWall("error");
                yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
                Need(ui.Page == R23UiPage.Ready, "COULD NOT LOAD BACK returns home (" + ui.Page + ")");
            }

            ui.BeginLoading("SODIUM KNOT"); ui.ShowReady(); yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Ready, "back on the home wall after the pause checks (" + ui.Page + ")");

            // ---- Before a match: PLAY NOW opens the same sheet with DROP IN.
            ui.RequestStart();
            yield return Wait(.4f);
            Shot(output, "prematch-kit");
            CheckWall("prematch kit");
            CheckInside("prematch kit");
            var drop = Find<ZineTearTab>("Tear tab DROP IN");
            Need(drop != null && drop.State != ZineState.Disabled, "DROP IN tear enabled before a match");
            Need(starts == 0, "opening the kit starts nothing");
            yield return Hold(drop, .7f);
            yield return Wait(.3f);
            Need(starts == 1, "DROP IN tear starts the match (" + starts + ")");

            SpeedStartingLoadout.SetPrimary(kitPrimary); SpeedStartingLoadout.SetSidearm(kitSidearm); SpeedStartingLoadout.SetItem(kitItem); SpeedStartingLoadout.Enabled = kitOn;
            R27WeaponArtGate.DeveloperOverride = null;
            File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            Write(output, null);
        }
        static void Write(string output, string also)
        {
            if (also != null) File.WriteAllText(Path.Combine(output, also), report.ToString());
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "gear " + report.ToString().Split('\n').Length + " checks\n");
            else File.WriteAllText(Path.Combine(output, "error.txt"), failures + " failures\n" + report);
        }

        // ---- 0.2.0 b3 scroll helpers: the KIT grid and OUTFITS wall scroll (ZineScroll) instead of paging.
        static bool Visible(string name)
        {
            var c = Find<ZineControl>(name);
            return c != null && ui.ZineScrollWindow != null && ui.ZineScrollWindow.InWindow(c.transform.position);
        }
        static string shotDir; // the outfit wall is photographed row by row
        static IEnumerator StickScroll(float axis, float seconds)
        {
            float end = Time.realtimeSinceStartup + seconds;
            while (Time.realtimeSinceStartup < end) { ui.ScrollOutfits(axis, Mathf.Min(Time.unscaledDeltaTime, .05f), true); yield return null; }
        }
        /// <summary>Stick down a row at a time to the end; reports every card whose centre is in the window; checks it settles on rows.</summary>
        static IEnumerator ScrollThrough(string what, Action<string> seen, string prefix = "Gear card ")
        {
            var scroll = ui.ZineScrollWindow;
            if (scroll == null) { Need(false, what + ": scroll window"); yield break; }
            int steps = 0; bool settled = true; float last = -1f;
            var trace = new System.Text.StringBuilder(); // 0.2.1: per-push offsets and window identity (scroll1 primaries never moved)
            while (true)
            {
                foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false))
                    if (c.name.StartsWith(prefix, StringComparison.Ordinal) && ui.ZineScrollWindow.InWindow(c.transform.position)) seen(c.name.Substring(prefix.Length));
                if (prefix == "Outfit card " && steps > 0 && steps % 2 == 0 && shotDir != null) Shot(shotDir, "outfits-row" + steps.ToString("00"));
                if (ui.ZineScrollWindow.Offset >= ui.ZineScrollWindow.MaxOffset - .001f || steps > 40 || Mathf.Approximately(last, ui.ZineScrollWindow.Offset)) break;
                last = ui.ZineScrollWindow.Offset;
                yield return StickScroll(-.8f, .12f);
                yield return Wait(.3f);
                for (float until = Time.realtimeSinceStartup + 3f; ui.ZineScrollWindow != null && !ui.ZineScrollWindow.Settled && Time.realtimeSinceStartup < until;) yield return null; // batch frames are slow
                settled &= ui.ZineScrollWindow.Settled;
                trace.Append(' ').Append(ui.ZineScrollWindow.Offset.ToString("0.000")).Append(ui.ZineScrollWindow.Settled ? "" : "~").Append(ReferenceEquals(ui.ZineScrollWindow, scroll) ? "" : "#new");
                if (steps == 1) { CheckWall(what + " scrolled"); }
                steps++;
            }
            Need(steps > 0 || ui.ZineScrollWindow.MaxOffset <= 0f, what + ": the stick scrolls (" + steps + " pushes to the end, offset " + ui.ZineScrollWindow.Offset.ToString("0.000") + " of " + ui.ZineScrollWindow.MaxOffset.ToString("0.000") + ")");
            Need(settled, what + ": every push settles on a whole row (offsets" + trace + ")");
        }
        /// <summary>Laser press on a card, drag it down the sheet, release: the rows follow, nothing is tapped, it settles.</summary>
        static IEnumerator DragScroll(string what, string sheetName, Func<string> state, string output)
        {
            var scroll = ui.ZineScrollWindow; var sheet = Find<Transform>(sheetName);
            ZinePhotoCard card = null;
            foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (c.HitFilter != null && scroll.InWindow(c.transform.position)) { card = c; break; }
            if (scroll == null || sheet == null || card == null || scroll.MaxOffset <= 0f) { Need(false, what + ": drag needs a scrolled window and a card"); yield break; }
            string before = state(); float offset0 = scroll.Offset;
            var origin = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            var p0 = card.transform.position; float dy = -Mathf.Min(.22f, offset0);
            yield return Wait(.05f, () => ui.UpdatePointer(1, origin, p0 - origin, false));
            yield return Wait(.05f, () => ui.UpdatePointer(1, origin, p0 - origin, true));
            for (int k = 1; k <= 10; k++) { var p = p0 + sheet.up * dy * k / 10f; yield return Wait(.03f, () => ui.UpdatePointer(1, origin, p - origin, true)); if (k == 6) Shot(output, what + "-dragging"); }
            float dragged = ui.ZineScrollWindow.Offset;
            var pEnd = p0 + sheet.up * dy;
            yield return Wait(.05f, () => ui.UpdatePointer(1, origin, pEnd - origin, false));
            yield return Wait(.6f);
            Need(Mathf.Abs((dragged - offset0) - dy) < .03f, what + ": the rows follow the laser (" + offset0.ToString("0.000") + " -> " + dragged.ToString("0.000") + ", laser " + dy.ToString("0.000") + ")");
            Need(state() == before, what + ": a drag taps nothing (" + before + " -> " + state() + ")");
            Need(ui.ZineScrollWindow != null && ui.ZineScrollWindow.Settled, what + ": released rows settle on a whole row");
        }

        /// <summary>0.2.1: MAP SELECT is a zine sheet: photo cards in a scroll window, search keys, PICKED stamp, BACK.</summary>
        static IEnumerator MapSheet(string output)
        {
            var maps = new List<R23MapOption>();
            foreach (var r in Ashfall.Integration.Playable.Input.V020MapPrints.LoadIndex().prints) if (r != null && !string.IsNullOrEmpty(r.id)) maps.Add(new R23MapOption(r.id, r.id.Replace("forge:", "").Replace('-', ' ').ToUpperInvariant()));
            ui.SetMapOptions(maps);
            ui.ToggleMenu(); ui.ToggleMenu(); yield return Wait(.3f);
            yield return Tap(Find<ZineChip>("Chip MAP SELECT")); yield return Wait(.4f);
            Need(ui.Page == R23UiPage.Maps && Find<Transform>("Map sheet") != null && ui.ZineScrollWindow != null, "MAP SELECT opens the zine map sheet (" + ui.Page + ", " + maps.Count + " maps)");
            Shot(output, "maps");
            CheckWall("maps");
            var seen = new HashSet<string>();
            yield return StickScroll(1f, 3f); yield return Wait(.6f); // the list opens at the picked map: start at the top
            yield return ScrollThrough("maps", id => seen.Add(id), "Map card ");
            var unseen = maps.FindAll(m => !seen.Contains(m.Id));
            Need(unseen.Count == 0, "every map scrolls into view (" + (maps.Count - unseen.Count) + " of " + maps.Count + ", " + seen.Count + " cards incl. installed maps)");
            Shot(output, "maps-bottom");
            CheckWall("maps bottom");
            string pick = null;
            foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (c.name.StartsWith("Map card ", StringComparison.Ordinal) && Visible(c.name)) pick = c.name.Substring(9);
            yield return Tap(Find<ZineChip>("Chip SEARCH")); yield return Wait(.3f);
            Need(Find<ZineChip>("Key A") != null && Find<ZineChip>("Key DONE") != null && ui.ZineScrollWindow == null, "SEARCH swaps the grid for the key sheet");
            string first = pick != null ? pick.Replace("forge:", "").Substring(0, 1).ToUpperInvariant() : "S";
            yield return Tap(Find<ZineChip>("Key " + first)); yield return Wait(.3f);
            Shot(output, "maps-search-keys");
            CheckWall("maps search keys");
            yield return Tap(Find<ZineChip>("Key DONE")); yield return Wait(.3f);
            int shown = 0; foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (c.name.StartsWith("Map card ", StringComparison.Ordinal)) shown++;
            Need(shown > 0 && shown <= maps.Count && Find<ZineChip>("Chip CLEAR") != null, "DONE shows the matching maps with CLEAR (" + shown + " cards for " + first + ")");
            Shot(output, "maps-search-results");
            yield return Tap(Find<ZineChip>("Chip CLEAR")); yield return Wait(.3f);
            Need(Find<ZineChip>("Chip CLEAR") == null && Find<ZineChip>("Chip SEARCH") != null, "CLEAR empties the search");
            yield return Tap(Find<ZineChip>("Chip BACK")); yield return Wait(.3f);
            Need(ui.Page == R23UiPage.Pause, "map sheet BACK returns to the pause sheet (" + ui.Page + ")");
            ui.SetMapOptions(new[] { new R23MapOption("forge:sodium-knot", "SODIUM KNOT"), new R23MapOption("forge:shaft", "SHAFT") });
        }

        static ZinePhotoCard FindCard(string id) { return Find<ZinePhotoCard>("Gear card " + id); }

        /// <summary>Every control sits inside the sheet (tabs above it) and above the bottom row: nothing runs past BACK.</summary>
        static void CheckInside(string what)
        {
            var sheet = Find<Transform>("Gear sheet");
            var back = Find<ZineChip>("Chip BACK");
            if (sheet == null || back == null) { Need(false, what + ": sheet and BACK present"); return; }
            float backTop = sheet.InverseTransformPoint(back.transform.TransformPoint(new Vector3(0, back.Size.y * .5f, 0))).y;
            var bad = new StringBuilder();
            foreach (var c in ui.ZineControls)
            {
                if (c == null || !(c is ZinePhotoCard || c is ZineLane) || !VisibleSpan(c, out Vector2 lo, out Vector2 hi)) continue;
                float bottom = sheet.InverseTransformPoint(c.transform.TransformPoint(new Vector3(0, lo.y, 0))).y;
                if (bottom < backTop + .005f) bad.Append(' ').Append(c.name);
            }
            Need(bad.Length == 0, what + ": every card and lane stays above BACK" + bad);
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
            // 0.2.1: rows built ahead of the scroll window are clipped away (no pixels), so they are not measured: scroll1 failed
            // outfit captions on off-window rows 2-4 only (0.92-0.99 deg at 2.49-2.69 m, i.e. below the sheet). In-window rows still are.
            var hidden = new List<GameObject>();
            var win = ui.ZineScrollWindow;
            if (win != null)
                foreach (Transform row in win.transform)
                {
                    bool shows = false;
                    foreach (var c in row.GetComponentsInChildren<ZineControl>(false)) if (VisibleSpan(c, out _, out _)) { shows = true; break; }
                    if (!shows && row.gameObject.activeSelf) { row.gameObject.SetActive(false); hidden.Add(row.gameObject); }
                }
            int bad = ZineSizeCheck.Check(ui.ZineWallRoot, eye.transform.position, sizes, false);
            foreach (var g in hidden) g.SetActive(true);
            report.Append(sizes);
            Need(bad == 0, "ZineSizeCheck " + what + " (" + bad + " failures)");
            float lowest = 90f, highest = -90f, widest = 0f;
            foreach (var c in ui.ZineControls)
            {
                if (c == null || !VisibleSpan(c, out Vector2 spanMin, out Vector2 spanMax)) continue;
                var bottom = c.transform.TransformPoint(new Vector3(0, spanMin.y, 0)) - eye.transform.position;
                var top = c.transform.TransformPoint(new Vector3(0, spanMax.y, 0)) - eye.transform.position;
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
                if (c != null && c.gameObject.activeInHierarchy && c.transform.IsChildOf(root) && VisibleSpan(c, out Vector2 lo, out Vector2 hi)) rects.Add(new KeyValuePair<ZineControl, Rect>(c, WallRect(root, c.transform, lo, hi)));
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

        /// <summary>The part of a control that shows: rows in a scroll window are clipped at its edges, and a row wholly outside it
        /// (built ahead for smooth scrolling) is neither seen nor pointable.</summary>
        static bool VisibleSpan(ZineControl c, out Vector2 min, out Vector2 max)
        {
            min = -c.Size * .5f; max = c.Size * .5f;
            var s = ui.ZineScrollWindow;
            if (c.HitFilter == null || s == null || s.Sheet == null) return true;
            float yb = s.Sheet.InverseTransformPoint(c.transform.TransformPoint(new Vector3(0, min.y, 0))).y;
            float yt = s.Sheet.InverseTransformPoint(c.transform.TransformPoint(new Vector3(0, max.y, 0))).y;
            float lo = Mathf.Max(Mathf.Min(yb, yt), s.WindowBottom), hi = Mathf.Min(Mathf.Max(yb, yt), s.WindowTop);
            if (hi <= lo + .002f) return false;
            float y0 = Mathf.Lerp(min.y, max.y, Mathf.InverseLerp(yb, yt, lo)), y1 = Mathf.Lerp(min.y, max.y, Mathf.InverseLerp(yb, yt, hi));
            min.y = Mathf.Min(y0, y1); max.y = Mathf.Max(y0, y1);
            return true;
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
