#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System.Reflection;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the editor smoke needs from a MIXTAPE (the editor assembly cannot see internals). Never in a build.</summary>
    public static class SpeedMixtapeTest
    {
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        public static bool On { get { return SpeedMixtape.Active != null; } }
        public static bool Break { get { return On && SpeedMixtape.Active.Waiting; } }
        public static bool Over { get { return On && SpeedMixtape.Active.Tape.Over; } }
        public static int Done { get { return On ? SpeedMixtape.Active.Tape.Done : -1; } }
        public static string Table { get { if (!On) return "-"; string s = ""; foreach (var p in SpeedMixtape.Active.Tape.Table()) s += p.Rank + " " + p.Name + " " + p.Total + " (+" + p.Gain + ")  "; return s; } }
        public static int Bodies { get { var b = R26BotRuntime.Active; return b == null ? 0 : b.BodyCount; } }
        /// <summary>Tears the PLAY THE TAPE tab, like a hand would.</summary>
        public static bool PressPlay(R23PlayableLoop loop) { foreach (var tab in loop.UI.GetComponentsInChildren<ZineTearTab>()) if (tab.name == "Tear tab PLAY TAPE" && tab.Interactable) { typeof(ZineControl).GetMethod("Fire", Any).Invoke(tab, null); return true; } return false; }
        /// <summary>The song ends now, with the places as they are.</summary>
        public static bool EndSong(R23PlayableLoop loop)
        {
            if (loop.Heist != null) { if (loop.Heist.Complete) return false; typeof(SkyjackRun).GetMethod("Finish", Any).Invoke(loop.Heist, new object[] { false }); return true; }
            if (!loop.MatchActive) return false; typeof(R23PlayableLoop).GetMethod("RequestMatchEndOrWarmup", Any).Invoke(loop, null); return true;
        }
        public static bool Pick(int card) { if (SpeedPosters.Current == null) return false; SpeedPosters.Current.Take(card); return true; }
    }
}
#endif
