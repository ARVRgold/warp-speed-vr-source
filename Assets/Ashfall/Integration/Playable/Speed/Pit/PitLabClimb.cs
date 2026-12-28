#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Where are the eyes of somebody who climbs a giant? Writes them down together with his bones, all in his own space: v050/floor9/code/fur.py measures how far that is from his skin.
    ///   clamber skill=.7 seed=3 seconds=70 every=3
    /// </summary>
    internal sealed partial class PitLab
    {
        IEnumerator Clamber(Dictionary<string, string> o)
        {
            yield return Open(Get(o, "slug", "block-party"), 1, true); var man = Man(Num(o, "skill", .7f), (int)Num(o, "seed", 3), null); PitBrain.Seed((int)Num(o, "seed", 3)); man.Save(); Run.Script.Begin((int)Num(o, "from", 10)); int every = (int)Num(o, "every", 3), step = 0, wrote = 0; float seconds = Num(o, "seconds", 70f); var all = new StringBuilder(); var table = new HashSet<string>(); float next = 0f;
            for (float t = 0f; t < seconds; t += Dt)
            {
                Tick(); if (step++ % every != 0) continue; if (step % 60 == 0) yield return null; var party = Run.Script as Floors.BlockParty; var giant = party == null ? null : party.Giant; if (giant == null || giant.Foe.Rig.Root == null) continue; var rope = man.Pilot.Rope; var on = giant.Of(man); var root = giant.Foe.Rig.Root;
                if (t >= next) { next = t + 5f; all.Append("P").Append(giant.Foe.Rig.Rows.Length); foreach (var r in giant.Foe.Rig.Rows) for (int k = 0; k < 4; k++) N(all, r[k]); all.Append('\n'); foreach (var r in giant.Rings) { Eye(all, "R", r.Id, "table", t, root.InverseTransformPoint(r.At + r.Away() - Vector3.up * .15f)); for (int seat = 0; seat < 4; seat++) { float side, far; PitHook.Seat(seat, out side, out far); var spot = r.At + r.Away() + PitHook.Beside(r, side, far); Eye(all, "R", r.Id, "seat" + seat, t, root.InverseTransformPoint(spot - Vector3.up * .15f)); if (!Run.Floor.Clear(r.At + r.Away(), spot)) Say("   house in the way at ring " + (r.Id - 100) + " seat " + seat + " after " + F(t) + " s"); } if (!Run.Floor.Clear(r.At, r.At + r.Away() * 1.1f)) Say("   house in the way at ring " + (r.Id - 100) + " after " + F(t) + " s"); } }
                if (on == null) continue; all.Append("P").Append(giant.Foe.Rig.Rows.Length); foreach (var r in giant.Foe.Rig.Rows) for (int k = 0; k < 4; k++) N(all, r[k]); all.Append('\n'); Eye(all, "E", on.Id, rope.Now.ToString(), t, root.InverseTransformPoint(man.Head)); wrote++;
            }
            File.WriteAllText(Path.Combine(Out, Get(o, "name", "clamber") + ".txt"), all.ToString()); Say("   " + wrote + " looks from the ropes of the giant");
        }
        static void N(StringBuilder s, float v) { s.Append(' ').Append(v.ToString("0.#####", CultureInfo.InvariantCulture)); }
        static void Eye(StringBuilder s, string kind, int ring, string how, float t, Vector3 p) { s.Append(kind).Append(' ').Append(ring).Append(' ').Append(how); N(s, t); N(s, p.x); N(s, p.y); N(s, p.z); s.Append('\n'); }
    }
}
#endif
