#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.3.0 gun mastery (spec 8.4): the shared finish at 1,000 points, black and crimson lacquer. It is not a skin: it lies over
    // whichever painted skin the gun wears, so the skin, its geometry, its reload code and its saved choice stay as they are.
    //
    // One keyword on the skin shader (R30_LACQUER in R26WeaponSkinFine) works the colours out from the gun's own albedo, normal
    // and smoothness maps, so it needs no textures of its own and any gun painted later gets it for free. Each skin material has
    // at most one lacquered copy, sharing its textures. builderWeaponSources maps the copy back to the skin's own material,
    // which is how the registry (copies, streamed maps, pickup dimming) already treats a tinted gun; a lacquered gun ignores
    // the builder tint. Like skins it is local, and bots in their default look (UseDefault) never wear it.
    //
    // This file only wears the finish. Whether a player has earned it is the caller's question (ProgressionService.FinishOpen).
    // tools/speed-weapons/speedfine/lacquer.py previews it offline and renders the menu photos.
    public static partial class R26WeaponSkins
    {
        public const string FinishLabel = "LACQUER";
        const string LacquerKeyword = "R30_LACQUER", FinishPrefsKey = "ashfall.v030.mastery_finish";
        const string FinishPhotos = "V030MasteryFinish/";
        static readonly HashSet<string> finishWorn = new HashSet<string>(StringComparer.Ordinal);
        static readonly Dictionary<Material, Material> lacquerBySource = new Dictionary<Material, Material>();
        static bool finishLoaded;

        /// <summary>Whether this gun can wear the finish: it has a painted skin. False until the skins have loaded.</summary>
        public static bool FinishAvailable(string profile)
        {
            if (!IsSkinnable(profile) || fineShader == null) return false;
            foreach (var set in fineSets) if (set.Profile == profile) return true;
            return false;
        }
        public static bool FinishWorn(string profile) { LoadFinish(); return profile != null && finishWorn.Contains(profile); }
        /// <summary>Puts the finish on or takes it off, saves the choice and repaints every copy of the gun.</summary>
        public static bool WearFinish(string profile, bool worn)
        {
            if (!FinishAvailable(profile)) return false;
            LoadFinish();
            if (worn ? !finishWorn.Add(profile) : !finishWorn.Remove(profile)) return true;
            var ids = new List<string>(finishWorn); ids.Sort(StringComparer.Ordinal);
            try { PlayerPrefs.SetString(FinishPrefsKey, string.Join(";", ids.ToArray())); PlayerPrefs.Save(); }
            catch (Exception error) { Debug.LogWarning("Weapon finish not saved: " + error.Message); }
            Refresh(); return true;
        }
        /// <summary>The menu photo of a gun in the finish: one shared sheet and the gun's cell in it as a texture rect.</summary>
        public static Texture2D FinishPhoto(string profile, out Rect rect)
        {
            rect = default(Rect);
            var list = Resources.Load<TextAsset>(FinishPhotos + "guns"); if (list == null) return null;
            var lines = list.text.Split('\n'); int columns, cell = Array.IndexOf(lines, profile, 1) - 1;
            if (cell < 0 || !int.TryParse(lines[0], out columns) || columns < 1) return null;
            int rows = (lines.Length - 2 + columns) / columns;
            rect = new Rect((cell % columns) / (float)columns, 1f - (cell / columns + 1f) / rows, 1f / columns, 1f / rows);
            return Resources.Load<Texture2D>(FinishPhotos + "sheet");
        }

        static void LoadFinish()
        {
            if (finishLoaded) return; finishLoaded = true;
            string record = "";
            try { record = PlayerPrefs.GetString(FinishPrefsKey, ""); } catch (Exception error) { Debug.LogWarning("Weapon finish preferences unreadable: " + error.Message); }
            foreach (string id in record.Split(';')) if (Profiles.Contains(id)) finishWorn.Add(id);
        }

        // Called by Apply: the lacquered copy of this part's skin material, or null when the part wears its skin bare.
        static Material LacquerSurface(Entry entry, Material skin, bool dimmed)
        {
            if (entry.UseDefault || skin == null || fineShader == null || skin.shader != fineShader || !skinMaterials.Contains(skin) || !FinishWorn(entry.Profile)) return null;
            Material lacquer;
            if (!lacquerBySource.TryGetValue(skin, out lacquer) || lacquer == null)
            {
                lacquer = new Material(skin) { name = skin.name + " / lacquer", hideFlags = HideFlags.DontSave };
                lacquer.EnableKeyword(LacquerKeyword);
                lacquerBySource[skin] = lacquer; builderWeaponSources[lacquer] = skin;
            }
            return dimmed ? R26PickupDimming.DimmedOf(lacquer) : lacquer;
        }

        // Called by Bind when a skin's maps stream in or are released.
        static void BindLacquer(Material skin, Texture albedo, Texture surface)
        {
            Material lacquer; if (!lacquerBySource.TryGetValue(skin, out lacquer) || lacquer == null) return;
            var dimmed = R26PickupDimming.DimmedOf(lacquer);
            foreach (var material in new[] { lacquer, dimmed }) { material.SetTexture(AlbedoId, albedo); material.SetTexture(SurfaceId, surface); }
        }
    }
}
#endif
