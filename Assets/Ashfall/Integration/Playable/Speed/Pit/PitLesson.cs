#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.Input;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The test player in level 0 (0.5.1): does the safe tries about a button with its own hands. Holds the wheel button, points at the axe, lets go; taps the same button for bare hands; squeezes the free hand's trigger for the map. All through the game's own input, so a lesson nobody can pass shows up here.</summary>
    internal sealed partial class PitWalker
    {
        float lesson, down; int asked, tries;
        bool LessonStep(float dt)
        {
            var stage = Stage; var on = stage == null || !stage.Entered || stage.You == null || stage.You.Down || stage.You.Grip != null || Frozen ? null : stage.Run.Script as Floors.OnAir; int what = on == null ? 0 : on.Asks(stage.You); if (what != asked) { if (asked != 0 && what == 0) Debug.Log("PIT LESSON " + asked + (lesson > 149f ? " NOT by hand, the helper did it after " : " done by hand after ") + lesson.ToString("0.0") + " s, tries " + tries); asked = what; lesson = 0f; tries = 0; } if (what == 0) return false;
            var you = stage.You; clock += dt; lesson += dt; still = 0f; last = you.Feet; Aim = null; int main = Rig.PrimaryHand == 0 ? 0 : 1; hand[0] = new HandSample { Tracked = true }; hand[1] = new HandSample { Tracked = true }; look = PitNav.Flat(look).normalized; if (look == Vector3.zero) look = Vector3.forward; Doing = "learns";
            Rig.SmokeBody(Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg, -5f, false, false, false, 0f, dt, 0f); var head = Rig.Head.transform; var r = Vector3.Cross(Vector3.up, look); for (int i = 0; i < 2; i++) Hold(i, head.position + Vector3.down * .3f + r * (i == 0 ? -.19f : .19f) + look * .4f, Vector3.up, look);
            float t = lesson % 2.4f; if (lesson - dt < 0f || t < dt) tries++; if (what == 1)
            {
                bool held = t > .5f && t < 1.7f; if (!held) down = 0f; else { down += Time.unscaledDeltaTime; if (t + dt >= 1.7f && down < .3f) lesson -= dt; } /* the wheel goes by the clock on the wall, a test runs nine times as fast */ if (held) { if (main == 0) hand[0].Primary = true; else hand[1].Primary = true; } var wheel = Loop.WeaponWheel; if (t > .9f && wheel != null && (wheel.Active || t < 1.9f)) { int s = wheel.SectorOf("axe"); if (s >= 0) { var from = (main == 0 ? Rig.Left : Rig.Right).position; Hold(main, from, Vector3.up, (wheel.FixtureSectorPoint(s) - from).normalized); } }
            }
            else if (what == 2 || what == 4) { if (t > .5f && t < .5f + Mathf.Max(.08f, dt * 1.5f)) { if (main == 0) hand[0].Primary = true; else hand[1].Primary = true; } }
            else hand[1 - main].Trigger = t > .5f && t < 1.6f ? 1f : 0f;
            for (int i = 0; i < 2; i++) { var p = Rig.transform.InverseTransformPoint((i == 0 ? Rig.Left : Rig.Right).position); hand[i].Position = new Core.Float3(p.x, p.y, p.z); } Rig.SmokeTrackedHands(hand[0], hand[1]); return true;
        }
    }
}

namespace Ashfall.Integration.Playable.Input
{
    public sealed partial class R23WeaponWheel
    {
        /// <summary>For the test player: where on the wheel something lies, -1 if it is not there.</summary>
        internal int SectorOf(string weapon) { for (int i = 0; i < state.Capacity; i++) { var s = state.Slot(i); if (s != null && (s.WeaponId.IndexOf(weapon, StringComparison.OrdinalIgnoreCase) >= 0 || s.Id.IndexOf(weapon, StringComparison.OrdinalIgnoreCase) >= 0)) return R23WeaponWheelRules.SectorForSlot(i); } return -1; }
    }
}
#endif
