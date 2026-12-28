using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    public enum RiffFamily { Gas, Road, Noise, Nerve }

    /// <summary>One power of the ALL-NIGHTER (0.3.0 spec 17.1). Rules: what the poster says at one, two and three of it.</summary>
    public sealed class Riff
    {
        public readonly string Id, Name; public readonly RiffFamily Family; public readonly string[] Rules;
        /// <summary>What it does at each stack, in its own unit (share, meters, seconds, damage).</summary>
        public readonly float[] Value;
        public Riff(string id, string name, RiffFamily family, float a, float b, float c, string one, string two, string three)
        { Id = id; Name = name; Family = family; Value = new[] { a, b, c }; Rules = new[] { one, two, three }; }
        public string Rule(int stack) { return Rules[Math.Max(1, Math.Min(3, stack)) - 1]; }
    }

    /// <summary>Two riffs that turn into something new when you hold both. The game never lists them.</summary>
    public sealed class Duet
    {
        public readonly string Id, Name, A, B, Rule;
        public Duet(string id, string name, string a, string b, string rule) { Id = id; Name = name; A = a; B = b; Rule = rule; }
    }

    public static class Riffs
    {
        public const int MaxStack = 3;

        public static readonly Riff[] All =
        {
            new Riff("pilot_light", "PILOT LIGHT", RiffFamily.Gas, .40f, .60f, .80f, "Kills refill 40% of your jet fuel", "Kills refill 60% of your jet fuel", "Kills refill 80% of your jet fuel"),
            new Riff("hard_landing", "HARD LANDING", RiffFamily.Gas, 8f, 10f, 12f, "Drop 15 m and land: a shockwave 8 m wide", "Drop 15 m and land: 10 m wide, hits harder", "Drop 15 m and land: 12 m wide, flattens them"),
            new Riff("slam_dance", "SLAM DANCE", RiffFamily.Gas, 80f, 120f, 170f, "Fly into them at 35 m/s: 80 damage", "Fly into them at 35 m/s: 120 damage", "Fly into them at 35 m/s: 170 damage"),
            new Riff("redline", "REDLINE", RiffFamily.Gas, 2.6f, 3.0f, 3.4f, "Speed damage goes up to 2.6 times", "Speed damage goes up to 3 times", "Speed damage goes up to 3.4 times"),
            new Riff("slow_burn", "SLOW BURN", RiffFamily.Gas, .50f, .35f, .20f, "HEAT drains half as fast", "HEAT drains at a third of the pace", "HEAT hardly drains at all"),
            new Riff("chain_reaction", "CHAIN REACTION", RiffFamily.Gas, 1f, 1.5f, 2f, "A kill in WARP adds 1 second to it", "A kill in WARP adds 1.5 seconds", "A kill in WARP adds 2 seconds"),

            new Riff("rolling_stage", "ROLLING STAGE", RiffFamily.Road, 1.2f, .7f, .35f, "Riding any road reloads your gun", "Any road reloads your gun faster", "Touch a road: your gun is full"),
            new Riff("toll_booth", "TOLL BOOTH", RiffFamily.Road, 1f, 2f, 3f, "Kills on or from a road drop health", "Road kills drop health and rounds", "Road kills drop health, rounds and armor"),
            new Riff("live_wire", "LIVE WIRE", RiffFamily.Road, 34f, 50f, 70f, "Enemies who touch your road get shocked", "Your road shocks harder", "Your road shocks harder still"),
            new Riff("lit_fuse", "LIT FUSE", RiffFamily.Road, 90f, 130f, 180f, "Shoot your road: it blows along its length", "A longer fuse and a bigger bang", "The whole road goes up"),
            new Riff("long_play", "LONG PLAY", RiffFamily.Road, 2f, 2.6f, 3.2f, "Your road lasts twice as long, half again as wide", "Your road lasts longer and gets wider", "Your road is a highway"),
            new Riff("ghost_note", "GHOST NOTE", RiffFamily.Road, 3f, 4.5f, 6f, "Leave a road: they lose you for 3 seconds", "Leave a road: they lose you for 4.5 seconds", "Leave a road: they lose you for 6 seconds"),

            new Riff("power_chord", "POWER CHORD", RiffFamily.Noise, 4f, 5.5f, 7f, "Headshot kills blast 4 m around", "Headshot kills blast 5.5 m around", "Headshot kills blast 7 m around"),
            new Riff("downstroke", "DOWNSTROKE", RiffFamily.Noise, 3f, 4f, 5f, "First shot after a reload hits 3 times as hard", "First shot after a reload hits 4 times as hard", "First shot after a reload hits 5 times as hard"),
            new Riff("feedback_loop", "FEEDBACK LOOP", RiffFamily.Noise, 5f, 4f, 3f, "Every 5th hit jumps to two more of them", "Every 4th hit jumps to two more of them", "Every 3rd hit jumps to two more of them"),
            new Riff("double_time", "DOUBLE TIME", RiffFamily.Noise, 1.25f, 1.4f, 1.6f, "Half a HEAT bar or more: fire 25% faster", "Half a HEAT bar or more: fire 40% faster", "Half a HEAT bar or more: fire 60% faster"),
            new Riff("smashed_guitar", "SMASHED GUITAR", RiffFamily.Noise, 70f, 110f, 160f, "Melee kills throw a shockwave forward", "Melee kills throw a bigger shockwave", "Melee kills clear the room"),
            new Riff("wall_of_sound", "WALL OF SOUND", RiffFamily.Noise, 2f, 3f, 4f, "Grenades and rockets split in three", "Grenades and rockets split in four", "Grenades and rockets split in five"),

            new Riff("thick_skin", "THICK SKIN", RiffFamily.Nerve, 40f, 70f, 100f, "40 armor at the start of every wave", "70 armor at the start of every wave", "Full armor at the start of every wave"),
            new Riff("blood_drive", "BLOOD DRIVE", RiffFamily.Nerve, 15f, 25f, 35f, "Kills at speed heal 15", "Kills at speed heal 25", "Kills at speed heal 35"),
            new Riff("roadie", "ROADIE", RiffFamily.Nerve, 1f, 2f, 3f, "A ground drone fights beside you every wave", "Your drone comes back once a wave", "Your drone comes back twice a wave"),
            new Riff("merch_table", "MERCH TABLE", RiffFamily.Nerve, 6f, 4f, 2.5f, "Pickups come back in 6 seconds, not 14", "Pickups come back in 4 seconds", "Pickups come back almost at once"),
            new Riff("hold_music", "HOLD MUSIC", RiffFamily.Nerve, 1.5f, 2.2f, 3f, "Your blasts freeze them for 1.5 seconds", "Your blasts freeze them for 2.2 seconds", "Your blasts freeze them for 3 seconds"),
            new Riff("second_encore", "SECOND ENCORE", RiffFamily.Nerve, 1f, 2f, 3f, "Once a night, dying sets off a WARP instead", "One more: dying sets off a WARP instead", "One more: dying sets off a WARP instead"),
        };

        public static readonly Duet[] Duets =
        {
            new Duet("mains_hum", "MAINS HUM", "live_wire", "long_play", "Shocks run down the whole road and jump off it"),
            new Duet("pinball", "PINBALL", "slam_dance", "pilot_light", "Every body you hit throws you at the next one"),
            new Duet("full_chord", "FULL CHORD", "power_chord", "downstroke", "Every reload loads one exploding shot"),
            new Duet("cash_out", "CASH OUT", "lit_fuse", "toll_booth", "A road that blows up pays out health and rounds"),
        };

        /// <summary>The eight everybody has on the first night.</summary>
        public static readonly string[] Start = { "pilot_light", "hard_landing", "rolling_stage", "toll_booth", "power_chord", "downstroke", "thick_skin", "blood_drive" };

        static readonly Dictionary<string, Riff> byId = Index();
        static Dictionary<string, Riff> Index() { var d = new Dictionary<string, Riff>(StringComparer.Ordinal); foreach (var r in All) d.Add(r.Id, r); return d; }
        public static Riff Find(string id) { Riff r; return id != null && byId.TryGetValue(id, out r) ? r : null; }
        public static Duet FindDuet(string id) { foreach (var d in Duets) if (d.Id == id) return d; return null; }
        /// <summary>The duet these two make, or null.</summary>
        public static Duet DuetOf(string a, string b) { foreach (var d in Duets) if (d.A == a && d.B == b || d.A == b && d.B == a) return d; return null; }
    }

    /// <summary>What you hold tonight.</summary>
    public sealed class RiffHand
    {
        readonly Dictionary<string, int> stacks = new Dictionary<string, int>(StringComparer.Ordinal);
        readonly List<string> order = new List<string>(), duets = new List<string>();
        /// <summary>In the order you first picked them.</summary>
        public IList<string> Order { get { return order; } }
        public IList<string> DuetIds { get { return duets; } }
        public int Picks { get; private set; }

        public int Stack(string id) { int n; return id != null && stacks.TryGetValue(id, out n) ? n : 0; }
        public bool Has(string id) { return Stack(id) > 0; }
        public bool HasDuet(string id) { return duets.Contains(id); }
        /// <summary>The value at the current stack, or otherwise when you do not hold it.</summary>
        public float Value(string id, float otherwise)
        {
            int n = Stack(id); var r = n > 0 ? Riffs.Find(id) : null;
            return r == null ? otherwise : r.Value[Math.Min(Riffs.MaxStack, n) - 1];
        }

        /// <summary>Takes a riff (a signed poster counts twice). Returns the duet it completed, or null.</summary>
        public Duet Add(string id, int times = 1)
        {
            if (Riffs.Find(id) == null || times <= 0) return null;
            int had = Stack(id); Picks++;
            stacks[id] = Math.Min(Riffs.MaxStack, had + times);
            if (had > 0) return null;
            order.Add(id);
            foreach (var d in Riffs.Duets)
                if ((d.A == id && Has(d.B) || d.B == id && Has(d.A)) && !duets.Contains(d.Id)) { duets.Add(d.Id); return d; }
            return null;
        }

        public void Clear() { stacks.Clear(); order.Clear(); duets.Clear(); Picks = 0; }
    }

    /// <summary>
    /// Deals the posters. The same night (seed), hand and wave always deal the same posters, so TONIGHT is one night for everybody.
    /// Never a riff that is already at three; three different families whenever that is possible; from the third deal on at least
    /// one poster builds on something you hold, so a run always goes somewhere.
    /// </summary>
    public sealed class RiffDealer
    {
        readonly int seed; readonly List<Riff> open = new List<Riff>();
        public int Open { get { return open.Count; } }

        public RiffDealer(int seed, Func<string, bool> unlocked)
        {
            this.seed = seed;
            foreach (var r in Riffs.All) if (unlocked == null || unlocked(r.Id)) open.Add(r);
        }

        public Riff[] Deal(RiffHand hand, int deal, int count)
        {
            var rng = new Random(unchecked(seed * 486187739 + deal * 16777619 + 7));
            var pool = new List<Riff>(); foreach (var r in open) if (hand.Stack(r.Id) < Riffs.MaxStack) pool.Add(r);
            var dealt = new List<Riff>(count); var families = new HashSet<RiffFamily>();
            while (dealt.Count < count && pool.Count > 0)
            {
                bool fresh = false; foreach (var r in pool) if (!families.Contains(r.Family)) { fresh = true; break; }
                bool build = deal >= 2 && dealt.Count == 0 && AnyHeld(pool, hand);
                float sum = 0f; foreach (var r in pool) sum += Weight(r, hand, families, fresh, build);
                double roll = rng.NextDouble() * sum; Riff take = null;
                foreach (var r in pool) { float w = Weight(r, hand, families, fresh, build); if (w <= 0f) continue; take = r; roll -= w; if (roll < 0) break; }
                if (take == null) break;
                dealt.Add(take); families.Add(take.Family); pool.Remove(take);
            }
            // The builder is not always the left one.
            for (int i = dealt.Count - 1; i > 0; i--) { int j = rng.Next(i + 1); var t = dealt[i]; dealt[i] = dealt[j]; dealt[j] = t; }
            return dealt.ToArray();
        }

        static bool AnyHeld(List<Riff> pool, RiffHand hand) { foreach (var r in pool) if (Builds(r, hand)) return true; return false; }
        static bool Builds(Riff r, RiffHand hand) { return hand.Has(r.Id) || Partner(r, hand); }
        static bool Partner(Riff r, RiffHand hand)
        {
            if (hand.Has(r.Id)) return false;
            foreach (var d in Riffs.Duets) if (d.A == r.Id && hand.Has(d.B) || d.B == r.Id && hand.Has(d.A)) return true;
            return false;
        }

        static float Weight(Riff r, RiffHand hand, HashSet<RiffFamily> families, bool fresh, bool build)
        {
            if (fresh && families.Contains(r.Family) || build && !Builds(r, hand)) return 0f;
            return hand.Has(r.Id) ? 1.3f : Partner(r, hand) ? 1.7f : 1f;
        }
    }
}
