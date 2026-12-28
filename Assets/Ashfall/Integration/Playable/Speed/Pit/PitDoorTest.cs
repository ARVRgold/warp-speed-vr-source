#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>"doors slug=deep-cuts wet=1" for tools/speed-pit/play.sh: hangs or stands on the line of every door while it shuts, then wants to leave. Nobody may stick fast in a shut door (seen Dec 25, 2026: 45 s in the water between 07 and 08).</summary>
    internal sealed partial class PitSmoke
    {
        IEnumerator DoorTest(Dictionary<string, string> o)
        {
            string s; string Get(string k, string or) { return o.TryGetValue(k, out s) ? s : or; } bool wet = Get("wet", "0") == "1", air = Get("air", "0") == "1"; string only = Get("door", "");
            Floors.Yard.OnFloor = Get("slug", "deep-cuts"); Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break;
            var run = Stage.Run; var you = Stage.You; run.ClearFoes(); float was = PitTest.Dt; PitTest.Dt = Time.captureDeltaTime = 1f / 60f; man.Instead = SwimFrame; Rests(); int tried = 0, bad = 0, blind = 0, before = 0, looked = 0;
            if (wet) { run.Script.Tell("powers", (int)PitPowers.Swim); run.Script.Tell("flood", 100, Mathf.RoundToInt((PitStage.Home.y + 200f) * 100f), new Vector3(.05f, .1f, .1f)); } else if (air) run.Script.Tell("powers", (int)PitPowers.Float);
            for (int i = 0; i < run.Floor.Doors.Count; i++)
            {
                var d = run.Floor.Doors[i]; if (d.A < 0 || d.B < 0 || only.Length > 0 && d.Id != only) continue; var line = new System.Text.StringBuilder(); var ahead = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward;
                foreach (float up in wet || air ? new[] { .1f, .8f } : new[] { .03f }) foreach (float side in new[] { 0f, .9f }) foreach (float off in o.ContainsKey("fine") ? new[] { -.9f, -.5f, -.35f, -.2f, 0f, .2f, .35f, .5f, .9f } : new[] { -.5f, .2f, .5f, .9f })
                {
                    run.Script.Tell("door", i, 1); yield return Secs(.1f); run.Script.Tell("room", off < 0f ? d.A : d.B); float yaw = d.Yaw + (off < 0f ? 180f : 0f); var at = d.At + ahead * off + Vector3.up * up + Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.right * (side * (d.Wide * .5f - .3f)); Rests(); sYaw = yaw; sPitch = 0f; you.Blink = 0f; bool press = up > .5f && !o.ContainsKey("put"); if (press) at -= Vector3.up * .4f; you.Place(at, yaw); yield return Secs(.25f); if (press) { /* up against the lintel by himself, as one hangs there in the game */ if (wet) sButton = true; else sPitch = 60f; sY = wet ? 0f : 1f; yield return Secs(.9f); Rests(); sPitch = 0f; yield return Secs(.1f); }
                    run.Script.Tell("door", i, 0); yield return Secs(.3f); var from = you.Feet; float along = d.Along(you.Head); if (Mathf.Abs(along) > .1f) { int want = along > 0f ? d.B : d.A; looked++; if (run.Floor.BoxAt(you.Head) != want) before++; if (run.Floor.RoomAt(you.Feet) != want || !run.Floor.Drawn(want)) { blind++; line.Append(" BLIND at " + F(along, "0.00")); } if (d.Id == Get("snap", "")) Snap("sill-" + d.Id + F(off)); } sY = 1f; sPitch = o.ContainsKey("steep") ? 35f : 0f; float gone = 0f, slow = 0f; yield return Secs(1.6f, t => { gone = PitNav.Flat(you.Feet - from).magnitude; if (gone < .5f) slow = t; }); Rests(); tried++; if (gone < .5f) { bad++; line.Append(" up " + F(up) + " side " + F(side) + " off " + F(off) + ": " + F(gone, "0.00") + " m;"); } else if (slow > 1.2f) line.Append(" (up " + F(up) + " side " + F(side) + " off " + F(off) + " free after " + F(slow) + " s)"); you.Health = 100f;
                }
                run.Script.Tell("door", i, 1); Say("    " + d.Id + " " + d.Kind + (line.Length == 0 ? ": all free" : ":" + line));
            }
            Check("nobody sticks fast in a shut door of " + Floors.Yard.OnFloor, bad == 0 && tried > 0, bad + " of " + tried); Check("whoever stands beyond a shut door sees the room he is in", blind == 0 && looked > 0, blind + " of " + looked + " wrong, by the boxes alone " + before); PitTest.Dt = Time.captureDeltaTime = was; Rests(); sYaw = sPitch = 0f; man.Instead = null; if (wet) Water.Dry(run);
        }
    }
}
#endif
