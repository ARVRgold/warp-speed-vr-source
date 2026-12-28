using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 player profile (spec section 12.1): XP, opened items, seen items (NEW stickers), bests, gun mastery and lifetime
    /// counters. It wraps the parsed JSON object and edits it in place, so fields this build does not know survive a read
    /// and write unchanged. The level is computed from XP, never stored.
    /// </summary>
    public sealed partial class ProgressionProfile
    {
        public const string Schema = "warpspeed.profile/1";
        public const int Version = 1;
        readonly Dictionary<string, object> root;

        ProgressionProfile(Dictionary<string, object> root) { this.root = root; }
        public Dictionary<string, object> Root { get { return root; } }

        public static ProgressionProfile Fresh(DateTime utc)
        {
            var d = new Dictionary<string, object>(StringComparer.Ordinal);
            d["schema"] = Schema;
            d["created"] = Stamp(utc);
            d["xp"] = 0.0;
            return new ProgressionProfile(d);
        }

        /// <summary>Parses a saved profile. Throws FormatException on anything that is not a profile.</summary>
        public static ProgressionProfile FromJson(string text)
        {
            var d = ProgressionJson.Obj(ProgressionJson.Parse(text));
            if (d == null) throw new FormatException("profile: not an object");
            string schema = ProgressionJson.Str(d, "schema");
            if (schema == null || !schema.StartsWith("warpspeed.profile/", StringComparison.Ordinal)) throw new FormatException("profile: schema " + (schema ?? "missing"));
            int version;
            if (!int.TryParse(schema.Substring("warpspeed.profile/".Length), NumberStyles.Integer, CultureInfo.InvariantCulture, out version) || version < 1)
                throw new FormatException("profile: schema " + schema);
            // A newer build's profile is kept as it is: this build reads what it knows and writes the rest back untouched.
            Migrate(d, version);
            return new ProgressionProfile(d);
        }

        /// <summary>Numbered migrations (v1 to v2, ...), each with a fixture test. Only v1 exists.</summary>
        static void Migrate(Dictionary<string, object> d, int version) { }

        public string ToJson() { return ProgressionJson.Write(root, true); }

        public static string Stamp(DateTime utc) { return utc.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture); }

        // ---------- XP ----------
        public long Xp
        {
            get { return Math.Max(0, ProgressionJson.Long(root, "xp", 0)); }
            set { root["xp"] = (double)Math.Max(0, value); }
        }

        // ---------- unlocks and NEW ----------
        Dictionary<string, object> Unlocked { get { return ProgressionJson.Ensure(root, "unlocked"); } }
        public bool IsUnlocked(string id) { var u = ProgressionJson.Obj(root, "unlocked"); return id != null && u != null && u.ContainsKey(id); }
        public IEnumerable<string> UnlockedIds { get { var u = ProgressionJson.Obj(root, "unlocked"); if (u != null) foreach (var k in u.Keys) yield return k; } }
        public string UnlockedBy(string id) { return ProgressionJson.Str(ProgressionJson.Obj(ProgressionJson.Obj(root, "unlocked"), id), "by"); }

        /// <summary>Records an unlock. An unlock is never taken back: a second call keeps the first record.</summary>
        public bool Unlock(string id, string by, DateTime utc)
        {
            if (string.IsNullOrEmpty(id) || IsUnlocked(id)) return false;
            var row = new Dictionary<string, object>(StringComparer.Ordinal); row["at"] = Stamp(utc); row["by"] = by ?? "";
            Unlocked[id] = row; return true;
        }

        public bool Seen(string id)
        {
            var s = ProgressionJson.Arr(root, "seen"); if (s == null || id == null) return false;
            foreach (var o in s) if (o as string == id) return true;
            return false;
        }
        public bool MarkSeen(string id)
        {
            if (id == null || Seen(id)) return false;
            ProgressionJson.EnsureList(root, "seen").Add(id); return true;
        }

        // ---------- counters, mastery, bests ----------
        public long Counter(string key) { return ProgressionJson.Long(ProgressionJson.Obj(root, "counters"), key, 0); }
        public void AddCounter(string key, long amount) { if (amount == 0) return; var c = ProgressionJson.Ensure(root, "counters"); c[key] = (double)(Counter(key) + amount); }
        public void MaxCounter(string key, long value) { if (value <= Counter(key)) return; ProgressionJson.Ensure(root, "counters")[key] = (double)value; }

        public long Mastery(string weapon) { return ProgressionJson.Long(ProgressionJson.Obj(root, "mastery"), weapon, 0); }
        public void AddMastery(string weapon, long amount) { if (amount <= 0 || string.IsNullOrEmpty(weapon)) return; ProgressionJson.Ensure(root, "mastery")[weapon] = (double)(Mastery(weapon) + amount); }

        public bool HasBest(string track) { return ProgressionJson.Obj(ProgressionJson.Obj(root, "bests"), track) != null; }
        public double BestSeconds(string track) { return ProgressionJson.Num(ProgressionJson.Obj(ProgressionJson.Obj(root, "bests"), track), "seconds", -1); }
        public int BestPlace(string track) { return ProgressionJson.Int(ProgressionJson.Obj(ProgressionJson.Obj(root, "bests"), track), "place", 0); }
        public void SetBest(string track, double seconds, int place)
        {
            var b = ProgressionJson.Ensure(ProgressionJson.Ensure(root, "bests"), track);
            if (seconds > 0) b["seconds"] = Math.Round(seconds, 3);
            if (place > 0) b["place"] = (double)place;
        }

        public string LastFirstEventBonus
        {
            get { return ProgressionJson.Str(root, "lastFirstEventBonus"); }
            set { root["lastFirstEventBonus"] = value; }
        }

        /// <summary>Set when the store had to start fresh because both files were damaged (shown on the home wall).</summary>
        public string RecoveryNote;
    }
}
