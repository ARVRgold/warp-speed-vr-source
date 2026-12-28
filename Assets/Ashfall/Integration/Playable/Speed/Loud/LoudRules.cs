using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// LOUD RULES (0.3.0): one-tap twists on top of the ordinary match rules. One rule key ("loud") carries them, so rooms sync them
    /// like any other rule. DOUBLE BILL (level 29) allows two at once. Free of Unity on purpose: the rules class reads it.
    /// </summary>
    public static class LoudRules
    {
        [Flags] public enum Kind { None = 0, Katanas = 1, LowGravity = 2, Glass = 4, LightsOut = 8, TankNight = 16, WarpNight = 32 }

        public sealed class Entry { public Kind Kind; public string Id, Name, Line, Short; public Entry(Kind kind, string id, string name, string line, string brief) { Kind = kind; Id = id; Name = name; Line = line; Short = brief; } }
        public static readonly Entry[] All =
        {
            new Entry(Kind.Katanas, "katanas", "KATANAS ONLY", "Blades for everyone. No guns, no grenades", "Blades for everyone"),
            new Entry(Kind.LowGravity, "low_gravity", "LOW GRAVITY", "Jump over houses. Hang in the air", "Jump over houses"),
            new Entry(Kind.Glass, "glass", "GLASS", "One hit kills. You too", "One hit kills"),
            new Entry(Kind.LightsOut, "lights_out", "LIGHTS OUT", "Only roads, muzzle flashes and HEAT", "Follow the glow"),
            new Entry(Kind.TankNight, "tank_night", "TANK NIGHT", "A tank for you at every drop. They bring launchers", "A tank at every drop"),
            new Entry(Kind.WarpNight, "warp_night", "WARP NIGHT", "HEAT never drops below half", "Always half hot"),
        };
        public const string None = "none";
        public const string UnlockPrefix = "rule:", DoubleBill = "rule:double_bill";

        public static Entry Find(string id) { foreach (var e in All) if (e.Id == id) return e; return null; }
        public static Kind Parse(string text)
        {
            Kind k = Kind.None; if (string.IsNullOrEmpty(text) || text == None) return k;
            foreach (var part in text.Split('+')) { var e = Find(part); if (e != null) k |= e.Kind; }
            return k;
        }
        /// <summary>At most two, always in the same order: a rule value must have one spelling. Null for anything it does not know.</summary>
        public static string Canonical(string text)
        {
            if (string.IsNullOrEmpty(text) || text.Length > 32) return null; if (text == None) return None;
            foreach (var part in text.Split('+')) if (Find(part) == null) return null;
            return Format(Parse(text));
        }
        public static string Format(Kind kinds)
        {
            var parts = new List<string>(); foreach (var e in All) if ((kinds & e.Kind) != 0 && parts.Count < 2) parts.Add(e.Id);
            return parts.Count == 0 ? None : string.Join("+", parts.ToArray());
        }
        public static string Names(Kind kinds)
        {
            var parts = new List<string>(); foreach (var e in All) if ((kinds & e.Kind) != 0) parts.Add(e.Name); return parts.Count == 0 ? "OFF" : string.Join(" + ", parts.ToArray());
        }
        /// <summary>Tap one on or off. With DOUBLE BILL a second one joins the first; otherwise it takes its place.</summary>
        public static Kind Toggle(Kind now, Kind tapped, bool doubleBill)
        {
            if ((now & tapped) != 0) return now & ~tapped;
            if (doubleBill && now != Kind.None && !Clash(now, tapped)) { int n = 0; foreach (var e in All) if ((now & e.Kind) != 0) n++; if (n < 2) return now | tapped; }
            return tapped;
        }
        /// <summary>Blades and tanks do not go together.</summary>
        static bool Clash(Kind a, Kind b) { var both = a | b; return (both & (Kind.Katanas | Kind.TankNight)) == (Kind.Katanas | Kind.TankNight); }

        /// <summary>What KATANAS ONLY leaves in the match.</summary>
        static readonly string[] BladeNight = { "katana", "excalibur", "cyberblade", "knife", "jetpack", "grapple", "banana", "soda", "shaker", "backpack", "shield", "axe" };
        public static bool Allows(Kind kinds, string item) { return (kinds & Kind.Katanas) == 0 || Array.IndexOf(BladeNight, item) >= 0; }

        /// <summary>The rules of the match that is running (on every device), or None.</summary>
        public static Kind Running { get; private set; }
        public static bool On(Kind kind) { return (Running & kind) != 0; }
        /// <summary>How much of the usual pull is left when you fall, jump or climb.</summary>
        public const float LowGravityShare = .38f;
        public static event Action Changed;
        public static void Run(Kind kinds) { if (kinds == Running) return; Running = kinds; var c = Changed; if (c != null) c(); }
    }
}
