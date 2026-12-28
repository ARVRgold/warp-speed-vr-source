#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER: creations and Builder settings on local storage.
    //   <persistentDataPath>/Builder/Maps/<slug>.json   one R26BuilderDocument per creation
    //   <persistentDataPath>/Builder/settings.json      tool settings, the creation played on its map, cosmetics
    // Writes go to a temporary file first, so a crash or a full disk never leaves half a creation behind.
    public sealed class R26BuilderMapInfo
    {
        public string Name, BaseMap, File, SavedUtc; public int Pieces;
    }

    [Serializable]
    public sealed class R26BuilderWeaponColor { public string weapon = ""; public int color = -1; }

    [Serializable]
    public sealed class R26BuilderSettings
    {
        public int version = 1;
        public string activeMap = "";           // creation shown when its base map is played offline; "" = none
        public int gridIndex = 2, angleIndex = 1; // R26BuilderRules.GridSteps / AngleSteps
        public bool snap = true, hints = true, fly = true;
        public int outfitColor = -1;            // palette index, -1 = the outfit's own colours
        public float outfitStrength = .6f;
        public R26BuilderWeaponColor[] weaponColors = new R26BuilderWeaponColor[0];
    }

    public static class R26BuilderStore
    {
        static R26BuilderSettings settings; static List<R26BuilderMapInfo> cache;
        public static string RootOverride;      // tests and the desktop demo point this at a scratch folder
        public static string Root { get { return String.IsNullOrEmpty(RootOverride) ? Path.Combine(Application.persistentDataPath, "Builder") : RootOverride; } }
        static string MapsFolder { get { return Path.Combine(Root, "Maps"); } }
        static string SettingsFile { get { return Path.Combine(Root, "settings.json"); } }
        public static string LastError { get; private set; }
        public static event Action SettingsChanged, MapsChanged;

        public static R26BuilderSettings Settings
        {
            get
            {
                if (settings != null) return settings;
                try { if (File.Exists(SettingsFile)) settings = JsonUtility.FromJson<R26BuilderSettings>(File.ReadAllText(SettingsFile)); }
                catch (Exception e) { LastError = e.Message; }
                if (settings == null) settings = new R26BuilderSettings();
                settings.gridIndex = Mathf.Clamp(settings.gridIndex, 0, R26BuilderRules.GridSteps.Length - 1); settings.angleIndex = Mathf.Clamp(settings.angleIndex, 0, R26BuilderRules.AngleSteps.Length - 1);
                settings.outfitColor = Mathf.Clamp(settings.outfitColor, -1, R26BuilderRules.PaletteCount - 1);
                settings.outfitStrength = Single.IsNaN(settings.outfitStrength) ? .6f : Mathf.Clamp01(settings.outfitStrength);
                if (settings.weaponColors == null) settings.weaponColors = new R26BuilderWeaponColor[0]; if (settings.activeMap == null) settings.activeMap = "";
                return settings;
            }
        }
        public static void SaveSettings()
        {
            if (settings == null) return;
            WriteText(SettingsFile, JsonUtility.ToJson(settings, true));
            if (SettingsChanged != null) SettingsChanged();
        }
        public static void ReloadForTests() { settings = null; cache = null; }

        public static string Slug(string name)
        {
            var text = new System.Text.StringBuilder();
            foreach (char c in R26BuilderRules.CleanName(name).ToLowerInvariant()) text.Append(c == ' ' ? '-' : c);
            return text.Length == 0 ? "map" : text.ToString();
        }
        static string FileFor(string name) { return Path.Combine(MapsFolder, Slug(name) + ".json"); }
        public static bool Exists(string name) { return File.Exists(FileFor(name)); }

        // "MAP 1", "MAP 2", ... or "<stem> 2" for a copy.
        public static string FreeName(string stem)
        {
            stem = R26BuilderRules.CleanName(stem); if (stem.Length == 0) stem = "MAP";
            if (stem != "MAP" && !Exists(stem)) return stem;
            for (int i = stem == "MAP" ? 1 : 2; i < 1000; i++) { string candidate = R26BuilderRules.CleanName(stem + " " + i); if (!Exists(candidate)) return candidate; }
            return stem;
        }

        public static IList<R26BuilderMapInfo> Maps
        {
            get
            {
                if (cache != null) return cache;
                cache = new List<R26BuilderMapInfo>();
                try
                {
                    if (Directory.Exists(MapsFolder))
                    {
                        // A write that was cut off after the old file went away leaves only the temporary copy: adopt it.
                        foreach (string orphan in Directory.GetFiles(MapsFolder, "*.json.tmp"))
                        { string target = orphan.Substring(0, orphan.Length - 4); if (!File.Exists(target)) File.Move(orphan, target); }
                        foreach (string file in Directory.GetFiles(MapsFolder, "*.json"))
                        {
                            R26BuilderDocument doc = null;
                            try { doc = JsonUtility.FromJson<R26BuilderDocument>(File.ReadAllText(file)); } catch (Exception) { }
                            if (doc == null || doc.version != 1) continue;
                            // Every action finds a creation by its name, so the name shown must be the one this file answers to.
                            string slug = Path.GetFileNameWithoutExtension(file), name = R26BuilderRules.CleanName(doc.name);
                            if (Slug(name) != slug) { name = R26BuilderRules.CleanName(slug.Replace('-', ' ')); if (name.Length == 0 || Slug(name) != slug) continue; }
                            cache.Add(new R26BuilderMapInfo { Name = name, BaseMap = String.IsNullOrEmpty(doc.baseMap) ? R26BuilderRules.DefaultBaseMap : doc.baseMap, File = file, SavedUtc = doc.savedUtc ?? "", Pieces = doc.pieces == null ? 0 : doc.pieces.Length });
                        }
                    }
                }
                catch (Exception e) { LastError = e.Message; }
                cache.Sort(delegate (R26BuilderMapInfo a, R26BuilderMapInfo b) { int byTime = String.CompareOrdinal(b.SavedUtc, a.SavedUtc); return byTime != 0 ? byTime : String.CompareOrdinal(a.Name, b.Name); });
                return cache;
            }
        }
        public static R26BuilderDocument Load(string name)
        {
            try
            {
                string file = FileFor(name); if (!File.Exists(file)) return null;
                var doc = JsonUtility.FromJson<R26BuilderDocument>(File.ReadAllText(file));
                if (doc == null || doc.version != 1) return null;
                if (doc.pieces == null) doc.pieces = new R26BuilderPiece[0]; if (Slug(doc.name) != Slug(name)) doc.name = R26BuilderRules.CleanName(name);   // the file decides the name
                return doc;
            }
            catch (Exception e) { LastError = e.Message; return null; }
        }
        public static bool Save(R26BuilderDocument doc)
        {
            if (doc == null) return false; doc.name = R26BuilderRules.CleanName(doc.name); if (doc.name.Length == 0) return false;
            bool saved = WriteText(FileFor(doc.name), JsonUtility.ToJson(doc));
            cache = null; if (saved && MapsChanged != null) MapsChanged(); return saved;
        }
        public static bool Delete(string name)
        {
            try
            {
                string file = FileFor(name); if (File.Exists(file)) File.Delete(file);
                if (Settings.activeMap == R26BuilderRules.CleanName(name)) { Settings.activeMap = ""; SaveSettings(); }
                cache = null; if (MapsChanged != null) MapsChanged(); return true;
            }
            catch (Exception e) { LastError = e.Message; return false; }
        }
        public static bool Rename(string from, string to)
        {
            to = R26BuilderRules.CleanName(to); from = R26BuilderRules.CleanName(from);
            if (to.Length == 0 || to == from || Exists(to) && Slug(to) != Slug(from)) return false;
            var doc = Load(from); if (doc == null) return false; doc.name = to;
            if (!Save(doc)) return false;
            try { if (Slug(to) != Slug(from)) File.Delete(FileFor(from)); } catch (Exception e) { LastError = e.Message; }
            if (Settings.activeMap == from) { Settings.activeMap = to; SaveSettings(); }
            cache = null; if (MapsChanged != null) MapsChanged(); return true;
        }

        static bool WriteText(string file, string text)
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(file)); string temporary = file + ".tmp";
                File.WriteAllText(temporary, text);
                // Replace swaps the files in one step, so the old copy is never gone before the new one is in place.
                if (File.Exists(file)) { try { File.Replace(temporary, file, null); } catch (PlatformNotSupportedException) { File.Delete(file); File.Move(temporary, file); } }
                else File.Move(temporary, file);
                LastError = null; return true;
            }
            catch (Exception e) { LastError = e.Message; Debug.LogWarning("R26 BUILDER could not write " + file + ": " + e.Message); return false; }
        }
    }

    // Cosmetic choices made in the Builder. This file only holds the choices; R26BuilderCosmeticsView applies them.
    public static class R26BuilderCosmetics
    {
        public static event Action Changed;
        public static int OutfitColor { get { return R26BuilderStore.Settings.outfitColor; } }
        public static float OutfitStrength { get { return R26BuilderStore.Settings.outfitStrength; } }
        public static bool OutfitTinted { get { return OutfitColor >= 0 && OutfitStrength > .001f; } }
        // The multiplier for an outfit's base colours: white at strength 0, the palette colour at strength 1.
        public static Color OutfitTint { get { return OutfitTinted ? Color.Lerp(Color.white, R26BuilderRules.PaletteColor(OutfitColor), OutfitStrength) : Color.white; } }
        public static void SetOutfit(int color, float strength)
        {
            var s = R26BuilderStore.Settings; color = Mathf.Clamp(color, -1, R26BuilderRules.PaletteCount - 1); strength = Mathf.Clamp01(strength);
            if (s.outfitColor == color && Mathf.Approximately(s.outfitStrength, strength)) return;
            s.outfitColor = color; s.outfitStrength = strength; R26BuilderStore.SaveSettings(); if (Changed != null) Changed();
        }
        public static int WeaponColor(string weapon)
        {
            if (String.IsNullOrEmpty(weapon)) return -1;
            foreach (var row in R26BuilderStore.Settings.weaponColors) if (row != null && row.weapon == weapon) return Mathf.Clamp(row.color, -1, R26BuilderRules.PaletteCount - 1);
            return -1;
        }
        public static Color WeaponTint(string weapon) { int color = WeaponColor(weapon); return color < 0 ? Color.white : Color.Lerp(Color.white, R26BuilderRules.PaletteColor(color), .7f); }
        public static void SetWeaponColor(string weapon, int color)
        {
            if (String.IsNullOrEmpty(weapon)) return; color = Mathf.Clamp(color, -1, R26BuilderRules.PaletteCount - 1);
            if (WeaponColor(weapon) == color) return;
            var s = R26BuilderStore.Settings; var rows = new List<R26BuilderWeaponColor>();
            foreach (var row in s.weaponColors) if (row != null && row.weapon != weapon) rows.Add(row);
            if (color >= 0) rows.Add(new R26BuilderWeaponColor { weapon = weapon, color = color });
            s.weaponColors = rows.ToArray(); R26BuilderStore.SaveSettings(); if (Changed != null) Changed();
        }
    }
}
#endif
