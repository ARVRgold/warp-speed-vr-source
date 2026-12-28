#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Consumables;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Integration.Playable.Gallery;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;
using TMPro;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Targeted 0.2.1 verification for kit &amp; outfit previews:
    /// - Live R23LobbyWeaponGallery + R23VRConsumables + R23VRExplosives + R23VrUI
    /// - Every currently selectable primary, sidearm/sword/grenade, and heal (Nerve Jar, Stitch Roll, War Paint)
    /// - Swaps, grab/release, swap-while-held, zero stale objects, zero gameplay inventory side effects
    /// - Zero stamp/class overlap over any item silhouette, Pallbearer dark card art preserved
    /// - HomeWall Your Kit silhouettes for actual selections including heals
    /// - Outfits live trail preview below worn skin updating on pattern &amp; color selection
    /// Run: -executeMethod Ashfall.Editor.Playable.V021KitPreviewSmoke.Run -kitOutput &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V021KitPreviewSmoke
    {
        const string Key = "WarpSpeed.V021KitPreviewSmoke";
        static V021KitPreviewSmoke() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-kitOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-kitOutput <dir> required");
            Directory.CreateDirectory(output);
            foreach (var f in new[] { "success.txt", "error.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            V020ZineGalleryCapture.DetachTrailSmoke();
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }

        static readonly Stack<IEnumerator> stack = new Stack<IEnumerator>();
        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { stack.Clear(); stack.Push(Execute(output)); EditorApplication.update += Step; }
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
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e + "\n" + report); more = false; }
            if (more) return;
            EditorApplication.update -= Step; stack.Clear();
            EditorApplication.isPlaying = false;
        }

        sealed class NoOpEffects : IR23ConsumableEffects, IR23ExplosiveEffects
        {
            public int Mutations;
            public R23ConsumableVitals ReadVitals() => new R23ConsumableVitals { Health = 100, Shield = 100, Stamina = 1, MaxStamina = 1, Alive = true };
            public bool TryApplyGain(float health, float shield, bool refillStamina) { Mutations++; return false; }
            public R23ExplosiveTarget[] ReadDamageTargets() => new R23ExplosiveTarget[0];
            public bool ApplyTargetDamage(string targetId, float amount, Float3 origin) { Mutations++; return false; }
            public bool ApplyPlayerDamage(float amount, Float3 origin) { Mutations++; return false; }
        }

        static R23VrUI ui;
        static R23LobbyWeaponGallery gallery;
        static R23VRConsumables consumables;
        static R23VRExplosives explosives;
        static NoOpEffects effects;
        static Camera eye;
        static Transform leftHand, rightHand, anchor;
        static readonly StringBuilder report = new StringBuilder();
        static int failures;

        static void Need(bool ok, string what) { report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) failures++; }

        static IEnumerator Wait(float seconds, Action each = null)
        {
            float until = Time.realtimeSinceStartup + seconds;
            while (Time.realtimeSinceStartup < until) { each?.Invoke(); yield return null; }
        }

        static R23HandsInputFrame MakeHands(float rightGrip, bool tracked = true)
        {
            return new R23HandsInputFrame
            {
                LeftTracked = tracked,
                RightTracked = tracked,
                RightGrip = rightGrip
            };
        }

        static IEnumerator Execute(string output)
        {
            report.Clear(); failures = 0;
            // Test actual player-visible catalog (no DeveloperOverride).
            R27WeaponArtGate.DeveloperOverride = null;
            typeof(R26WeaponSkins).GetMethod("EnsureStarted", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, null);

            string savedPrimary = SpeedStartingLoadout.Primary, savedSidearm = SpeedStartingLoadout.Sidearm, savedItem = SpeedStartingLoadout.Item;
            bool savedEnabled = SpeedStartingLoadout.Enabled;
            int savedPattern = SpeedTrailStyles.LocalPattern, savedColor = SpeedTrailStyles.LocalColorChoice;

            var root = new GameObject("V021 kit preview rig");
            eye = V020ZineGalleryCapture.Eye("Kit eye", new Color(.10f, .09f, .10f));
            eye.transform.SetParent(root.transform, false);
            eye.transform.localPosition = new Vector3(0, 1.95f, 0);
            eye.transform.localRotation = Quaternion.Euler(5f, 0, 0);

            var keyLightGo = new GameObject("Key light");
            keyLightGo.transform.SetParent(root.transform, false);
            keyLightGo.transform.rotation = Quaternion.Euler(35f, -35f, 0);
            var keyLight = keyLightGo.AddComponent<Light>();
            keyLight.type = LightType.Directional; keyLight.intensity = 1.6f; keyLight.color = new Color(1f, .97f, .93f);
            RenderSettings.ambientLight = new Color(.35f, .33f, .36f);

            var unlit = Shader.Find("Universal Render Pipeline/Unlit");
            var wall = GameObject.CreatePrimitive(PrimitiveType.Quad);
            wall.transform.position = new Vector3(0, 1.6f, 2.9f); wall.transform.localScale = new Vector3(8f, 5f, 1f);
            wall.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.14f, .13f, .14f) };
            var floor = GameObject.CreatePrimitive(PrimitiveType.Quad);
            floor.transform.position = new Vector3(0, 0, 2f); floor.transform.localScale = new Vector3(8f, 8f, 1f); floor.transform.rotation = Quaternion.Euler(90, 0, 0);
            floor.GetComponent<Renderer>().sharedMaterial = new Material(unlit) { color = new Color(.08f, .07f, .08f) };

            anchor = new GameObject("Lobby menu anchor").transform;
            anchor.position = new Vector3(0, 1.30f, 2.25f);

            leftHand = new GameObject("Left hand").transform; leftHand.SetParent(root.transform, false); leftHand.position = new Vector3(-.25f, 1.45f, .35f);
            rightHand = new GameObject("Right hand").transform; rightHand.SetParent(root.transform, false); rightHand.position = new Vector3(.25f, 1.45f, .35f);

            effects = new NoOpEffects();
            consumables = new GameObject("Test consumables").AddComponent<R23VRConsumables>();
            consumables.Initialize(root.transform, eye.transform, leftHand, rightHand, effects);
            explosives = new GameObject("Test explosives").AddComponent<R23VRExplosives>();
            explosives.Initialize(root.transform, eye.transform, leftHand, rightHand, effects);

            gallery = new GameObject("Test lobby weapon gallery").AddComponent<R23LobbyWeaponGallery>();
            gallery.Initialize(eye, leftHand, rightHand, root.transform);
            gallery.SetDockAnchor(anchor);
            var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public;
            typeof(R23LobbyWeaponGallery).GetField("ThrowableSource", flags).SetValue(gallery, explosives);
            typeof(R23LobbyWeaponGallery).GetField("ConsumableSource", flags).SetValue(gallery, consumables);

            ui = root.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.SetMenuAnchor(anchor);
            ui.WeaponViewed += id => { if (id == null) gallery.Hide(); else if (!gallery.Show(id)) gallery.Hide(); };
            ui.SetMapOptions(new[] { new R23MapOption("forge:sodium-knot", "SODIUM KNOT") });

            // Wait for consumables, explosives, weapon skins, and core gallery ready.
            float readyUntil = Time.realtimeSinceStartup + 90f;
            while ((!consumables.Ready || !explosives.Ready || !gallery.Ready || !R26WeaponSkins.Loaded)
                && consumables.Failure == null && explosives.Failure == null && gallery.Failure == null && R26WeaponSkins.Failure == null
                && Time.realtimeSinceStartup < readyUntil)
                yield return null;
            Need(consumables.Ready && explosives.Ready && gallery.Ready && R26WeaponSkins.Loaded,
                "ready: consumables=" + consumables.Ready + " explosives=" + explosives.Ready + " gallery=" + gallery.Ready + " skins=" + R26WeaponSkins.Loaded
                + " failures=[" + consumables.Failure + "|" + explosives.Failure + "|" + gallery.Failure + "|" + R26WeaponSkins.Failure + "]");

            // Mirror R23PlayableLoop.cs catalog setup.
            var catalog = new List<string>(gallery.AvailableWeaponIds);
            catalog.Sort((a, b) => R23WeaponPickupRules.CatalogIndex(a).CompareTo(R23WeaponPickupRules.CatalogIndex(b)));
            var options = new List<R23WeaponOption>();
            foreach (string id in catalog)
                options.Add(new R23WeaponOption(id, Array.IndexOf(SpeedStartingLoadout.Consumables, id) >= 0 ? V020ItemNames.Item(id) : R23GrenadeState.ValidKind(id) ? R23GrenadeState.KindLabel(id) : R23HandsWeapons.WeaponDisplayName(id)));
            ui.SetWeaponOptions(options);

            // Load outfit options for Outfits tab check.
            var outfitStyles = (Ashfall.Integration.Playable.Appearance.R23AppearanceStyle[])typeof(R23VrUI).Assembly
                .GetType("Ashfall.Integration.Playable.Appearance.R23OriginalOutfits")
                .GetMethod("Choices", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, null);
            var looks = new List<R23AppearanceOption>();
            foreach (var s in outfitStyles) looks.Add(new R23AppearanceOption(s.Id, s.Label, true, s.SourceIndex));
            ui.SetAppearanceOptions(looks);

            ui.ShowReady();
            ui.SetSelectedMap("forge:sodium-knot");
            var handOrigin = eye.transform.position + new Vector3(.18f, -.35f, .1f);
            yield return Wait(5.4f, () => ui.UpdatePointer(1, handOrigin, Vector3.forward, false));

            // ---- 1. HomeWall Your Kit strip: clean silhouettes for actual selections including heals ----
            SpeedStartingLoadout.Enabled = true;
            SpeedStartingLoadout.SetPrimary("pump12");
            SpeedStartingLoadout.SetSidearm("shield");
            foreach (var heal in new[] { "soda", "banana", "shaker" })
            {
                SpeedStartingLoadout.SetItem(heal);
                ui.ShowReady();
                // Trigger rebuild on home wall
                ui.BeginLoading("SODIUM KNOT"); ui.ShowReady();
                yield return Wait(.25f);
                var t0 = FindInHome<ZineChip>("Kit tile 0 pump12");
                var t1 = FindInHome<ZineChip>("Kit tile 1 shield");
                var t2 = FindInHome<ZineChip>("Kit tile 2 " + heal);
                bool hasSil0 = t0 != null && t0.transform.Find("Face/Kit silhouette pump12") != null;
                bool hasSil1 = t1 != null && t1.transform.Find("Face/Kit silhouette shield") != null;
                bool hasSil2 = t2 != null && t2.transform.Find("Face/Kit silhouette " + heal) != null;
                Need(hasSil0 && hasSil1 && hasSil2, "HomeWall Your Kit silhouettes present for pump12 + shield + " + heal);
                CheckHomeWall("home your kit " + heal);
                Shot(output, "home-your-kit-" + heal);
            }

            // Tap heal silhouette tile on HomeWall -> opens Pre-Match Kit directly on Slot 3 with floating heal at screen right!
            SpeedStartingLoadout.SetItem("soda");
            ui.BeginLoading("SODIUM KNOT"); ui.ShowReady();
            yield return Wait(.25f);
            yield return Tap(FindInHome<ZineChip>("Kit tile 2 soda"));
            yield return Wait(.25f);
            gallery.Sample(.02f, MakeHands(0f), true, 1);
            Need(ui.GearSlot == 2 && ui.CurrentViewedWeaponId == "soda" && gallery.Active && gallery.VisiblePreviewCount == 1 && gallery.VisiblePreviewId == "soda",
                "HomeWall Your Kit tile opens Pre-Match Kit with floating Nerve Jar (slot=" + ui.GearSlot + ", viewed=" + ui.CurrentViewedWeaponId + ", preview=" + gallery.VisiblePreviewId + ", count=" + gallery.VisiblePreviewCount + ")");
            Shot(output, "prematch-kit-nerve-jar");
            yield return Tap(Find<ZineChip>("Chip BACK"));
            yield return Wait(.2f);
            Need(!gallery.Active && gallery.VisiblePreviewCount == 0, "Pre-Match Kit BACK hides gallery cleanly (count=" + gallery.VisiblePreviewCount + ")");

            // ---- 2. Open GEAR and verify EVERY currently selectable kit entry across all 3 slots ----
            SpeedStartingLoadout.SetPrimary("mk18");
            SpeedStartingLoadout.SetSidearm("1911");
            SpeedStartingLoadout.SetItem("soda");
            ui.OpenWeapons();
            yield return Wait(.3f);

            var allSlots = new[]
            {
                new KeyValuePair<int, string[]>(0, SpeedStartingLoadout.Primaries),
                new KeyValuePair<int, string[]>(1, SpeedStartingLoadout.Sidearms),
                new KeyValuePair<int, string[]>(2, SpeedStartingLoadout.Consumables)
            };
            int checkedCount = 0;
            foreach (var pair in allSlots)
            {
                int slot = pair.Key;
                yield return Tap(Find<ZinePhotoCard>("Slot card " + slot));
                yield return Wait(.2f);
                Need(ui.GearSlot == slot, "Opened slot " + slot + " (" + pair.Value.Length + " entries)");
                for (int idx = 0; idx < pair.Value.Length; idx++)
                {
                    var id = pair.Value[idx];
                    if (ui.ZineScrollWindow != null) { ui.ZineScrollWindow.ShowRow(idx / 3); yield return null; }
                    var card = Find<ZinePhotoCard>("Gear card " + id);
                    Need(card != null, "Selectable kit card present: slot " + slot + " " + id);
                    Need(card != null && card.HasPhoto, "Selectable kit card has icon art: " + id);
                    yield return Tap(card);
                    yield return Wait(.12f);

                    float waitEnd = Time.realtimeSinceStartup + 45f;
                    while ((!gallery.IsWeaponReady(id) || gallery.VisiblePreviewId != id) && gallery.WeaponFailure(id) == null && Time.realtimeSinceStartup < waitEnd)
                    {
                        gallery.Sample(.02f, MakeHands(0f), true, 1);
                        yield return null;
                    }
                    gallery.Sample(.02f, MakeHands(0f), true, 1);

                    int meshCount = 0; float meanAnchorX = 0f;
                    bool hasMesh = HasVisibleMeshAtScreenRight(out meshCount, out meanAnchorX);
                    bool okPreview = ui.CurrentViewedWeaponId == id
                        && gallery.Active
                        && gallery.ViewedWeaponId == id
                        && gallery.IsWeaponReady(id)
                        && string.IsNullOrEmpty(gallery.WeaponFailure(id))
                        && gallery.VisiblePreviewCount == 1
                        && gallery.VisiblePreviewId == id
                        && hasMesh;
                    Need(okPreview, "Kit preview " + id + ": viewed=" + ui.CurrentViewedWeaponId + " active=" + gallery.Active + " ready=" + gallery.IsWeaponReady(id) + " visCount=" + gallery.VisiblePreviewCount + " visId=" + gallery.VisiblePreviewId + " meshes=" + meshCount + " anchorX=" + meanAnchorX.ToString("0.00") + " err=" + gallery.WeaponFailure(id));
                    checkedCount++;

                    if (id == "mk18" || id == "pump12" || id == "drum45" || id == "vec" || id == "hand50" || id == "amr50" || id == "hyper2" || id == "scorch" || id == "frag" || id == "katana" || id == "soda" || id == "banana" || id == "shaker")
                    {
                        CheckGearWallAndCardNoOverlap("gear " + id);
                        if (Array.IndexOf(SpeedStartingLoadout.Primaries, id) >= 0 || Array.IndexOf(SpeedStartingLoadout.Sidearms, id) >= 0) CheckPreviewClearsSheet("gear " + id);
                        Shot(output, "kit-" + id);
                    }
                }
            }
            Need(checkedCount == SpeedStartingLoadout.Primaries.Length + SpeedStartingLoadout.Sidearms.Length + SpeedStartingLoadout.Consumables.Length,
                "Verified all selectable kit entries (" + checkedCount + ")");

            // ---- 3. Grab / release and swap-while-held for guns, grenade, melee, and all 3 heals ----
            foreach (var id in new[] { "mk18", "pump12", "scorch", "frag", "katana", "soda", "banana", "shaker" })
            {
                Need(ui.BrowseWeapon(id), "Browse " + id + " for grab test");
                yield return Wait(.1f);
                float end = Time.realtimeSinceStartup + 30f;
                while ((!gallery.IsWeaponReady(id) || gallery.VisiblePreviewId != id) && Time.realtimeSinceStartup < end)
                {
                    gallery.Sample(.02f, MakeHands(0f), true, 1);
                    yield return null;
                }
                gallery.Sample(.02f, MakeHands(0f), true, 1);

                Vector3 itemPos = R24MeleeProfiles.ForId(id) != null && gallery.MenuDockFitted ? anchor.TransformPoint(gallery.MenuDockLocal) : ActivePreviewCenter();
                rightHand.position = itemPos;
                rightHand.rotation = Quaternion.LookRotation(anchor.forward, Vector3.up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation);
                // Clear edge then press grip
                gallery.Sample(.02f, MakeHands(0f), true, 1);
                gallery.Sample(.02f, MakeHands(1f), true, 1);
                yield return null;
                Need(gallery.HoldingHand == 1 && gallery.ViewState.Live, "Grabbed floating preview " + id + " (hand=" + gallery.HoldingHand + ", live=" + gallery.ViewState.Live + ")");
                // Release grip -> returns cleanly to dock, nothing left on hand
                gallery.Sample(.02f, MakeHands(0f), true, 1);
                yield return null;
                Need(gallery.HoldingHand < 0 && gallery.VisiblePreviewCount == 1 && gallery.VisiblePreviewId == id && rightHand.childCount == 0,
                    "Released floating preview " + id + " back to dock cleanly (hand=" + gallery.HoldingHand + ", visCount=" + gallery.VisiblePreviewCount + ", handChildren=" + rightHand.childCount + ")");
            }

            // Swap while held: grab Nerve Jar (soda), switch directly to Stitch Roll (banana) then Pallbearer (pump12) while grip held
            ui.BrowseWeapon("soda"); yield return Wait(.1f); gallery.Sample(.02f, MakeHands(0f), true, 1);
            rightHand.position = ActivePreviewCenter();
            rightHand.rotation = Quaternion.LookRotation(anchor.forward, Vector3.up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation);
            gallery.Sample(.02f, MakeHands(1f), true, 1);
            Need(gallery.HoldingHand == 1, "Swap-while-held setup: holding soda");
            ui.BrowseWeapon("banana"); yield return Wait(.1f); gallery.Sample(.02f, MakeHands(1f), true, 1);
            Need(gallery.HoldingHand < 0 && gallery.VisiblePreviewCount == 1 && gallery.VisiblePreviewId == "banana" && rightHand.childCount == 0,
                "Swap while held soda -> banana leaves zero stale objects (vis=" + gallery.VisiblePreviewId + ", count=" + gallery.VisiblePreviewCount + ", handChildren=" + rightHand.childCount + ")");
            ui.BrowseWeapon("pump12"); yield return Wait(.1f); gallery.Sample(.02f, MakeHands(0f), true, 1);
            Need(gallery.VisiblePreviewCount == 1 && gallery.VisiblePreviewId == "pump12", "Swap banana -> pump12 leaves single preview");

            // Gameplay inventory side-effect check
            Need(consumables.OwnedItems.Length == 0 && explosives.OwnedItems.Length == 0 && effects.Mutations == 0,
                "Zero gameplay inventory/effect side effects (ownedConsumables=" + consumables.OwnedItems.Length + ", ownedExplosives=" + explosives.OwnedItems.Length + ", mutations=" + effects.Mutations + ")");

            // ---- 4. Outfits tab: live trail preview below worn skin, updating on pattern & color selection ----
            yield return Tap(Find<ZineIndexTab>("Index tab OUTFITS"));
            yield return Wait(.35f);
            Need(!gallery.Active && gallery.VisiblePreviewCount == 0, "Switching to OUTFITS hides weapon gallery cleanly");
            // Wear an outfit so worn skin + trail preview show together
            var firstOutfit = FindPrefix<ZinePhotoCard>("Outfit card ");
            if (firstOutfit != null) { yield return Tap(firstOutfit); yield return Wait(.3f); }

            // Set known baseline pattern=0 (CHEVRON), color=0 (TEAM COLOR)
            while (SpeedTrailStyles.LocalPattern != 0) SpeedTrailStyles.CycleLocalPattern(1);
            while (SpeedTrailStyles.LocalColorChoice != 0) SpeedTrailStyles.CycleLocalColor(1);
            ui.OpenWeapons(); yield return Wait(.2f);
            yield return Tap(Find<ZineIndexTab>("Index tab OUTFITS"));
            yield return Wait(.35f);

            var trailPreviewObj = Find<Transform>("Outfit trail preview");
            var wornCard = Find<ZinePhotoCard>("Worn outfit card");
            Need(trailPreviewObj != null && wornCard != null, "Outfit trail preview and worn outfit card present");
            if (trailPreviewObj != null && wornCard != null)
                Need(trailPreviewObj.position.y < wornCard.transform.position.y, "Trail preview sits below worn outfit skin");
            Need(ui.OutfitTrailPreviewPattern == 0 && ui.OutfitTrailPreviewColor == 0,
                "Initial trail preview matches selected style (pattern=" + ui.OutfitTrailPreviewPattern + ", color=" + ui.OutfitTrailPreviewColor + ")");
            CheckGearWallAndCardNoOverlap("outfits trail 0");
            Shot(output, "outfits-trail-0-chevron-team");

            yield return TapArrow(Find<ZineLane>("Lane TRAIL"), 1);
            yield return Wait(.25f);
            Need(ui.OutfitTrailPreviewPattern == 1, "TRAIL lane updates trail preview to PLASMA WAVE (" + ui.OutfitTrailPreviewPattern + ")");
            CheckGearWallAndCardNoOverlap("outfits trail 1");
            Shot(output, "outfits-trail-1-plasma");

            yield return TapArrow(Find<ZineLane>("Lane TRAIL COLOUR"), 1);
            yield return Wait(.15f);
            yield return TapArrow(Find<ZineLane>("Lane TRAIL COLOUR"), 1);
            yield return Wait(.25f);
            Need(ui.OutfitTrailPreviewColor == 2, "TRAIL COLOUR lane updates trail preview to CYAN / COBALT (" + ui.OutfitTrailPreviewColor + ")");
            CheckGearWallAndCardNoOverlap("outfits trail 2");
            Shot(output, "outfits-trail-2-plasma-cyan");

            // Step to OVERDRIVE (7) and HAZARD (2)
            yield return TapArrow(Find<ZineLane>("Lane TRAIL"), 1); // 2 HAZARD
            yield return Wait(.25f);
            Need(ui.OutfitTrailPreviewPattern == 2, "TRAIL updates to HAZARD (" + ui.OutfitTrailPreviewPattern + ")");
            Shot(output, "outfits-trail-3-hazard-cyan");

            // Restore prefs
            SpeedStartingLoadout.SetPrimary(savedPrimary);
            SpeedStartingLoadout.SetSidearm(savedSidearm);
            SpeedStartingLoadout.SetItem(savedItem);
            SpeedStartingLoadout.Enabled = savedEnabled;
            while (SpeedTrailStyles.LocalPattern != savedPattern) SpeedTrailStyles.CycleLocalPattern(1);
            while (SpeedTrailStyles.LocalColorChoice != savedColor) SpeedTrailStyles.CycleLocalColor(1);

            File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "v021 kit preview smoke PASS (" + checkedCount + " kit items)\n");
            else File.WriteAllText(Path.Combine(output, "error.txt"), failures + " failures\n" + report);
        }

        static bool HasVisibleMeshAtScreenRight(out int count, out float meanAnchorX)
        {
            count = 0; meanAnchorX = 0f;
            float sumX = 0f;
            foreach (var r in gallery.GetComponentsInChildren<MeshRenderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                var f = r.GetComponent<MeshFilter>();
                if (f == null || f.sharedMesh == null || r.name.StartsWith("R23 feedback", StringComparison.Ordinal)) continue;
                if (f.sharedMesh.bounds.size.sqrMagnitude <= 1e-8f) continue;
                var local = anchor.InverseTransformPoint(r.bounds.center);
                sumX += local.x;
                count++;
            }
            if (count > 0) meanAnchorX = sumX / count;
            return count > 0 && meanAnchorX > .05f;
        }

        static Vector3 ActivePreviewCenter()
        {
            bool any = false;
            Bounds total = default;
            foreach (var r in gallery.GetComponentsInChildren<MeshRenderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                var f = r.GetComponent<MeshFilter>();
                if (f == null || f.sharedMesh == null || r.name.StartsWith("R23 feedback", StringComparison.Ordinal)) continue;
                if (!any) { total = r.bounds; any = true; } else total.Encapsulate(r.bounds);
            }
            return any ? total.center : anchor.TransformPoint(new Vector3(.62f, .20f, -.40f));
        }

        /// <summary>0.2.1: the docked gun must not cover the gear sheet in either eye, from the capture eye and from the
        /// lobby slot eye (anchor -.1, .35, -2.25), each +-32 mm. Compares yaw/pitch boxes of the gun's mesh corners and the sheet.</summary>
        static void CheckPreviewClearsSheet(string what)
        {
            Transform sheet = null;
            foreach (var t in ui.GetComponentsInChildren<Transform>(false)) if (t.name == "Gear sheet paper") { sheet = t; break; }
            var sheetRenderer = sheet != null ? sheet.GetComponent<Renderer>() : null;
            if (sheetRenderer == null) { Need(false, what + ": preview clearance (no Gear sheet renderer)"); return; }
            var corners = new List<Vector3>();
            foreach (var r in gallery.GetComponentsInChildren<MeshRenderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy || r.name.StartsWith("R23 feedback", StringComparison.Ordinal)) continue;
                var f = r.GetComponent<MeshFilter>(); if (f == null || f.sharedMesh == null) continue;
                var b = f.sharedMesh.bounds;
                for (int c = 0; c < 8; c++) corners.Add(r.transform.TransformPoint(b.center + Vector3.Scale(b.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1))));
            }
            var sb = sheetRenderer.bounds; var sheetCorners = new List<Vector3>();
            for (int c = 0; c < 8; c++) sheetCorners.Add(sb.center + Vector3.Scale(sb.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1)));
            Vector3 slot = anchor.TransformPoint(new Vector3(-.1f, .35f, -2.25f));
            var eyes = new[] { eye.transform.position - eye.transform.right * .032f, eye.transform.position + eye.transform.right * .032f, slot - anchor.right * .032f, slot + anchor.right * .032f };
            string[] names = { "capture L", "capture R", "slot L", "slot R" };
            float worst = float.MaxValue; string detail = "";
            for (int e = 0; e < eyes.Length; e++)
            {
                Rect g = AngleBox(eyes[e], corners), s = AngleBox(eyes[e], sheetCorners);
                bool verticalOverlap = g.yMin < s.yMax && g.yMax > s.yMin;
                float gap = verticalOverlap ? g.xMin - s.xMax : 99f;
                if (gap < worst) worst = gap;
                detail += " " + names[e] + " gap " + (verticalOverlap ? gap.ToString("0.0") : "clear") + " deg";
            }
            Need(corners.Count > 0 && worst >= .5f, what + ": docked preview clears the gear sheet's right edge in both eyes (" + corners.Count / 8 + " meshes," + detail + ")");
        }

        static Rect AngleBox(Vector3 from, List<Vector3> points)
        {
            float x0 = float.MaxValue, x1 = float.MinValue, y0 = float.MaxValue, y1 = float.MinValue;
            foreach (var p in points)
            {
                var d = p - from; float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, pitch = Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
                x0 = Mathf.Min(x0, yaw); x1 = Mathf.Max(x1, yaw); y0 = Mathf.Min(y0, pitch); y1 = Mathf.Max(y1, pitch);
            }
            return Rect.MinMaxRect(x0, y0, x1, y1);
        }

        static IEnumerator ScrollCardIntoView(string cardName)
        {
            var scroll = ui.ZineScrollWindow;
            if (scroll == null) yield break;
            if (IsCardVisible(cardName)) yield break;
            // Scroll back to top first
            float t = Time.realtimeSinceStartup + 1.5f;
            while (Time.realtimeSinceStartup < t && ui.ZineScrollWindow != null && ui.ZineScrollWindow.Offset > .001f)
            {
                ui.ScrollOutfits(1f, .04f, true);
                yield return null;
            }
            yield return Wait(.25f);
            for (int n = 0; n < 30 && !IsCardVisible(cardName); n++)
            {
                float stepEnd = Time.realtimeSinceStartup + .14f;
                while (Time.realtimeSinceStartup < stepEnd) { ui.ScrollOutfits(-.9f, .04f, true); yield return null; }
                yield return Wait(.2f);
            }
        }

        static bool IsCardVisible(string name)
        {
            var c = Find<ZineControl>(name);
            return c != null && ui.ZineScrollWindow != null && ui.ZineScrollWindow.InWindow(c.transform.position);
        }

        static void CheckHomeWall(string what)
        {
            var sizes = new StringBuilder();
            int bad = ZineSizeCheck.Check(ui.HomeWall, eye.transform.position, sizes, false);
            report.Append(sizes);
            Need(bad == 0, what + ": ZineSizeCheck (" + bad + " failures)");
            var cut = new StringBuilder();
            foreach (var t in ui.HomeWall.GetComponentsInChildren<TextMeshPro>(false)) { t.ForceMeshUpdate(); if (t.isTextTruncated) cut.Append(" \"").Append(t.text).Append('"'); }
            Need(cut.Length == 0, what + ": no truncated text" + cut);
        }

        static void CheckGearWallAndCardNoOverlap(string what)
        {
            var root = ui.ZineWallRoot;
            var sizes = new StringBuilder();
            int bad = ZineSizeCheck.Check(root, eye.transform.position, sizes, false);
            report.Append(sizes);
            Need(bad == 0, what + ": ZineSizeCheck (" + bad + " failures)");

            var cut = new StringBuilder();
            foreach (var t in root.GetComponentsInChildren<TextMeshPro>(false)) { t.ForceMeshUpdate(); if (t.isTextTruncated) cut.Append(" \"").Append(t.text).Append('"'); }
            Need(cut.Length == 0, what + ": no truncated text" + cut);

            // Verify NO active ZineStamp or Family chip overlaps any card's Photo rect.
            var photoHits = new StringBuilder();
            foreach (var card in root.GetComponentsInChildren<ZinePhotoCard>(false))
            {
                var photo = card.transform.Find("Face/Photo");
                if (photo == null || !photo.gameObject.activeInHierarchy) continue;
                var pf = photo.GetComponent<MeshFilter>();
                if (pf == null || pf.sharedMesh == null) continue;
                var photoRect = LocalRect(card.transform, photo, pf.sharedMesh.bounds);

                foreach (var stamp in card.GetComponentsInChildren<ZineStamp>(false))
                {
                    if (!stamp.gameObject.activeInHierarchy) continue;
                    var sr = CombinedRect(card.transform, stamp.transform);
                    if (sr.HasValue && photoRect.Overlaps(sr.Value))
                        photoHits.Append(" [").Append(card.name).Append(" stamp ").Append(stamp.Text).Append(']');
                }
                var chip = card.transform.Find("Face/Family chip");
                if (chip != null && chip.gameObject.activeInHierarchy)
                {
                    var cr = CombinedRect(card.transform, chip);
                    if (cr.HasValue && photoRect.Overlaps(cr.Value))
                        photoHits.Append(" [").Append(card.name).Append(" family chip]");
                }
            }
            Need(photoHits.Length == 0, what + ": no stamp or class chip over any item silhouette" + photoHits);
        }

        static Rect LocalRect(Transform basis, Transform t, Bounds b)
        {
            Vector2 lo = new Vector2(float.MaxValue, float.MaxValue), hi = new Vector2(float.MinValue, float.MinValue);
            for (int c = 0; c < 8; c++)
            {
                var p = b.center + Vector3.Scale(b.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1));
                Vector2 q = basis.InverseTransformPoint(t.TransformPoint(p));
                lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q);
            }
            return Rect.MinMaxRect(lo.x, lo.y, hi.x, hi.y);
        }

        static Rect? CombinedRect(Transform basis, Transform root)
        {
            bool any = false; Rect acc = default;
            foreach (var mf in root.GetComponentsInChildren<MeshFilter>(false))
            {
                if (mf == null || mf.sharedMesh == null) continue;
                var r = LocalRect(basis, mf.transform, mf.sharedMesh.bounds);
                if (!any) { acc = r; any = true; }
                else acc = Rect.MinMaxRect(Mathf.Min(acc.xMin, r.xMin), Mathf.Min(acc.yMin, r.yMin), Mathf.Max(acc.xMax, r.xMax), Mathf.Max(acc.yMax, r.yMax));
            }
            return any ? (Rect?)acc : null;
        }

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

        static T FindInHome<T>(string name) where T : Component
        {
            if (ui.HomeWall == null) return null;
            foreach (var c in ui.HomeWall.GetComponentsInChildren<T>(false)) if (c.name == name) return c;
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
            yield return AimAt(c, Vector3.zero, false, .04f);
            yield return AimAt(c, Vector3.zero, true, .06f);
            yield return AimAt(c, Vector3.zero, false, .04f);
        }

        static IEnumerator TapArrow(ZineLane lane, int direction)
        {
            var local = lane == null ? Vector3.zero : new Vector3(direction > 0 ? lane.Size.x * .46f : lane.Size.x * .02f, 0, 0);
            if (lane != null)
            {
                for (float x = -lane.Size.x * .5f; x < lane.Size.x * .5f && direction < 0; x += lane.Size.x * .01f)
                    if (lane.ArrowAt(lane.transform.TransformPoint(new Vector3(x, 0, 0))) == -1) { local = new Vector3(x + lane.Size.x * .03f, 0, 0); break; }
            }
            yield return AimAt(lane, local, false, .04f);
            yield return AimAt(lane, local, true, .06f);
            yield return AimAt(lane, local, false, .04f);
            yield return Wait(.12f);
        }

        static void Shot(string output, string name)
        {
            foreach (var c in ui.ZineControls) if (c != null) c.Snap();
            V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"));
        }
    }
}
#endif
