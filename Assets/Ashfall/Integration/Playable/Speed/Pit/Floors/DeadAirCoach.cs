#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>For tests only: what a person would understand in these rooms (keep looking at the dolls, get on a desk, go between the beats, stand by the amplifier).</summary>
    internal sealed partial class DeadAir
    {
        internal override Vector3? PilotLook(PitBody b)
        {
            if (RoomNow < 0 || Here != "03") return null; PitFoe worst = null; float least = 99f; foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g == null || f.Dead || !g.Awake || !b.Sees(f.Middle, 55f) && !Hears(b, f)) continue; float d = PitNav.Flat(f.Pos - b.Feet).magnitude; if (d < least) { least = d; worst = f; } } return worst == null || !Careful(b, 3f) ? (Vector3?)null : worst.Middle;
        }
        /// <summary>What comes from behind only creaks: a person turns round for it now and then, not always at once.</summary>
        static bool Hears(PitBody b, PitFoe f) { var p = b as PitPuppet; float skill = p == null || p.Pilot == null ? 1f : p.Pilot.Skill; return Mathf.Repeat(Mathf.Floor(f.Run.Clock / .9f) * .618f + f.Id * .37f, 1f) < .2f + .65f * skill; }
        readonly Dictionary<string, float> tally = new Dictionary<string, float>(); readonly float[] hurt = new float[8]; int tallied = -1; float told;
        /// <summary>For the balance: who did how much in this room (in the lab's unity.log).</summary>
        void Tally(PitBody b)
        {
            var p = b as PitPuppet; if (p == null) return; if (tallied != RoomNow || Run.Clock - told > 12f) { told = Run.Clock; if (tally.Count > 0) { string line = ""; foreach (var t in tally) line += " " + t.Key + " " + Mathf.RoundToInt(t.Value); Debug.Log("PITBY " + (tallied < 0 ? "-" : Run.Floor.Rooms[tallied].Id) + line); } tally.Clear(); tallied = RoomNow; }
            if (p.Taken > hurt[b.Index] + .01f) { float was; string who = p.Last ?? "?"; tally.TryGetValue(who, out was); tally[who] = was + p.Taken - hurt[b.Index]; } hurt[b.Index] = p.Taken;
        }
        readonly Vector3[] rest = new Vector3[8]; readonly float[] since = new float[8];
        /// <summary>A simulated player that a push has put on a desk finds no way down again (a person jumps).</summary>
        void Down(PitBody b)
        {
            int i = b.Index; if (b.Down || (b.Feet - rest[i]).magnitude > 1.1f || Run.Clock < since[i]) { rest[i] = b.Feet; since[i] = Run.Clock; return; } if (Run.Clock - since[i] < 4f) return; since[i] = Run.Clock; float deck = Place("start1").y, least = 99f; if (b.Feet.y < deck + .3f) return; Vector3 best = b.Feet; foreach (string kind in new[] { "start", "foe", "item" }) for (int k = 1; k <= 8; k++) { Vector3 at; float yaw; if (!Spot(kind + k, out at, out yaw) || at.y > deck + .2f) continue; float d = (at - b.Feet).magnitude; if (d < least) { least = d; best = at; } } if (least < 90f) b.Place(best, 0f);
        }
        /// <summary>Weak players forget the advice now and then.</summary>
        bool Careful(PitBody b, float every) { var p = b as PitPuppet; float skill = p == null || p.Pilot == null ? 1f : p.Pilot.Skill; return Mathf.Repeat(Mathf.Floor(Run.Clock / every) * .618f + b.Index * .37f, 1f) < .55f + .45f * skill; }
        internal override Vector3? PilotMust(PitBody b)
        {
            Tally(b); if (RoomNow < 0) return null; string here = Here; if (Bound >= 0) { Down(b); return null; } if (!(here == "07" && Run.Alive > 0)) Down(b); var man = b as PitPuppet; Vector3 to; float turn; if (here == "01") return scan > 0 && (b.Feet.z < Place("scanner").z + .8f || man != null && man.Pilot != null && !man.Pilot.Holds("records")) && Spot("nook", out to, out turn) ? to : (Vector3?)null; /* also on a second try, when the records are in his pocket already */
            if (here == "07") { bool shark = false; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "loanshark" && f.Is(PitMood.Hidden)) shark = true; if (!shark || !Careful(b, 7f)) return null; Vector3? best = null; float least = 99f; for (int i = 1; i <= 5; i++) { Vector3 at; float yaw; if (!Spot("isle" + i, out at, out yaw)) continue; float d = PitNav.Flat(at - b.Feet).magnitude; if (d < least) { least = d; best = at; } } return best; }
            if (here == "09" && swings && Run.Alive == 0 && Spot("item1", out to, out turn) && b.Feet.x < to.x - .5f) return Between(b, to); if (here == "12" && lamp > 0 && Run.Alive == 0) return Run.OnFloor(Place(Lamp[lamp]) + Vector3.down);
            int woken = 0; foreach (bool on in Awake) if (on) woken++; if (here == "13" && woken < 4 && Run.Alive > 0) { foreach (var f in Run.Foes) { var h = f.Brain as Hush; if (h != null && (h.Kneels || !f.Is(PitMood.Safe) && woken > 0)) return null; } Vector3? best = null; float least = 99f; for (int i = 0; i < 4; i++) { if (Awake[i]) continue; Vector3 at; float yaw; if (!Spot("amp" + (i + 1), out at, out yaw)) continue; at += Quaternion.Euler(0, yaw, 0) * Vector3.forward * 1.5f; float d = PitNav.Flat(at - b.Feet).magnitude - warm[i] * 6f; if (d < least) { least = d; best = at; } } return best; }
            return null;
        }
        /// <summary>Waits a step before the blade and goes right after it has passed the middle.</summary>
        Vector3? Between(PitBody b, Vector3 end)
        {
            for (int i = 0; i < 3; i++) { var p = Place("pend" + (i + 1)); float ahead = p.x - b.Feet.x; if (ahead < -.7f || ahead > 2.6f) continue; float since = Mathf.Repeat((float)Count8 + i, 2f); if (ahead > .75f && !(since > .3f && since < (Careful(b, 1.7f) ? .8f : 1.5f)) && ahead < 1.5f) return new Vector3(p.x - 1.15f, b.Feet.y, p.z); } return end;
        }
    }
}
#endif
