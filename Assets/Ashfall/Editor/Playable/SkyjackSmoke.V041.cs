#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    // 0.4.1: a pilot who never touches Y. The wings open by themselves, holding Y folds them and letting go opens them again, each
    // power-up is what it looked like, and pictures of all of it.   tools/track-smoke.sh <dir> v041:soundhole
    public static partial class SkyjackSmoke
    {
        static void Need41(List<string> bad, bool ok, string what) { Debug.Log("TRACK V041 " + (ok ? "ok   " : "FAIL ") + what); if (!ok) bad.Add(what); }

        static IEnumerator V041Race(string course)
        {
            var bad = new List<string>(); const float dt = 1f / 72; Rig.Head.transform.localPosition = Vector3.up * 1.7f; loop.Gameplay.NotifyFocus(true); SkyjackTest.Toys(true); SkyjackTest.FreshForm(); SkyjackTest.Start(loop, course);
            double until = EditorApplication.timeSinceStartup + 90; while (loop.Heist == null && EditorApplication.timeSinceStartup < until) yield return null; var run = loop.Heist; if (run == null) throw new Exception(course + " did not load"); for (int k = 0; k < 20; k++) yield return null;
            Capture("start", Eye, run.Goal - Eye); int neutral = 10, air = 0, gliding = 0, rows = 0, held = 0, wires = 0, foldAt = -1, took = 0; float shot = 6, heldFor = 0; string was = ""; string want = ""; Vector3? goal = null; bool folded = false, dropped = false; int retries = 0, ring = 0; float chase = 0, rest = 0;
            for (int i = 0; i < 72 * 170 && !run.Complete; i++)
            {
                Vector3 d = run.Goal - Eye; bool y = false; if (retries != run.Retries) { retries = run.Retries; neutral = 10; }
                if (i % 72 == 0 && i < 72 * 24 || ring != run.Passed) { ring = run.Passed; Debug.Log("TRACK V041 t=" + run.Seconds.ToString("0.0") + " ring=" + run.Passed + " retry=" + run.Retries + " at " + (Eye - run.transform.position).ToString("F0") + " v=" + Rig.MotionVelocity.ToString("F0") + " air=" + run.Airborne + " wings=" + Rig.IsGliding + " fuel=" + Rig.JetpackFuel.ToString("0.0") + " to " + (goal.HasValue ? "power-up " + want : "line")); }
                if (run.Racing && run.Airborne)
                {
                    bool dodging; d = run.PilotAim(36, out dodging) - Eye; Vector3 g = run.Goal - Eye; if (g.magnitude < 30 && !dodging) d = g; air++; if (Rig.IsGliding) gliding++;
                    // Straight at one of the next power-ups, a different place in the row each time.
                    string has = SkyjackTest.Pedal(run) ?? ""; string next = ""; float close = 14f; foreach (var p in SkyjackTest.PedalsAhead(run, Eye, 0, 14)) { float at = (p.Value - Eye).magnitude; if (at < close) { close = at; next = p.Key; } }
                    if (has == "") { var row = SkyjackTest.PedalsAhead(run, Eye, 3, 75); row.RemoveAll(p => Vector3.Dot((p.Value - Eye).normalized, run.Facing) < .85f); /* not the ones round the next bend */ if (chase > 3) { chase = 0; rest = 2.5f; } rest -= dt; if (rest > 0) row.Clear(); if (row.Count > 0) { chase += dt; var pick = row[took % row.Count]; goal = pick.Value; if ((pick.Value - Eye).magnitude < 30 && rows < 6 && run.Seconds > shot) { rows++; shot = run.Seconds + 5; Capture("row-" + rows, Eye, pick.Value - Eye); } } else goal = null; if (goal.HasValue) d = goal.Value - Eye; heldFor = 0; }
                    else { goal = null; chase = 0; if (was == "") { took++; Need41(bad, has == want, "took " + has + ", it looked like " + want); } heldFor += dt; if (heldFor > .9f && heldFor < .9f + dt * 1.5f && held < 8) { held++; Capture("hand-" + has.ToLowerInvariant(), Eye, Rig.Left.position + Vector3.up * .10f - Eye); } if (heldFor > 2.6f) run.UsePedal(false); }
                    was = has; if (next != "") want = next; // the nearest one a moment before you had it
                    // Seconds 12 to 13: hold Y. Then let go.
                    if (run.Seconds > 12 && foldAt < 0) foldAt = i; if (foldAt >= 0 && i - foldAt < 60) { y = true; if (i - foldAt == 40) { folded = Rig.RaceFolded; dropped = !Rig.IsGliding; } } if (foldAt >= 0 && i - foldAt == 90) Need41(bad, folded && dropped && Rig.IsGliding, "Y folds the wings while it is held (folded " + folded + ", dropping " + dropped + ", open again " + Rig.IsGliding + ")");
                    if (wires < 8 && run.Seconds > 5 + wires * 4) { wires++; Capture("line-" + wires, Eye, run.Facing); }
                }
                float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, pitch = Mathf.Clamp(Mathf.Atan2(d.y, Mathf.Max(14, new Vector2(d.x, d.z).magnitude)) * Mathf.Rad2Deg + 2.3f, -40, 36); Rig.TraversalInputAllowed = true;
                if (!run.Racing) { Drive(yaw, 0, false, false, 0, dt); neutral = 10; } else if (!run.Airborne) Drive(yaw, 0, false, false, neutral-- > 0 ? 0 : 1, dt); else Drive(yaw, pitch, Rig.MotionVelocity.magnitude < 42, y, 0, dt);
                Physics.SyncTransforms(); SkyjackTest.StepSpeed(loop, dt); run.Step(dt); // no frames of the game in between: it would read the absent controllers and drop you
            }
            Need41(bad, air > 72 * 20 && gliding > air * .9f, "the wings are open without a button, " + (100f * gliding / Mathf.Max(1, air)).ToString("0") + "% of " + (air / 72f).ToString("0") + " s in the air, ring " + run.Passed); Need41(bad, took >= 3, "power-ups taken: " + took); Debug.Log("TRACK V041 " + run.TrickSummary + " " + " t=" + run.Seconds.ToString("0"));
            // Every kind in the hand once.
            for (int kind = 1; kind <= 6; kind++) { SkyjackTest.Give(run, kind); for (int k = 0; k < 50; k++) { Vector3 d = run.PilotAim(36, out _) - Eye; Drive(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 2, true, false, 0, dt); Physics.SyncTransforms(); SkyjackTest.StepSpeed(loop, dt); run.Step(dt); } Capture("held-" + kind, Eye, Rig.Left.position + Vector3.up * .10f - Eye); yield return null; }
            loop.ReturnToLobby(); yield return null; Need41(bad, !Rig.RaceWings, "the wings are your own again after the race"); File.WriteAllLines(Path.Combine(output, "v041.txt"), bad.Count == 0 ? new[] { "PASS" } : bad.ToArray()); if (bad.Count > 0) throw new Exception("V041: " + string.Join("; ", bad));
        }
    }
}
#endif
