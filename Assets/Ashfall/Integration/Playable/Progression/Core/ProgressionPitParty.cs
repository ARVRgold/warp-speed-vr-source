using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>THE AFTERPARTY inside the profile: the best wave on every level, alone and with friends, and which line-up played last. It is no floor: no stars, no picks, no way back in.</summary>
    public sealed partial class ProgressionProfile
    {
        public const string PitParty = "after-party";
        static string PartyKey(string what, int level, bool together) { return what + "_" + Math.Max(0, Math.Min(3, level)) + (together ? "_together" : "_alone"); }
        /// <summary>The best wave on this level, 0 for none.</summary>
        public int PartyWave(int level, bool together) { return ProgressionJson.Int(PitFloor(PitParty, false), PartyKey("wave", level, together), 0); }
        public int PartyKills(int level, bool together) { return ProgressionJson.Int(PitFloor(PitParty, false), PartyKey("kills", level, together), 0); }
        /// <summary>The best wave of all, and on which level; level -1 before the first evening.</summary>
        public int PartyBest(out int level) { int best = 0; level = -1; for (int l = 0; l < 4; l++) for (int t = 0; t < 2; t++) { int w = PartyWave(l, t == 1); if (w > 0 && w >= best) { best = w; level = l; } } return best; }
        public int PartyNights { get { return ProgressionJson.Int(PitFloor(PitParty, false), "nights", 0); } }
        /// <summary>The line-up of the last evening, -1 before the first.</summary>
        public int PartyBand { get { return ProgressionJson.Int(PitFloor(PitParty, false), "band", -1); } set { PitFloor(PitParty, true)["band"] = (double)value; } }
        /// <summary>Books an evening. True when it is a record: a higher wave, or the same one with more beaten.</summary>
        public bool BookParty(int level, bool together, int wave, int kills)
        {
            if (wave <= 0) return false; var f = PitFloor(PitParty, true); Plus(f, "nights", 1); int had = PartyWave(level, together); if (wave < had || wave == had && kills <= PartyKills(level, together)) return false;
            f[PartyKey("wave", level, together)] = (double)wave; f[PartyKey("kills", level, together)] = (double)kills; return true;
        }
    }
}
