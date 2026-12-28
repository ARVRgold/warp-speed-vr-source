#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>One visit to THE AFTERPARTY, for the sheet in the menu: its best evening.</summary>
    internal sealed class PitNight { internal int Wave, Kills, Level, Band, Had; internal bool Record, Sold, Together; internal double Seconds; }

    /// <summary>THE AFTERPARTY in the career: open when floor 1 is beaten, not one of the floors. Its foes count for WANTED and pay like the others; what it keeps is a best wave per level, alone and together.</summary>
    internal static partial class PitCareer
    {
        /// <summary>Its place on THE PIT's page, below the floors.</summary>
        internal const int PartyRow = 99; /* behind every floor there will ever be */ /// <summary>null: the last trip went to a floor.</summary>
        internal static PitNight Night { get; private set; }
        internal static bool PartyOpen { get { return ProgressionRuntime.Service.UnlockAll || Profile.PitBeaten(PitFloors.First); } }
        /// <summary>Tonight's line-up travels in the trip's beat: drawn here, never the one of last time.</summary>
        internal static PitTrip PartyTrip(int level)
        {
            var p = Profile; p.PitLevel = level; ProgressionRuntime.Save(); int n = Floors.AfterParty.LineUps.Length, had = p.PartyBand; bool known = had >= 0 && had < n; int k = UnityEngine.Random.Range(0, known ? n - 1 : n); if (known && k >= had) k++; return new PitTrip { Slug = Floors.AfterParty.Name, Level = level, Beat = k };
        }

        static void OpenNight(PitStage stage)
        {
            var script = stage.Run.Script as Floors.AfterParty; if (script == null) return; var p = Profile; var d = new Dive { Stage = stage, Slug = script.Slug, Index = PartyRow, Level = Mathf.Clamp(stage.Trip.Level, 0, 3), Guest = stage.Link != null && !stage.Link.Host }; d.Lowest = d.Level; Report = new PitReport(); moving = false;
            Night = new PitNight { Level = d.Level, Band = script.Which }; p.PartyBand = script.Which; if (!d.Guest) p.PitLevel = d.Level; dive = d; ProgressionRuntime.Save();
            script.Broken += (wave, kills) => { if (dive == d) Evening(d, wave, kills); }; script.Checked += a => { if (dive != d) return; Company(d); Count(d); ProgressionRuntime.Save(); }; script.Performed += (word, a, b, v, text) => { if (dive != d) return; if (word == "over") Evening(d, a, b); else if (word == "sold") Night.Sold = true; };
        }
        static void Company(Dive d) { int n = Friends(d); Report.Friends = Math.Max(Report.Friends, n); Night.Together |= n > 0; }
        /// <summary>One evening is over (there may be another one before you go home: early on the party starts again by itself).</summary>
        static void Evening(Dive d, int wave, int kills)
        {
            if (wave <= 0) return; Company(d); int had = Profile.PartyWave(d.Lowest, Night.Together); bool record = Profile.BookParty(d.Lowest, Night.Together, wave, kills); if (Night.Wave == 0) Night.Had = had; if (wave > Night.Wave || wave == Night.Wave && kills > Night.Kills) { Night.Wave = wave; Night.Kills = kills; Night.Record = record && wave > Night.Had; } ProgressionRuntime.Save();
        }
        static void CloseNight(Dive d)
        {
            var script = d.Stage.Run.Script as Floors.AfterParty; Count(d); if (script != null && !script.Over) Evening(d, script.Fought, script.Kills); Night.Seconds = d.Seconds; if (Profile.PitOwed("seconds") > 5 || Profile.PitOwed("foes") > 0) Pay(d, Night.Wave >= Floors.AfterParty.Early, 0, false); pending = Night.Wave > 0; if (!pending) { Night = null; Report = null; ProgressionRuntime.Save(); }
        }
        /// <summary>For captures.</summary>
        internal static void PretendNight(PitNight night, PitReport report) { Pretend(report); Night = night; }
    }
}
#endif
