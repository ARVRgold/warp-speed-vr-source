#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>How hard it is can be changed while you are down there (0.5.1). The choice waits until nobody is left standing, or until somebody new walks on: a fight that is on goes on as it began.
    /// Stars and pay count for the easiest one that was really used. With friends the host chooses and everybody hears it.</summary>
    internal static partial class PitCareer
    {
        /// <summary>Goes to everybody through the script like its own words, so no floor may have the same one ("level" is the water of DEEP CUTS).</summary>
        internal const string LevelWord = "howhard"; static PitStage wished; static int wish = -1, stood;
        /// <summary>What is chosen: what comes next, or what is on.</summary>
        internal static int ChosenLevel(PitStage stage) { return wish >= 0 && wished == stage ? wish : Mathf.Clamp(stage.Trip.Level, 0, 3); }
        internal static bool MayChoose(PitStage stage) { return stage != null && stage.Run != null && (stage.Link == null || stage.Link.Host); }
        internal static void ChooseLevel(PitStage stage, int level)
        {
            if (!MayChoose(stage)) return; level = Mathf.Clamp(level, 0, 3); wished = stage; wish = level == Mathf.Clamp(stage.Trip.Level, 0, 3) ? -1 : level; stood = Standing(stage.Run); Profile.PitLevel = level; ProgressionRuntime.Save();
        }
        static int Standing(PitRun run) { int n = 0; foreach (var f in run.Foes) if (!f.Dead && !f.Brain.Thing) n++; return n; }
        /// <summary>Host, every step: is this the moment? The word goes to everybody (Levelled).</summary>
        internal static void StepLevel(PitStage stage, bool again = false)
        {
            if (wish < 0 || wished != stage || stage.Run.Script == null) return; if (stage.Run.Script.Done) { stage.Trip.Level = wish; wish = -1; return; } /* beaten: it is for the next one */ int now = Standing(stage.Run); if (!again && now > 0 && now <= stood) { stood = now; return; } int level = wish; wish = -1; stage.Run.Script.Tell(LevelWord, level);
        }
        /// <summary>A friend who comes in later gets to know it too.</summary>
        internal static void TellLevel(PitStage stage) { if (stage.Link != null && stage.Link.Host && stage.Run.Script != null) stage.Run.Script.Tell(LevelWord, Mathf.Clamp(stage.Trip.Level, 0, 3)); }
        /// <summary>On every machine: from now on it is this hard.</summary>
        internal static void Levelled(PitStage stage, int level)
        {
            level = Mathf.Clamp(level, 0, 3); if (level == Mathf.Clamp(stage.Trip.Level, 0, 3) && stage.Run.Level.Name == PitLevel.All[level].Name /* level 0 softens it a little */) return; stage.Trip.Level = level; stage.Run.Level = PitLevel.All[level]; var d = dive != null && dive.Stage == stage ? dive : null;
            if (d != null) { d.Level = level; d.Lowest = Math.Min(d.Lowest, level); if (d.Index == PartyRow) { if (Night != null) Night.Level = d.Lowest; } else Row(d); }
            Debug.Log("PIT LEVEL " + PitLevel.All[level].Name + " from now on, counts as " + PitLevel.All[d == null ? level : d.Lowest].Name); if (stage.Loop != null) stage.Loop.UI.HudBand?.Slam(PitLevel.All[level].Name, "FROM NOW ON", ZineTheme.Pink, ZineTheme.Toner, 1.8f);
        }
        /// <summary>What the stars count for.</summary>
        internal static int LowestLevel(PitStage stage) { return dive != null && dive.Stage == stage ? dive.Lowest : Mathf.Clamp(stage.Trip.Level, 0, 3); }
    }
}
#endif
