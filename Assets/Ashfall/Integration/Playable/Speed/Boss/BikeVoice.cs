#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// The engine of whoever rides nearest to you, so a hoverbike is heard before it is seen. One loop for all of them: every bike
    /// reports where it is each frame, the closest one sounds, and the loop stops by itself once nobody reports any more.
    /// </summary>
    public static class BikeVoice
    {
        const string Loop = "bike_loop"; const float Reach = 90f;
        static Transform ear; static Vector3 near, shown; static float gap = float.PositiveInfinity, pace, heard = -9f; static bool on;

        /// <summary>A bike with somebody on it, this frame.</summary>
        internal static void Hear(Vector3 at, float speed)
        {
            if (ear == null) { var l = Object.FindAnyObjectByType<AudioListener>(); if (l == null) return; ear = l.transform; }
            float d = Vector3.Distance(at, ear.position); if (d >= gap || d > Reach) return; gap = d; near = at + Vector3.up * .5f; pace = speed;
        }

        /// <summary>Once a frame, after everybody has moved.</summary>
        internal static void Step()
        {
            float now = Time.time;
            if (!float.IsPositiveInfinity(gap))
            {
                // Gliding from one bike to the next keeps the sound from jumping across your head.
                shown = on ? Vector3.Lerp(shown, near, 1f - Mathf.Exp(-14f * Time.deltaTime)) : near; on = true; heard = now;
                SpeedModifierBus.RaiseSfx("loop:" + Loop, shown, Mathf.Lerp(.35f, 1f, Mathf.Clamp01(pace / 30f)) * Mathf.Clamp01((Reach - gap) / 30f)); gap = float.PositiveInfinity; return;
            }
            if (on && now - heard > .2f) { on = false; SpeedModifierBus.RaiseSfx("stop:" + Loop, Vector3.zero, 0f); }
        }
    }
}
#endif
