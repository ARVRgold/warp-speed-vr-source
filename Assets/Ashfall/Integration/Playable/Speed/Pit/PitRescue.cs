#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Nobody runs dry (0.5.1). Less than one magazine in all guns together, and a box of ammunition stands near, where one can walk (or swim, or float) to: a bell, a column of light, arrows on the floor.
    /// At most every twenty seconds. Whoever cannot get anywhere (on a ride, on the hook, in the air for long) finds it in the pocket.
    /// </summary>
    internal sealed partial class PitSelf
    {
        internal const float RescueEvery = 20f, RescueNear = 6f; /// <summary>Where the arrows lead right now (PitStage.DrawWay).</summary>
        internal Vector3? Supply; internal int Rescues, RescueSaid; float rescuedAt = -99f, rescueLook, aloft, short_;
        static readonly float[] rescueTurns = { 0f, 32f, -32f, 64f, -64f, 100f, -100f, 140f, -140f, 180f }, rescueSteps = { 3f, 2.2f, 4f, 5f };

        void Rescue(float dt)
        {
            bool floats = Swims, stands = floats || Feet.y - Run.OnFloor(Feet).y < .6f; aloft = stands && !Loop.Rig.PitCarried ? 0f : aloft + dt;
            float left = Standing && Tools.Awake && Run.Script != null && Run.Script.Started && !Run.Script.Done ? Tools.Magazines : -1f; if (left < 0f || left >= 1f) { Supply = null; short_ = 0f; return; }
            short_ += dt; if ((rescueLook -= dt) > 0f) return; rescueLook = .3f; if (Run.Alive == 0 && short_ < 5f) { Supply = null; return; } // nobody to fight: first see what the room gives
            PitItem near = null; float least = RescueNear + 1.5f; bool knows = !floats && aloft <= 0f && Run.Floor.Nav.Walkable(Feet, .3f); foreach (var i in Run.Items.All) { if (i.Gone || i.What != "ammo" || i.Had.Contains(Index)) continue; float d = Vector3.Distance(i.At, Feet); if (d < least && Mathf.Abs(i.At.y - Feet.y) < (floats ? 6f : 1.6f) && (!knows || Leads(i.At))) { least = d; near = i; } }
            Supply = near == null ? (Vector3?)null : near.At; if (near != null || Run.Clock - rescuedAt < RescueEvery) return;
            if (aloft > 0f) { if (aloft < 4f) return; rescuedAt = Run.Clock; if (!Tools.Ammo(1f)) return; Rescues++; Run.Sound?.Play("pickup_ammo", Chest, 1f); Say_("AMMO", "A FAN THREW YOU SOME"); return; }
            Vector3 at; bool falls = !Spot(floats, out at); if (falls) at = Feet + (Run.Floor.Clear(Chest, Chest + PitNav.Flat(Look).normalized * 1.3f) ? PitNav.Flat(Look).normalized * 1.1f : Vector3.zero) + Vector3.up * 1.3f;
            rescuedAt = Run.Clock; Rescues++; Debug.Log("PIT out of ammunition: a box " + Vector3.Distance(at, Feet).ToString("0.0") + " m away" + (falls ? ", falls before the feet" : floats ? ", floats" : "")); Run.Script.Request("bare", falls ? 1 : 2, at, "", this); Supply = at; Run.Sound?.Play("counter_bell", at + Vector3.up * .4f, 1f); Say_("LOW ON AMMO", floats || falls ? "A BOX FLOATS NEAR YOU" : "FOLLOW THE ARROWS TO A BOX");
        }
        /// <summary>A box behind a wall or across a gap is no help: is there a way of a few steps from it to here?</summary>
        bool Leads(Vector3 at) { float meters; return PitNav.Flat(at - Feet).magnitude < 1.2f || Run.Floor.Nav.Way(at, Feet, false, out meters).sqrMagnitude > .01f && meters < RescueNear * 2f; }
        /// <summary>The first two times on a floor in words as well.</summary>
        void Say_(string title, string sub) { Tools.Said.Add(title); if (RescueSaid++ < 2) Run.Script.Perform("slam", 1, 0, Vector3.zero, title + "|" + sub); }
        /// <summary>A free place before the eyes first, then to the sides, then behind: on the same floor, with a way to it, not beside a foe and not where something is about to go off.</summary>
        bool Spot(bool floats, out Vector3 at)
        {
            at = Feet; var ahead = PitNav.Flat(Look).normalized; if (ahead.sqrMagnitude < .5f) ahead = Vector3.forward; int room = Run.Floor.RoomAt(floats ? Chest : Feet + Vector3.up * .5f), now = Run.Script.RoomNow; if (room < 0) room = now;
            foreach (float far in rescueSteps) foreach (float turn in rescueTurns)
                {
                    var way = Quaternion.AngleAxis(turn, Vector3.up) * ahead; if (floats) { var p = Chest + way * (far * .8f) + Vector3.down * .3f; if (Run.Floor.RoomAt(p) != room || !Run.Floor.Clear(Chest, p) || Physics.CheckSphere(p, .35f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; at = p + Vector3.down * .35f; return true; }
                    var g = Run.OnFloor(Feet + way * far + Vector3.up * .6f); if (Mathf.Abs(g.y - Feet.y) > .9f || Run.Floor.RoomAt(g + Vector3.up * .4f) != room || !Run.Floor.Nav.Walkable(g, .3f) || !Run.Floor.Clear(Head, g + Vector3.up * .45f)) continue;
                    Vector3 hot; float wide, meters; if (Run.Hazards.Hot(g, out hot, out wide)) continue; bool foe = false; foreach (var f in Run.Foes) if (!f.Dead && !f.Flying && PitNav.Flat(f.Pos - g).magnitude < f.Radius + 1f) { foe = true; break; } if (foe) continue;
                    if (Run.Floor.Nav.Way(g, Feet, false, out meters).sqrMagnitude < .01f && far > 1f || meters > RescueNear) continue; at = g; return true;
                }
            return false;
        }
    }
}
#endif
