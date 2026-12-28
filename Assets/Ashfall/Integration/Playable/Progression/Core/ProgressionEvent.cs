using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 event summary (spec section 3): what one race, match, wave run or SOUNDCHECK produced, built once at its end
    /// by the game and read by every progress track. Counts the game does not measure stay zero.
    /// </summary>
    public sealed class ProgressionEvent
    {
        public const string Match = "match", Waves = "waves", Race = "race", Soundcheck = "soundcheck", Trial = "trial", Gig = "gig", Tape = "mixtape", Pit = "pit";

        public string Kind = Match;
        /// <summary>Quick Match preset (team_respawn, team_revive, free_for_all, waves) or "encore" for a race.</summary>
        public string Mode;
        /// <summary>Catalog-style place id: "map:amp-sky" or "track:soundhole".</summary>
        public string Place;
        public double Seconds, ActiveSeconds;
        /// <summary>Present at the end (not left early).</summary>
        public bool Finished;
        public bool Online, Host;
        /// <summary>Other people who finished the event with you (crowd bonus).</summary>
        public int OtherHumans;
        /// <summary>easy, medium, hard or nightmare; null when there were no bots.</summary>
        public string Difficulty;
        /// <summary>Opponents you could score against (bots and people on the other side, everyone else in FREE FOR ALL).</summary>
        public int Opponents;

        // combat
        public int Kills, Assists, Revives, HeadshotKills, SpeedKills, MultiKills, MeleeKills, VehicleKills, Deaths;
        public int StreaksEarned, StreakKills;
        /// <summary>Team modes: your side won. FREE FOR ALL and races use Placement.</summary>
        public bool Win;
        public int Placement;
        public int Wave;

        // racing
        public bool RaceComplete;
        public double RaceSeconds;
        public int Rings, GoldRings, RivalHits, SourNotes, CleanLaps, Laps;

        // career (set by the game after it booked the result in the profile)
        /// <summary>Stars and time-trial medals (bit 0 bronze, 1 silver, 2 gold) won for the first time.</summary>
        public int NewStars, NewMedals;
        /// <summary>The VOLUME that was survived for the first time, 0 for none.</summary>
        public int FirstVolume, Volume;
        public bool NightSurvived, TonightFirst;
        public int Warps;
        /// <summary>THE PIT: foes beaten, kinds beaten for the first time, picks found, and whether this floor was never beaten before.</summary>
        public int Foes, NewFoes, PitPicks;
        public bool FirstClear;
        /// <summary>Lifetime counters this event adds to (road_m, groove_m, ultralights) or may raise (top_speed, longest_glide).</summary>
        public readonly Dictionary<string, double> Sums = new Dictionary<string, double>(StringComparer.Ordinal), Maxes = new Dictionary<string, double>(StringComparer.Ordinal);
        public void Sum(string key, double amount) { if (!(amount > 0) || double.IsInfinity(amount)) return; double had; Sums.TryGetValue(key, out had); Sums[key] = had + amount; }
        public void Max(string key, double value) { double had; if (!(value > 0) || double.IsInfinity(value) || Maxes.TryGetValue(key, out had) && had >= value) return; Maxes[key] = value; }

        // weapons (game ids: mk18, katana, frag)
        public readonly Dictionary<string, int> WeaponKills = new Dictionary<string, int>(StringComparer.Ordinal);
        public readonly Dictionary<string, int> WeaponHits = new Dictionary<string, int>(StringComparer.Ordinal);
        public readonly HashSet<string> WeaponsUsed = new HashSet<string>(StringComparer.Ordinal);

        public DateTime EndedLocal = DateTime.Now;

        public void AddKill(string weapon) { Kills++; if (!string.IsNullOrEmpty(weapon)) { int n; WeaponKills.TryGetValue(weapon, out n); WeaponKills[weapon] = n + 1; WeaponsUsed.Add(weapon); } }
        public void AddHit(string weapon) { if (string.IsNullOrEmpty(weapon)) return; int n; WeaponHits.TryGetValue(weapon, out n); WeaponHits[weapon] = n + 1; WeaponsUsed.Add(weapon); }
    }

    public sealed class ProgressionLine
    {
        public string Label;
        public long Xp;
        public ProgressionLine(string label, long xp) { Label = label; Xp = xp; }
        public override string ToString() { return Label + " " + (Xp >= 0 ? "+" : "") + Xp; }
    }

    /// <summary>What one event earned: the tally lines, the level before and after, and what opened.</summary>
    public sealed class ProgressionAward
    {
        public readonly List<ProgressionLine> Lines = new List<ProgressionLine>();
        public long Total, XpBefore, XpAfter;
        public int LevelBefore, LevelAfter;
        public readonly List<ProgressionCatalog.Unlock> Opened = new List<ProgressionCatalog.Unlock>();
        /// <summary>Feat progress this event moved (id, count so far, count needed) for locked guns you picked up.</summary>
        public readonly List<KeyValuePair<string, int>> FeatProgress = new List<KeyValuePair<string, int>>();
        public bool FirstOfDay, PersonalBest, FirstFinish;
        /// <summary>Picks waiting for the player, mastery steps reached and patches sewn on.</summary>
        public int PicksOwed;
        public readonly List<ProgressionMastery> Mastery = new List<ProgressionMastery>();
        public readonly List<ProgressionCatalog.Patch> Patches = new List<ProgressionCatalog.Patch>();
        public ProgressionCatalog.Unlock Next;
        public bool LeveledUp { get { return LevelAfter > LevelBefore; } }
    }
}
