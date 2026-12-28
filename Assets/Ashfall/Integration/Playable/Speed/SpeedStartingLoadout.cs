#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Match;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// SPEED 3-item start kit: one primary gun, one sidearm, sword or grenade and one consumable, saved in PlayerPrefs
    /// and ON by default. It rides the existing replicated CUSTOM loadout rule (loadout=custom,
    /// start_items=primary+sidearm+item), so the offline starter kit, the LAN host's starting
    /// inventory and respawns all grant it through their own real inventory owners.
    /// </summary>
    public static class SpeedStartingLoadout
    {
        static readonly string[] AllPrimaries =
            { "cx4", "mk18", "akm", "mp5", "mp9", "ump", "p90", "awp", "s85", "dt11", "m1014", "fal", "rfb", "spr", "m60", "uzis", "matadors",
              "drum45", "vec", "amr50", "hyper2", "pump12", "drum12", "xbow", "lever", "smaw", "gl40", "scorch", "shirtgun", "records" }; // 0.3.1: every gun card can be carried
        // Slot 2: sidearms, swords and grenades (playtest-1: swords belong in slot 2, beside a primary gun).
        static readonly string[] AllSidearms =
            { "1911", "px4", "magnum", "tec9", "hand50", "knife", "katana", "excalibur", "cyberblade", "frag", "shield", "zone", "flash", "smoke", "axe" };
        // 0.2.0: new guns stay off the start kit until their art is accepted (HandsWeapons.R27WeaponArtGate).
        // The GEAR sheet (UI/V020VrUI.Gear.cs) pages its catalogue six at a time, so any number of primaries and sidearms fits.
        static string[] primaries, sidearms; static int gateRevision = -1;
        public static string[] Primaries { get { Refresh(); return primaries; } }
        public static string[] Sidearms { get { Refresh(); return sidearms; } }
        static void Refresh()
        {
            if (primaries != null && gateRevision == HandsWeapons.R27WeaponArtGate.Revision) return;
            primaries = HandsWeapons.R27WeaponArtGate.Visible(AllPrimaries);
            sidearms = HandsWeapons.R27WeaponArtGate.Visible(AllSidearms);
            gateRevision = HandsWeapons.R27WeaponArtGate.Revision;
        }
        public static readonly string[] Consumables = { "soda", "banana", "shaker" };

        /// <summary>
        /// Starting copies of a consumable: food that stacks (soda, shaker: two per slot) starts as a full stack;
        /// bananas do not stack and start as one. Used by the offline grant and by the LAN host grant/guest sync.
        /// </summary>
        public static int StarterCopies(string kind) { return kind == "soda" || kind == "shaker" ? 2 : 1; }

        /// <summary>Id of starter copy <paramref name="copy"/> (0-based): copy 0 keeps the base id.</summary>
        public static string StarterCopyId(string baseId, int copy) { return copy <= 0 ? baseId : baseId + "#" + (copy + 1).ToString(System.Globalization.CultureInfo.InvariantCulture); }

        public const string DefaultPrimary = "cx4", DefaultSidearm = "1911", DefaultItem = "soda";
        const string KeyEnabled = "speed.startkit.enabled", KeyPrimary = "speed.startkit.primary",
            KeySidearm = "speed.startkit.sidearm", KeyItem = "speed.startkit.item",
            KeyMoved = "speed.startkit.cx4";

        static bool loaded, enabled = true;
        static string primary = DefaultPrimary, sidearm = DefaultSidearm, item = DefaultItem;

        public static event Action Changed;

        public static bool Enabled { get { Load(); return enabled; } set { Load(); if (enabled == value) return; enabled = value; Save(); } }
        public static string Primary { get { Load(); return primary; } }
        public static string Sidearm { get { Load(); return sidearm; } }
        public static string Item { get { Load(); return item; } }

        /// <summary>What you fly with (0.5.5: races have no guns): the blade in your kit, else the katana.</summary>
        public static string RaceBlade { get { return Networking.R24LanLoadout.Melee(Sidearm) && HandsWeapons.R23HandsWeapons.WeaponCatalogIndex(Sidearm) >= 0 ? Sidearm : "katana"; } }

        /// <summary>The start_items rule value for the kit, e.g. "cx4+1911+soda".</summary>
        public static string StartItems { get { Load(); return primary + "+" + sidearm + "+" + item; } }

        public static void CyclePrimary(int direction) { Load(); primary = Cycle(Primaries, primary, direction); Save(); }
        public static void CycleSidearm(int direction) { Load(); sidearm = Cycle(Sidearms, sidearm, direction); Save(); }
        public static void CycleItem(int direction) { Load(); item = Cycle(Consumables, item, direction); Save(); }

        public static void SetPrimary(string id) { Load(); primary = Valid(Primaries, id, primary); Save(); }
        public static void SetSidearm(string id) { Load(); sidearm = Valid(Sidearms, id, sidearm); Save(); }
        public static void SetItem(string id) { Load(); item = Valid(Consumables, id, item); Save(); }

        public static void Randomize()
        {
            Load();
            var openPrimaries = Open(Primaries); var openSidearms = Open(Sidearms);
            primary = openPrimaries[UnityEngine.Random.Range(0, openPrimaries.Length)];
            sidearm = openSidearms[UnityEngine.Random.Range(0, openSidearms.Length)];
            item = Consumables[UnityEngine.Random.Range(0, Consumables.Length)];
            Save();
        }

        /// <summary>
        /// Rules with the kit applied (custom loadout + start_items) when enabled; unchanged when the kit is off,
        /// the map forces its own kit (Magnum maps) or the rules refuse the value.
        /// </summary>
        public static R24PlayableMatchRules ApplyTo(R24PlayableMatchRules rules)
        {
            if (rules == null || !Enabled || rules.MagnumMap) return rules;
            if (rules.Loadout == "custom" && rules.StartItems == StartItems) return rules;
            try { return rules.With("start_items", StartItems).With("loadout", "custom"); }
            catch (ArgumentException error) { Debug.LogWarning("SPEED start kit not applied: " + error.Message); return rules; }
        }

        // The kits you wore lately: saved rules that start with one of them mean "my own kit", not a list the host picked.
        const string KeyWorn = "speed.startkit.worn"; const int WornKept = 24;
        static readonly System.Collections.Generic.List<string> worn = new System.Collections.Generic.List<string>();
        static void Wear() { string kit = primary + "+" + sidearm + "+" + item; worn.Remove(kit); worn.Add(kit); if (worn.Count > WornKept) worn.RemoveAt(0); }
        /// <summary>Rules that start with a kit you no longer carry get the one you carry now; anything else comes back as it is.</summary>
        public static R24PlayableMatchRules Current(R24PlayableMatchRules rules)
        {
            if (rules == null || !Enabled || rules.MagnumMap || rules.Loadout != "custom" || rules.StartItems == StartItems) return rules;
            return worn.Contains(rules.StartItems) ? ApplyTo(rules) : rules;
        }

        /// <summary>Rules with the legacy default loadout restored after the kit is switched off.</summary>
        public static R24PlayableMatchRules RemoveFrom(R24PlayableMatchRules rules)
        {
            if (rules == null || rules.MagnumMap || rules.Loadout != "custom" || rules.StartItems != StartItems) return rules;
            try { return rules.With("loadout", "ump"); }
            catch (ArgumentException) { return rules; }
        }

        /// <summary>True when these rules start players with exactly this kit.</summary>
        public static bool Matches(R24PlayableMatchRules rules)
        {
            return rules != null && !rules.MagnumMap && rules.Loadout == "custom" && rules.StartItems == StartItems;
        }

        public static string Label(string id)
        {
            switch (id)
            {
                case "excalibur": return "X CALIBER";
                case "cyberblade": return "CYBERBLADE";
                case "frag": return "FRAG";
                case "shield": return "SHIELD NADE";
                case "zone": return "ZONE NADE";
                case "flash": return "FLASHBANG";
                case "smoke": return "SMOKE";
                case "banana": case "soda": case "shaker": return global::Ashfall.Integration.Playable.Consumables.V020ItemNames.Item(id);
                default: return string.IsNullOrEmpty(id) ? "-" : Ashfall.Modules.WeaponHandling.GunNames.Any(id);
            }
        }

        static string Cycle(string[] options, string current, int direction)
        {
            int at = Array.IndexOf(options, current);
            if (at < 0) at = 0;
            int step = direction < 0 ? -1 : 1;
            // 0.3.0: locked guns are skipped (progression); the current pick is always open.
            for (int n = 1; n <= options.Length; n++)
            {
                string next = options[((at + step * n) % options.Length + options.Length) % options.Length];
                if (Unlocked(next)) return next;
            }
            return current;
        }

        /// <summary>0.3.0: true when progression has opened this item (consumables and unlisted items are always open).</summary>
        public static bool Unlocked(string id) { return Progression.ProgressionRuntime.IsWeaponUnlocked(id); }
        static string[] Open(string[] ids)
        {
            var open = Array.FindAll(ids, Unlocked);
            return open.Length > 0 ? open : ids;
        }

        static void Load()
        {
            if (loaded) return;
            loaded = true;
            try
            {
                enabled = PlayerPrefs.GetInt(KeyEnabled, 1) != 0;
                foreach (var kit in PlayerPrefs.GetString(KeyWorn, "").Split('|')) if (kit.Length > 0 && worn.Count < WornKept) worn.Add(kit);
                string savedPrimary = PlayerPrefs.GetString(KeyPrimary, DefaultPrimary);
                // 0.3.1: the CX4 is the gun you start with. A saved MK18 was the old default, not a choice; changed once, then left alone.
                if (PlayerPrefs.GetInt(KeyMoved, 0) == 0)
                {
                    if (savedPrimary == "mk18") { savedPrimary = DefaultPrimary; PlayerPrefs.SetString(KeyPrimary, savedPrimary); }
                    PlayerPrefs.SetInt(KeyMoved, 1);
                }
                primary = Valid(Primaries, savedPrimary, DefaultPrimary);
                sidearm = Valid(Sidearms, PlayerPrefs.GetString(KeySidearm, DefaultSidearm), DefaultSidearm);
                // Swords moved from slot 1 to slot 2: a saved sword primary becomes the slot-2 pick.
                if (primary != savedPrimary && Array.IndexOf(Sidearms, savedPrimary) >= 0) sidearm = savedPrimary;
                item = Valid(Consumables, PlayerPrefs.GetString(KeyItem, DefaultItem), DefaultItem);
                worn.Add(PlayerPrefs.GetString(KeyPrimary, DefaultPrimary) + "+" + PlayerPrefs.GetString(KeySidearm, DefaultSidearm) + "+" + PlayerPrefs.GetString(KeyItem, DefaultItem)); Wear();
            }
            catch (Exception error) when (error is UnityException || error is ArgumentException)
            {
                enabled = true; primary = DefaultPrimary; sidearm = DefaultSidearm; item = DefaultItem;
            }
        }

        static string Valid(string[] options, string value, string fallback)
        {
            // 0.3.0: a saved or requested pick that progression has not opened falls back (the kit never grants a locked gun).
            return Array.IndexOf(options, value) >= 0 && Unlocked(value) ? value : fallback;
        }

        static void Save()
        {
            Wear();
            try
            {
                PlayerPrefs.SetInt(KeyEnabled, enabled ? 1 : 0);
                PlayerPrefs.SetString(KeyWorn, string.Join("|", worn));
                PlayerPrefs.SetString(KeyPrimary, primary);
                PlayerPrefs.SetString(KeySidearm, sidearm);
                PlayerPrefs.SetString(KeyItem, item);
                PlayerPrefs.Save();
            }
            catch (UnityException error) { Debug.LogWarning("SPEED start kit not saved: " + error.Message); }
            Changed?.Invoke();
        }
    }
}
#endif
