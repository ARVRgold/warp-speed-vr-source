using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// Pick one of three (0.3.0 spec 8.1), mastery steps and patches. Every level gives a pick: cards are dealt face up, you
    /// keep one and the others go back in the deck. The deal is written into the profile before it is shown, so a crash (or a
    /// player who pulls the plug to see better cards) gets the same cards again. A pinned card is always among them.
    /// </summary>
    public sealed partial class ProgressionService
    {
        // ---------- the deck ----------

        public int PicksTaken { get { return (int)Profile.Counter("picks"); } }

        /// <summary>Cards that could be dealt now: still locked, heavy ones only from their level on.</summary>
        public List<ProgressionCatalog.Unlock> Deck()
        {
            var r = new List<ProgressionCatalog.Unlock>(); int level = Level;
            foreach (var c in Catalog.Cards) if (!Profile.IsUnlocked(c.Id) && (!c.Heavy || level >= Catalog.HeavyFrom)) r.Add(c);
            return r;
        }

        /// <summary>Picks your levels have given you and you have not taken yet.</summary>
        public int PicksEarned { get { if (UnlockAll) return 0; return Math.Max(0, Math.Min(Catalog.PicksBy(Level) - PicksTaken, Deck().Count)); } }
        /// <summary>Picks you can take now: one for each event you play (0.3.1; "three picks after every match is a bit much").</summary>
        public int PicksOwed { get { return Profile.Note("turn") == TurnTaken ? 0 : Math.Min(1, PicksEarned); } }
        const string TurnTaken = "taken";
        /// <summary>An event was played: the next pick may be taken.</summary>
        public void GiveTurn() { if (Profile.Note("turn") != null) Profile.SetNote("turn", null); }

        public string Pinned { get { var id = Profile.Note("pin"); return id != null && !Profile.IsUnlocked(id) && Card(id) != null ? id : null; } }

        ProgressionCatalog.Unlock Card(string id) { foreach (var c in Catalog.Cards) if (c.Id == id) return c; return null; }

        /// <summary>Whether this item can be pinned: a locked card that is allowed in the deck at your level.</summary>
        public bool CanPin(string id)
        {
            var c = Card(id); return c != null && !UnlockAll && !Profile.IsUnlocked(id) && (!c.Heavy || Level >= Catalog.HeavyFrom);
        }

        /// <summary>PIN IT: this card will be one of the next three (and joins a deal that is already on the table). Null unpins.</summary>
        public bool Pin(string id)
        {
            if (id != null && !CanPin(id)) return false;
            Profile.SetNote("pin", id);
            var dealt = Dealt();
            if (id != null && dealt.Count > 0 && !dealt.Contains(id)) { dealt[dealt.Count - 1] = id; Profile.SetNote("dealt", string.Join(",", dealt.ToArray())); }
            Raise(); return true;
        }

        List<string> Dealt()
        {
            var r = new List<string>(); var text = Profile.Note("dealt"); if (string.IsNullOrEmpty(text)) return r;
            foreach (var id in text.Split(',')) if (Card(id) != null && !Profile.IsUnlocked(id) && !r.Contains(id)) r.Add(id);
            return r;
        }

        /// <summary>The cards on the table, dealt now if there are none yet. Empty when no pick is owed. Save the profile after it.</summary>
        public List<ProgressionCatalog.Unlock> Deal()
        {
            var table = new List<ProgressionCatalog.Unlock>();
            if (PicksOwed <= 0) return table;
            var ids = Dealt(); var deck = Deck(); int want = Math.Min(Catalog.PickCards, deck.Count);
            var random = new Random(Seed());
            string pin = Pinned; if (pin != null && !ids.Contains(pin) && CanPin(pin)) ids.Insert(0, pin);
            while (ids.Count > want) ids.RemoveAt(ids.Count - 1);
            var passed = new HashSet<string>((Profile.Note("passed") ?? "").Split(','), StringComparer.Ordinal);
            while (ids.Count < want)
            {
                // Three different kinds of thing make a choice; what you turned down last time stays away while others are left.
                ProgressionCatalog.Unlock best = null; double top = -1;
                foreach (var c in deck)
                {
                    if (ids.Contains(c.Id)) continue;
                    double score = random.NextDouble() + (passed.Contains(c.Id) ? 0 : 2);
                    bool same = false; foreach (var id in ids) if (Card(id).Pick == c.Pick) same = true;
                    if (!same) score += 4;
                    if (score > top) { top = score; best = c; }
                }
                if (best == null) break;
                ids.Add(best.Id);
            }
            string text = string.Join(",", ids.ToArray());
            if (Profile.Note("dealt") != text) Profile.SetNote("dealt", text);
            foreach (var id in ids) table.Add(Card(id));
            return table;
        }

        /// <summary>Fixed by the profile and the pick's number, so asking twice gives the same cards.</summary>
        int Seed()
        {
            string s = (ProgressionJson.Str(Profile.Root, "created") ?? "") + "#" + PicksTaken.ToString(CultureInfo.InvariantCulture);
            unchecked { uint h = 2166136261; foreach (char c in s) { h ^= c; h *= 16777619; } return (int)(h & 0x7fffffff); }
        }

        /// <summary>Keeps one of the dealt cards.</summary>
        public ProgressionCatalog.Unlock Take(string id)
        {
            var dealt = Dealt(); if (PicksOwed <= 0 || !dealt.Contains(id)) return null;
            var card = Card(id);
            if (!Profile.Unlock(id, "pick:" + Level.ToString(CultureInfo.InvariantCulture), UtcNow())) return null;
            Profile.AddCounter("picks", 1); Profile.SetNote("turn", TurnTaken);
            dealt.Remove(id); Profile.SetNote("passed", string.Join(",", dealt.ToArray())); Profile.SetNote("dealt", null);
            if (Profile.Note("pin") == id) Profile.SetNote("pin", null);
            Raise();
            return card;
        }

        // ---------- mastery (spec 8.4) ----------

        /// <summary>How many skins a gun has, its standard one included. The game fills this in; 1 means nothing to open.</summary>
        public Func<string, int> SkinCount = delegate { return 1; };
        /// <summary>Whether a gun can wear the shared black and crimson finish.</summary>
        public Func<string, bool> HasFinish = delegate { return true; };

        public int MasteryStep(string weapon)
        {
            long points = Profile.Mastery(weapon); int n = 0; foreach (int need in Catalog.MasterySteps) if (points >= need) n++; return n;
        }
        /// <summary>Skin 0 is always open, 1 and 2 with the first two mastery steps.</summary>
        public bool SkinOpen(string weapon, int index) { return UnlockAll || index <= 0 || MasteryStep(weapon) >= index; }
        public bool FinishOpen(string weapon) { return UnlockAll || MasteryStep(weapon) >= Catalog.MasterySteps.Length; }
        public int MasteryNeed(int step) { return step >= 1 && step <= Catalog.MasterySteps.Length ? Catalog.MasterySteps[step - 1] : 0; }

        void AddMastery(ProgressionAward a, string weapon, long points)
        {
            int before = MasteryStep(weapon); Profile.AddMastery(weapon, points); int after = MasteryStep(weapon);
            for (int step = before + 1; step <= after; step++)
            {
                bool real = step < Catalog.MasterySteps.Length ? SkinCount(weapon) > step : HasFinish(weapon);
                a.Mastery.Add(new ProgressionMastery { Weapon = weapon, Step = step, Skin = real });
                if (!real) a.Lines.Add(new ProgressionLine("MASTERY WITH THE " + (Catalog.NameOf(Catalog.ItemId(weapon)) ?? weapon.ToUpperInvariant()), Catalog.Xp.SkinInstead));
            }
        }

        // ---------- patches (spec 17.2) ----------

        public bool PatchEarned(string id) { return Profile.Counter("patch:" + id) > 0; }
        public long PatchProgress(ProgressionCatalog.Patch p) { return p.Counter == "level" ? Level : p.Counter == "bosses" ? Bosses : Profile.Counter(p.Counter); }
        public int PatchCount { get { int n = 0; foreach (var p in Catalog.Patches) if (PatchEarned(p.Id)) n++; return n; } }
        /// <summary>TOP OF THE BILL is plated again every five levels after 30: 0 plain, 1 steel, 2 brass, 3 gold, 4 black.</summary>
        public int PatchPlate { get { return Level < Catalog.LevelCap ? 0 : Math.Min(4, (Level - Catalog.LevelCap) / 5); } }
        public static readonly string[] BossIds = { "riot", "splitlip", "vandal", "headliner" };
        public int Bosses { get { int n = 0; foreach (var b in BossIds) if (Profile.Beaten(b)) n++; return n; } }

        /// <summary>Sews on every patch whose goal is met and opens its outfit. Safe to call at any time.</summary>
        public List<ProgressionCatalog.Patch> SewPatches()
        {
            var sewn = new List<ProgressionCatalog.Patch>();
            foreach (var p in Catalog.Patches)
            {
                if (PatchEarned(p.Id) || PatchProgress(p) < p.Count) continue;
                Profile.AddCounter("patch:" + p.Id, 1); sewn.Add(p);
                if (!string.IsNullOrEmpty(p.Opens)) Profile.Unlock(p.Opens, "patch:" + p.Id, UtcNow());
            }
            return sewn;
        }
    }

    /// <summary>A mastery step reached in an event. Skin false: that gun has no skin for it, so it paid XP instead.</summary>
    public sealed class ProgressionMastery { public string Weapon; public int Step; public bool Skin; }
}
