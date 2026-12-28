#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using Unity.Profiling;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>crowd n=36 seconds=30 skill=0: a horde in a long yard; what it costs (drawing calls, corners, milliseconds) and how it looks.</summary>
    internal sealed partial class PitLab
    {
        IEnumerator CrowdOf(Dictionary<string, string> o)
        {
            if (o.ContainsKey("divegap")) Brains.Fan.Dives = Num(o, "divegap", 8f); if (o.ContainsKey("armgap")) { Brains.Fan.Arms = float.Parse(o["armgap"], System.Globalization.CultureInfo.InvariantCulture); Say("  arms every " + Brains.Fan.Arms + " s"); if (!o.ContainsKey("stand")) yield break; }
            if (o.ContainsKey("stand")) { yield return Stands_(o); yield break; }
            if (o.ContainsKey("shut")) { yield return Shut_(o); yield break; }
            int n = (int)Num(o, "n", 36), level = (int)Num(o, "level", 1), w = 1280, h = 720; float seconds = Num(o, "seconds", 24f), skill = Num(o, "skill", 0f); string arms = Get(o, "arms", null), other = Get(o, "foe", "fan"); Floors.Yard.Wide = 20f; Floors.Yard.Deep = 60f; Yard(other); yield return Open("yard", level, false); Floors.Yard.Wide = 16f; Floors.Yard.Deep = 20f; Run.Floor.Dim = 1f;
            var man = Man(skill, 3, arms); man.Pilot.Pacifist = skill <= 0f; Vector3 start; float yaw; Run.Floor.Mark(0, "start1", out start, out yaw); man.Place(start + new Vector3(1.8f, 0, 0), yaw); Run.Script.Begin(0); PitBrain.Seed(4); Say("   empty: " + Cost(man, w, h)); yield return null; if (o.ContainsKey("line")) { yield return Line(man, other); yield break; } for (int i = 0; i < n; i++) Run.Spawn(other, PitStage.Home + new Vector3((i % 6 - 2.5f) * 2.6f + i / 6 % 2 * .9f, 0, -8f + i / 6 * 4.2f), 180f, 0, 0, 1f, i % 2 == 0);
            var calls = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count"); var corners = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Vertices Count"); float at = 0f, step = 0f, draw = 0f, worst = 0f; int frames = 0, shot = 0; var clock = new System.Diagnostics.Stopwatch(); for (float t = 0f; t < seconds; t += Dt)
            {
                clock.Restart(); Tick(); step += (float)clock.Elapsed.TotalMilliseconds; if (skill <= 0f) { man.Health = 100f; man.Down = false; } Run.Eye = man.Head; Run.Gaze = Quaternion.LookRotation(Vector3.forward); clock.Restart(); Run.Draw(Dt); float d = (float)clock.Elapsed.TotalMilliseconds; if (frames > 5) { draw += d; worst = Mathf.Max(worst, d); } frames++;
                if (t >= at) { at += seconds / 6f; string file = "crowd-" + shot++ + ".jpg"; var sheet = new Texture2D(w, h * 2, TextureFormat.RGB24, false); var to = PitStage.Home + new Vector3(0, 1.2f, man.Feet.z + 12f); Shoot(sheet, 0, h, w, h, man.Head, man.Head + (skill > 0f ? man.Look : (to - man.Head).normalized), 80f); Shoot(sheet, 0, 0, w, h, man.Head + new Vector3(5.5f, 3.5f, -3f), man.Head + new Vector3(-1f, -1.2f, 6f), 60f); Save(sheet, file); yield return null; var c = Run.Crowd; Say("   " + F(t, "0.0") + " s: " + Run.Alive + " alive, " + (c == null ? "no crowd" : c.Fars + " far, " + c.Nears + " near, " + c.Alones + " alone, " + c.Corners + " corners a pass, " + F((float)c.Millis, "0.00") + " ms") + "; " + Cost(man, w, h) + "; Unity counts " + calls.LastValue + " calls, " + corners.LastValue + " corners in two pictures; health " + F(man.Health) + " taken " + F(man.Taken)); }
                else if (frames % 20 == 0) yield return null;
            }
            calls.Dispose(); corners.Dispose(); Say("   rules " + F(step / frames, "0.00") + " ms a step, drawing code " + F(draw / Mathf.Max(1, frames - 6), "0.00") + " ms a picture (worst " + F(worst, "0.0") + "), crawlers jumped " + Brains.Fan.Jumps + ", taken " + F(man.Taken) + ", left " + Run.Alive);
        }
        /// <summary>crowd shut=1 slug=dead-on-tour to=7: one player walks the floor; ten seconds into every beat no door behind them may be open.</summary>
        IEnumerator Shut_(Dictionary<string, string> o)
        {
            yield return Open(Get(o, "slug", "dead-on-tour"), 1, true); Man(.7f, 1, null); foreach (var b in Run.Bodies) b.Save(); Run.Script.Begin(0); int to = (int)Num(o, "to", 7), at = 0, told = -1; float since = 0f, all = 0f; while (!Run.Script.Done && Run.Script.At <= to && all < 1200f)
            {
                Tick(); all += Dt; since += Dt; if (Run.Script.At != at) { at = Run.Script.At; since = 0f; } if (Run.Script.RoomNow != Run.Floor.Find(Run.Script.Beats[at].Room).Index) since = 0f; /* still on the way */ if (since > 10f && told != at && Run.Script.RoomNow == Run.Floor.Find(Run.Script.Beats[at].Room).Index) { told = at; string open = ""; foreach (var d in Run.Floor.Doors) if (d.Open) open += " " + d.Id; Say("   " + Run.Script.Beats[at].Room + ": open doors:" + (open == "" ? " none" : open)); if (open != "") fine = false; } if ((int)(all / Dt) % 200 == 0) yield return null;
            }
        }
        /// <summary>crowd stand=5 slug=dead-on-tour boss=misterblister spots=16 most=40 share=.5: a body that stands still, shoots nobody and cannot die, at places all over that room (floor, corners, on top of things): after how many seconds is it hit, and by whom?</summary>
        IEnumerator Stands_(Dictionary<string, string> o)
        {
            string boss = Get(o, "boss", ""); int beat = (int)Num(o, "stand", 0), n = (int)Num(o, "spots", 16), level = (int)Num(o, "level", 1); float most = Num(o, "most", 40f), share = Num(o, "share", 1f), limit = Num(o, "limit", 25f); yield return Open(Get(o, "slug", "dead-on-tour"), level, true); var man = new PitPuppet(); Run.Add(man); PitBrain.Seed((int)Num(o, "seed", 5)); Run.Script.Begin(beat); string id = Run.Script.Beats[beat].Room; var room = Run.Floor.Find(id);
            var all = new List<Vector3>(); foreach (var b in room.Boxes) for (float x = b.min.x + .5f; x < b.max.x; x += .8f) for (float z = b.min.z + .5f; z < b.max.z; z += .8f) for (float y = b.max.y - .2f; y > b.min.y;) { RaycastHit hit; if (!Physics.Raycast(new Vector3(x, y, z), Vector3.down, out hit, y - b.min.y + .6f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) break; y = hit.point.y - .3f; if (hit.normal.y < .8f || hit.point.y > b.min.y + 3.2f || Physics.CheckCapsule(hit.point + Vector3.up * .4f, hit.point + Vector3.up * 1.6f, .25f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; bool high = Run.Floor.Nav.Nearest(hit.point, .6f) < 0; if (high && hit.point.y - b.min.y > Num(o, "high", 1.4f)) continue; if (o.ContainsKey("tops") && hit.point.y - b.min.y < .6f) continue; /* tops=1: only what one has to jump onto */ all.Add(hit.point); }
            if (all.Count == 0) { Say("   no place to stand in " + id); fine = false; yield break; } var spots = new List<Vector3>(); { Vector3 at; float yaw; spots.Add(Run.Floor.Mark(room.Index, "start1", out at, out yaw) ? at : all[0]); } while (spots.Count < n) { Vector3 best = all[0]; float far = -1f; foreach (var p in all) { float near = 1e9f; foreach (var q in spots) near = Mathf.Min(near, (p - q).sqrMagnitude); if (near > far) { far = near; best = p; } } if (far < 1f) break; spots.Add(best); }
            PitFoe him = null; float wait = 0f; man.Place(spots[0], 0f); for (; him == null && wait < 90f; wait += Dt) { Tick(); man.Health = 100f; man.Down = false; man.Place(spots[0], 0f); foreach (var f in Run.Foes) if (!f.Dead && (boss == "" ? f.Brain.Worth : f.Kind == boss)) him = f; if ((int)(wait * 10f) % 40 == 0) yield return null; } if (him == null) { Say("   nobody came"); fine = false; yield break; }
            if (o.ContainsKey("panes")) for (int i = 1; i <= 16; i++) if (Run.Floor.Mark(room.Index, "pane" + i, out _, out _)) Run.Script.Tell("f7pane", i, 3); /* every shop open: the worst case */
            int bad = 0; float sum = 0f; Say("   " + all.Count + " places to stand in " + id + ", " + spots.Count + " tried, " + him.Kind + " after " + F(wait, "0.0") + " s"); foreach (var spot in spots)
            {
                if (him.Dead) { PitFoe other = null; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == him.Kind) other = f; him = other ?? Run.Spawn(him.Kind, spots[0], 0f, 0, room.Index, 1f, false); } float before = man.Taken, first = -1f, t = 0f; string who = "", much = ""; man.By.Clear(); for (; t < most && (first < 0f || o.ContainsKey("whole")); t += Dt) { Tick(); man.Health = 100f; man.Down = false; man.Place(spot, 0f); if (!him.Dead && him.Hp < him.Most * share || him.Hp > him.Most * share + 1f) him.Hp = him.Most * share; if (first < 0f && man.Taken > before) { first = t; who = man.Last; } if (o.ContainsKey("trace") && (int)(t / Dt) % 90 == 0) Say("      " + F(t, "0.0") + " " + him.Kind + " at " + (him.Pos - PitStage.Home).ToString("0.0") + " " + (him.Rig.Action ?? "-") + "/" + him.Rig.Base + (Run.Floor.Clear(him.Middle, man.Chest) ? " sees" : "") + (him.Brain is Brains.Fan who_ ? " " + who_.Note : "")); if ((int)(t / Dt) % 60 == 0) yield return null; } foreach (var b in man.By) much += " " + b.Key + " " + F(b.Value);
                bool late = first < 0f || first > limit; if (late) bad++; sum += first < 0f ? most : first; Say("   " + (spot - PitStage.Home).ToString("0.0") + " " + (first < 0f ? "NEVER in " + F(most) + " s" : F(first, "0.0") + " s " + who) + (late ? "   <-- safe place" : "") + (o.ContainsKey("whole") ? " |" + much : ""));
            }
            Say("   " + id + " " + him.Kind + ": " + bad + " safe places of " + spots.Count + ", hit after " + F(sum / spots.Count, "0.0") + " s on average"); if (bad > 0) fine = false;
        }
        /// <summary>Three of them at 2, 8 and 20 meters, each picture zoomed until one person fills it: does the crowd's body hold up where it takes over from the full one?</summary>
        IEnumerator Line(PitPuppet man, string other)
        {
            var far = new[] { 2f, 8f, 20f }; man.Pilot.Pacifist = true; var foot = man.Feet; var foes = new List<PitFoe>(); foreach (float d in far) for (int i = -1; i <= 1; i++) foes.Add(Run.Spawn(other, foot + new Vector3(i * 1.2f, 0, d), 180f, 0, 0, 1f, false)); var sheet = new Texture2D(1920, 720, TextureFormat.RGB24, false);
            for (int s = 0; s < 40; s++) { Tick(); man.Health = 100f; Run.Eye = man.Head; Run.Gaze = Quaternion.LookRotation(Vector3.forward); Run.Draw(Dt); if (s % 10 == 0) yield return null; } var c = Run.Crowd; Say("   line: " + (c == null ? "no crowd" : c.Fars + " far, " + c.Nears + " near, " + c.Alones + " alone"));
            for (int k = 0; k < 3; k++) { var f = foes[k * 3 + 1]; var to = f.Pos + Vector3.up * 1.05f; float d = (to - man.Head).magnitude; Say("   " + F(far[k]) + " m: now at " + F(d, "0.0") + " m"); Shoot(sheet, 640 * k, 0, 640, 720, man.Head, to, Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan(1.35f / d), 4f, 75f)); } Save(sheet, "line.jpg"); yield return null;
        }
        /// <summary>Renderers that draw, two passes each; and how long the camera takes for it (this computer, no headset).</summary>
        string Cost(PitPuppet man, int w, int h) { int calls = 0; long v = 0; foreach (var r in stage.GetComponentsInChildren<MeshRenderer>()) { if (!r.enabled || r.forceRenderingOff) continue; var paint = r.sharedMaterial; if (paint == null || !paint.shader.name.StartsWith("Speed/Pit") || paint.shader.name == "Speed/PitFx") continue; calls += paint.passCount; var m = r.GetComponent<MeshFilter>().sharedMesh; v += (long)m.GetIndexCount(0) * paint.passCount; } var rt = RenderTexture.GetTemporary(w, h, 24); eye.transform.SetPositionAndRotation(man.Head, Quaternion.identity); eye.targetTexture = rt; var clock = System.Diagnostics.Stopwatch.StartNew(); for (int i = 0; i < 20; i++) eye.Render(); float ms = (float)clock.Elapsed.TotalMilliseconds / 20f; eye.targetTexture = null; RenderTexture.ReleaseTemporary(rt); return calls + " calls, " + v / 3 + " triangles, camera " + F(ms, "0.00") + " ms"; }
    }
}
#endif
