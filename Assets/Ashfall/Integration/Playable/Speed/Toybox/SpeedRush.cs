#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Match;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// THE LAST MINUTE (0.3.0 spec): of a timed match with respawns. The song speeds up, nobody's HEAT drains and every kill counts
    /// double, so a match is never over before it is over. In a room everybody reads the host's
    /// clock (R24LanLobby.LastMinute), and the host counts the double.
    /// </summary>
    public static class SpeedRush
    {
        internal const float Seconds = 60f, Pitch = 1.06f; const int LeastLimit = 120;
        public static bool On { get; private set; }
        static float pitch = 1f; static int told;
        /// <summary>How fast the match song runs.</summary>
        internal static float MusicPitch { get { return pitch; } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { On = false; pitch = 1f; told = 0; SpeedHeat.Rush = false; }

        internal static void Step(R23PlayableLoop loop, float dt, bool playing)
        {
            var rules = playing ? loop.ActualMatchRules : null; var scores = loop.OfflineScores;
            var lobby = loop.LanRoundBound ? SpeedRoom.Lobby : null;
            bool timed = rules != null && scores != null && !scores.Finished && SpeedToybox.Rush && rules.TimeLimit >= LeastLimit && rules.Mode != "waves" && rules.Mode != "revive"; float left = timed ? rules.TimeLimit - (float)loop.MatchClock : 0f;
            if (lobby != null) { timed = rules != null && lobby.LastMinute; left = timed ? rules.TimeLimit - (float)lobby.RoundElapsed : 0f; }
            bool now = timed && left > 0f && left <= Seconds; if (now != On) { On = now; SpeedHeat.Rush = now; if (now) Begin(loop); else told = 0; }
            if (scores != null) scores.Rush = On; if (On && left <= 10f && told < 2) { told = 2; loop.UI.GigSlam("10 SECONDS", null, false); SpeedModifierBus.RaiseSfx("heat_full", Vector3.zero, .7f); }
            pitch = Mathf.MoveTowards(pitch, On ? Pitch : 1f, dt * .05f);
        }
        static void Begin(R23PlayableLoop loop)
        {
            told = 1; loop.UI.GigSlam("LAST MINUTE", loop.ActualMatchRules.Bootleg ? "THE TAPE COUNTS DOUBLE" : "KILLS COUNT DOUBLE", true); SpeedModifierBus.RaiseSfx("set_change", Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("crowd_high", Vector3.zero, .7f); SpeedVoice.Say("mc_last_minute", SpeedVoice.Call); Debug.Log("RUSH last minute");
        }
    }
}
#endif
