#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    // 0.5.4: with friends the story often waits until everybody is there. Whoever is there already reads WAITING FOR <NAME> instead of a goal that is done
    // ("What am I supposed to do now? I was waiting for you, I guess", Dec 27, 2026). The host knows who is there; every machine shows its own line (PitStage.ShowGoal).
    internal abstract partial class PitScript
    {
        const float Patience = 1f; int waits, waitsNow; float waitsFor; bool waitsAsked; Func<PitBody, bool> atTheDoor;
        /// <summary>Host, in every frame of such a wait: is this one there already?</summary>
        protected void Waits(Func<PitBody, bool> there)
        {
            waitsAsked = true; waitsNow = 0; if (Run.Players < 2) return; int mask = 0; bool all = true; foreach (var b in Run.Bodies) if (b.Standing) { if (there(b)) mask |= 1 << b.Index; else all = false; } if (!all) waitsNow = mask;
        }
        /// <summary>Until everybody who stands is there, or for so long.</summary>
        protected IEnumerator Gathered(Func<PitBody, bool> there, float most)
        {
            for (float t = 0f; t < most; t += Dt) { bool any = false, all = true; foreach (var b in Run.Bodies) if (b.Standing) { any = true; all &= there(b); } if (any && all) yield break; Waits(there); yield return null; }
        }
        void StepWaits(float dt)
        {
            if (!waitsAsked) { waitsNow = 0; if (Bound >= 0) Waits(atTheDoor ?? (atTheDoor = b => Run.Floor.RoomAt(b.Feet) == Bound)); } waitsAsked = false;
            if (waitsNow == waits) { waitsFor = 0f; return; } waitsFor += dt; if (waitsNow != 0 && waitsFor < Patience) return; waitsFor = 0f; waits = waitsNow; Tell("waits", waits);
        }
        void NoWaits() { waits = waitsNow = 0; waitsFor = 0f; waitsAsked = false; }
    }

    internal sealed partial class PitStage
    {
        int waiters; /// <summary>The goal, or whom you are waiting for because you are there already.</summary>
        void ShowGoal()
        {
            var band = Loop == null || Loop.UI == null ? null : Loop.UI.HudBand; if (band == null) return; string wait = WaitLine(); if (wait != null) { band.SetObjective(wait); waited_ = true; return; }
            if (GoalNow.Length > 0) band.SetObjective(GoalNow); else if (waited_) band.SetObjective(""); else band.CompleteObjective(); waited_ = false;
        }
        bool waited_; internal string WaitLine()
        {
            if (waiters == 0 || You == null || (waiters & 1 << You.Index) == 0) return null; PitBody late = null; int n = 0; foreach (var b in Run.Bodies) if (b.Standing && (waiters & 1 << b.Index) == 0) { n++; late = b; }
            if (n == 0) return null; if (n > 1) return "WAITING FOR " + n + " FRIENDS"; string name = (Link == null ? late.Name : Link.NameOf(late.Index)).ToUpperInvariant(); return "WAITING FOR " + (name.Length > 16 ? name.Substring(0, 16) : name);
        }
    }
}
#endif
