#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Globalization;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// The test player as somebody who loves the walls (0.5.1): in a fight he flings himself to the nearest wall, hangs there and shoots, lets go and flings himself away, again and again.
    /// "-ashfallNetBotPitFling 7:3" = every 7 seconds, hanging 3 seconds. What a fight costs him, against the same player on foot, says whether flinging is fun or free.
    /// </summary>
    internal sealed partial class PitWalker
    {
        internal static float FlingEvery = -1f, FlingHangs; internal static int Flung, Hung_; float flingIn = 3f, hangs, flies; Vector3 flingTo; bool flung;
        static void FlingArgs()
        {
            FlingEvery = 0f; var a = Environment.GetCommandLineArgs(); for (int i = 0; i + 1 < a.Length; i++) if (a[i] == "-ashfallNetBotPitFling") { var p = a[i + 1].Split(':'); float.TryParse(p[0], NumberStyles.Float, CultureInfo.InvariantCulture, out FlingEvery); if (p.Length > 1) float.TryParse(p[1], NumberStyles.Float, CultureInfo.InvariantCulture, out FlingHangs); }
        }
        static Vector3 Hangs(PitSelf you) { return Vector3.zero; }
        void Flings(PitSelf you, float dt)
        {
            if (FlingEvery < 0f) FlingArgs(); if (FlingEvery <= 0f) return; var run = Stage.Run; if (you.Ride == Hangs) { hangs -= dt; if (hangs > 0f && you.Standing && you.Grip == null && you.Slips9 <= 0f) return; you.Ride = null; if (!you.Standing || you.Grip != null || you.Slips9 > 0f) return; Fling_(you, Away(run, you)); return; }
            if (flung)
            {
                flies += dt; if (flies > .25f && (Rig.Supported || flies > 2.5f)) { flung = false; flingIn = FlingEvery; return; } RaycastHit hit; if (FlingHangs > 0f && flies > .15f && you.Ride == null && you.Slips9 <= 0f && you.Feet.y > run.OnFloor(you.Feet).y + 1f && Physics.SphereCast(you.Chest, .15f, PitNav.Flat(flingTo).normalized, out hit, .7f, run.Floor.Mask, QueryTriggerInteraction.Ignore)) { you.Ride = Hangs; hangs = FlingHangs; Hung_++; flung = false; flingIn = FlingEvery; }
                return;
            }
            if ((flingIn -= dt) > 0f || Aim == null || !you.Standing || you.Grip != null || you.Ride != null || !Rig.Supported || run.Water.On || run.Script.Slug == "block-party") return; float best = 0f; var way = Vector3.zero; for (int i = 0; i < 12; i++) { var d = Quaternion.Euler(0f, i * 30f + Flung * 11f, 0f) * Vector3.forward; RaycastHit hit; if (!Physics.Raycast(you.Head, d, out hit, 9f, run.Floor.Mask, QueryTriggerInteraction.Ignore) || hit.distance < 1.5f || Mathf.Abs(hit.normal.y) > .4f) continue; float score = 10f - hit.distance + 3f * Vector3.Dot(d, -PitNav.Flat(Aim.Pos - you.Feet).normalized); if (score > best) { best = score; way = d; } }
            if (best <= 0f) { flingIn = 1.5f; return; } Fling_(you, way);
        }
        Vector3 Away(PitRun run, PitSelf you) { var d = Aim == null ? PitNav.Flat(-flingTo) : PitNav.Flat(you.Feet - Aim.Pos); var back = PitNav.Flat(-flingTo).normalized; d = (d.normalized + back * 1.4f).normalized; return d.sqrMagnitude < .01f ? back : d; }
        void Fling_(PitSelf you, Vector3 way) { flingTo = way; flung = true; flies = 0f; Flung++; SpeedModifierBus.RaiseVelocityImpulse((way + Vector3.up * .8f).normalized, 9.5f); }
    }
}
#endif
