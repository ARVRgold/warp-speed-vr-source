#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// "You have a WARP. Use it." In the first playtest the meter stood full for most of half an hour and one WARP was flown: the
    /// gloves glowed, but nothing said what to do. Until you have flown six, a full meter puts the stick move over the HUD band and
    /// thumps both hands; after that it only speaks up when a full meter has been waiting for a long time.
    /// </summary>
    public static class WarpPrompt
    {
        const string Key = "speed.warp.flown2"; // 2: the move changed in 0.4.1, everybody learns it once more
        public const int Lessons = 6;
        static float ready, until, next; static int flown = -1;

        /// <summary>The HUD band shows the prompt right now.</summary>
        public static bool On { get; private set; }
        /// <summary>How far both grips have been held (0 to 1): fills the tag.</summary>
        public static float Fill { get; internal set; }
        public static int Flown { get { if (flown < 0) flown = PlayerPrefs.GetInt(Key, 0); return flown; } }

#if UNITY_EDITOR
        internal static void Forget() { flown = 0; ready = until = next = 0f; On = false; }
#endif
        /// <summary>A WARP the player asked for.</summary>
        public static void Used()
        {
            On = false; ready = 0f;
            if (Flown < Lessons) { flown++; PlayerPrefs.SetInt(Key, flown); }
        }

        /// <param name="full">The meter is full and could be spent this frame.</param>
        public static void Step(float dt, bool full)
        {
            if (!full || SpeedControlsConfig.BoostChargeTrigger == SpeedBoostChargeTrigger.Off) { On = false; ready = until = next = 0f; return; }
            bool learning = Flown < Lessons;
            ready += dt;
            if (On) { if (ready >= until) { On = false; next = ready + (learning ? 5f : 25f); } return; }
            if (ready < Mathf.Max(next, learning ? .8f : 14f)) return;
            On = true; until = ready + (learning ? 7f : 4f);
            SpeedHeat.Haptic(.9f, .1f);
        }
    }
}
#endif
