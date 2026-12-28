#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// 0.5.1, on the real rig: "map slug=lost-and-found [beats=0,3,8] [level=1]" opens the map with the free hand's trigger in room after room and takes its picture;
    /// "cling slug=lost-and-found beat=2 n=24" flings the body face first at the walls of a room and reports whoever hangs in the air without holding on to anything.
    /// </summary>
    internal sealed partial class PitSmoke
    {
        static int[] Which(Dictionary<string, string> o, int all) { string s; if (o.TryGetValue("beats", out s)) return Array.ConvertAll(s.Split(','), int.Parse); int from = o.TryGetValue("from", out s) ? int.Parse(s) : 0, to = o.TryGetValue("to", out s) ? int.Parse(s) : all - 1; var l = new List<int>(); for (int i = from; i <= Mathf.Min(all - 1, to); i++) l.Add(i); return l.ToArray(); }
        IEnumerator MapTest(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; int level = o.TryGetValue("level", out s) ? int.Parse(s) : 1; float after = o.TryGetValue("after", out s) ? float.Parse(s, CultureInfo.InvariantCulture) : 5f; yield return Down(new PitTrip { Slug = slug, Level = level }); if (Stage == null) yield break; var run = Stage.Run; var map = loop.TacticalMap; int free = loop.Rig.PrimaryHand == 0 ? 1 : 0; float pitch = 0f, yaw = 0f; bool pull = false;
            man.Instead = dt => { var rig = loop.Rig; var head = rig.Head.transform.position; var look = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward; rig.SmokePowers(yaw, pitch, free, head + look * .34f + Vector3.down * .3f + Vector3.Cross(Vector3.up, look) * (free == 0 ? -.16f : .16f), false, pull, false, false, 0f, dt); };
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); yield return Wait(.6f); float t = 0f; while (t < after) { t += PitTest.Dt; Stage.You.SafeFor = 1f; PitFoe near = null; foreach (var f in run.Foes) if (!f.Dead && (near == null || (f.Pos - Stage.You.Feet).sqrMagnitude < (near.Pos - Stage.You.Feet).sqrMagnitude)) near = f; if (near != null) { var d = PitNav.Flat(near.Middle - Stage.You.Head); if (d.sqrMagnitude > .1f) yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; } yield return null; }
                int looks = Input.R24TacticalMap.PitLooks; pitch = -30f; if (Stage.You.Hooks != null) { string held = Stage.You.Aimed != null ? "pointed at a ring" : "pointed at no ring"; yield return Wait(.2f); /* the hook has the same trigger: first the eyes go to the hand */ Say("beat " + b + ": looking ahead the hook " + held + ", looking at the hand it " + (Stage.You.Aimed != null ? "still does" : "does not")); } pull = true; yield return Wait(.45f); var plan = Stage.Plan(Stage.You.Feet); Check(slug + " beat " + b + " room " + run.Script.Beats[b].Room, map.Opened && map.PitBound && map.HasPrint && Input.R24TacticalMap.PitLooks == looks + 1, map.PitRoomShown + ", printed in " + (plan == null ? "?" : F(plan.Milliseconds, "0")) + " ms, drawn in " + F(map.DrawMilliseconds, "0.00") + " ms, doors " + map.PitDoorsShown + ", things " + map.PitItemsShown + ", foes " + map.EnemyMarkers + ", goal " + (map.PitGoalShown ? map.ObjectiveCaption : "none") + ", line " + map.StatusCaption);
                Snap("map-" + slug + "-" + b.ToString("00") + "-" + run.Script.Beats[b].Room); yield return null; yield return null; pull = false; pitch = 0f; yield return Wait(.2f); if (map.Opened) Check("letting go closes it", false);
            }
            man.Instead = null;
        }
        IEnumerator Cling(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; loop.Rig.CaptureAdvanceTrace = true; int n = o.TryGetValue("n", out s) ? int.Parse(s) : 24; float fast = o.TryGetValue("fast", out s) ? float.Parse(s, CultureInfo.InvariantCulture) : 9f; yield return Down(new PitTrip { Slug = slug, Level = 0 }); if (Stage == null) yield break; var run = Stage.Run; var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; float yaw = 0f, pitch = 0f, stick = 0f; man.Instead = dt => rig.SmokePowers(yaw, pitch, free, null, false, false, false, false, stick, dt);
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); yield return Wait(.4f); int loosened = rig.PitLoosened, room = run.Floor.Rooms.FindIndex(r => r.Id == run.Script.Beats[b].Room), hung = 0, done = 0; float worst = 0f; string where = ""; var box = run.Floor.Rooms[room].Boxes[0];
                for (int i = 0; i < n * 3 && done < n; i++)
                {
                    int node = run.Floor.Nav.NearestHere(new Vector3(Mathf.Lerp(box.min.x + 1f, box.max.x - 1f, Halt(i + 1, 2)), box.min.y + .2f, Mathf.Lerp(box.min.z + 1f, box.max.z - 1f, Halt(i + 1, 3))), 4f, true, room); if (node < 0) continue; var feet = run.Floor.Nav.Place(node); float turn = i * 37f + (i % 3 == 0 ? 45f : 0f); /* every third into a corner */ var way = Quaternion.Euler(0f, turn, 0f) * Vector3.forward; RaycastHit wall; if (!Physics.Raycast(feet + Vector3.up * 1.7f, way, out wall, 9f, run.Floor.Mask, QueryTriggerInteraction.Ignore) || wall.distance < 1.5f) continue; done++;
                    Stage.You.SafeFor = 99f; Stage.You.Place(feet, turn); yaw = turn; pitch = i % 2 == 0 ? 25f : 0f; stick = 0f; yield return Wait(.12f);
                    SpeedModifierBus.RaiseVelocityImpulse((way + Vector3.up * (.45f + .15f * (i % 4))).normalized, fast); string how = ""; float t = 0f, hang = 0f, most = 0f; Vector3 last = Stage.You.Feet, at = last; stick = i % 4 == 1 ? 1f : 0f; /* some push on against the wall, as one does */
                    while (t < 3.5f) { t += PitTest.Dt; yield return null; var now = Stage.You.Feet; bool ground = rig.SmokeGrounded || rig.Supported; if (!ground && (now - last).magnitude / PitTest.Dt < .35f && t > .15f) { hang += PitTest.Dt; rig.HeadCollision.CaptureSweepDiagnostics = hang > .2f; if (hang > most) { most = hang; at = now; how = rig.AdvanceTrace + " | " + rig.VerifiedPath + " | v " + rig.MotionVelocity.ToString("0.00") + " | " + (rig.HeadCollision.LastSweepDiagnostics ?? "").Replace("\n", " ; "); } } else hang = 0f; last = now; if (ground && t > .5f) break; }
                    if (most > .25f) { hung++; if (hung <= 4) where += " " + (at - PitStage.Home).ToString("0.0") + " " + F(most) + " s"; Debug.Log("PIT CLING " + b + " #" + i + " " + F(most) + " s: " + how); if (most > worst) Snap("cling-" + b + "-" + i); } worst = Mathf.Max(worst, most);
                }
                Check(slug + " beat " + b + " room " + run.Script.Beats[b].Room + ": flung at a wall " + done + " times", hung == 0, "hung " + hung + ", longest " + F(worst) + " s, helped off " + (rig.PitLoosened - loosened) + "x, at most " + F(rig.PitLoosenedMost * 100f, "0.0") + " cm in one picture" + where);
            }
            man.Instead = null;
        }
        /// <summary>"thrown slug=lost-and-found beats=1,3 [high=3] [n=2]": hangs on a wall near the foes and takes pictures of what they do about it: the hand raised, the thing in the air.</summary>
        IEnumerator ThrownTest(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; float high = o.TryGetValue("high", out s) ? float.Parse(s, CultureInfo.InvariantCulture) : 3f; int n = o.TryGetValue("n", out s) ? int.Parse(s) : 2; yield return Down(new PitTrip { Slug = slug, Level = 1 }); if (Stage == null) yield break; var run = Stage.Run; var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; float yaw = 0f, pitch = 0f; man.Instead = dt => rig.SmokePowers(yaw, pitch, free, null, false, false, false, false, 0f, dt); Func<PitSelf, Vector3> hangs = _ => Vector3.zero; float dummy;
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); var you = Stage.You; float t = 0f; int raises = 0, flights = 0, hits = 0; string kinds = ""; bool up = false; float raisedAt = -1f, next = run.NextLob(you.Index); PitShot seen = null; float before = you.Taken;
                while (t < 45f && flights < n)
                {
                    t += PitTest.Dt; yield return null; you.SafeFor = up ? 0f : 1f; PitFoe near = null; foreach (var f in run.Foes) if (!f.Dead && !f.Brain.Thing && (f.Mood & PitMood.Hidden) == 0 && (near == null || (f.Pos - you.Feet).sqrMagnitude < (near.Pos - you.Feet).sqrMagnitude)) near = f; if (near == null) continue;
                    if (!up)
                    {
                        for (int k = 0; k < 24 && !up; k++) { var way = Quaternion.Euler(0f, k * 45f, 0f) * Vector3.forward; RaycastHit wall, lid; float room_ = Physics.Raycast(near.Pos + Vector3.up * .5f, Vector3.up, out lid, 12f, run.Floor.Mask, QueryTriggerInteraction.Ignore) ? lid.distance + .5f : 12f; var from = near.Pos + Vector3.up * Mathf.Min(high, room_ - 2.1f); if (!Physics.SphereCast(from, .3f, way, out wall, 11f, run.Floor.Mask, QueryTriggerInteraction.Ignore) || wall.distance < 3.5f - k / 8) continue; var at = from + way * (wall.distance - .25f); if (run.Floor.RoomAt(at) != run.Script.RoomNow || !run.Floor.Clear(at + Vector3.up * 1.3f, near.Middle) || Physics.CheckCapsule(at + Vector3.up * .3f, at + Vector3.up * 1.75f, .2f, run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; you.Place(at, 0f); you.Ride = hangs; up = true; } if (!up) continue; Debug.Log("PIT THROWN hangs at " + (you.Feet - PitStage.Home).ToString("0.0") + " " + F(t) + " s");
                    }
                    var look = (seen != null && !seen.Gone && seen.Age < 1.2f ? seen.At : near.Middle) - you.Head; yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg; pitch = Mathf.Atan2(look.y, new Vector2(look.x, look.z).magnitude) * Mathf.Rad2Deg; if (you.Down) { you.Ride = null; break; }
                    if ((int)t != (int)(t - PitTest.Dt)) Debug.Log("PIT THROWN " + F(t) + " s, feet " + F(you.Feet.y - near.Pos.y) + " m over " + near.Kind + " at " + F(PitNav.Flat(you.Feet - near.Pos).magnitude) + " m, aloft " + PitAnswers.Aloft(run, near, you) + ", out for " + F(near.Brain.OutFor) + ", answers " + near.Brain.Answers + ", dozes " + near.Brain.Dozes + ", mood " + near.Mood + ", why " + near.Brain.Why + ", busy " + near.Rig.Busy + ", tried " + F(run.Clock - near.Brain.Tried) + " s ago, arc " + PitAnswers.Arc(run, near.Middle + Vector3.up * near.Tall * .5f, you.Chest, out dummy) + ", target " + near.Target + ", fetched " + run.Fetched + ", taken " + F(you.Taken - before) + ", shots " + run.Shots.Live.Count);
                    if (run.NextLob(you.Index) != next) { next = run.NextLob(you.Index); raises++; raisedAt = t; } if (raisedAt >= 0f && t > raisedAt + .5f) { raisedAt = -1f; if (raises <= n) Snap("thrown-" + slug + "-" + b + "-raised" + raises); }
                    foreach (var x in run.Shots.Live) if (x != seen && !x.Friendly && PitAnswers.Mine(x.Kind) && x.Age < .2f) { seen = x; kinds += " " + x.Kind.Id + "(" + F((x.At - you.Head).magnitude) + " m)"; float until = t + .28f; while (t < until && !x.Gone) { t += PitTest.Dt; var l = x.At - you.Head; yaw = Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg; pitch = Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg; yield return null; } Snap("thrown-" + slug + "-" + b + "-air" + ++flights); break; }
                }
                you.Ride = null; hits = Mathf.RoundToInt(you.Taken - before); Check(slug + " beat " + b + ": somebody throws at who hangs there", flights > 0 && raises >= flights, raises + " raised, " + flights + " thrown:" + kinds + ", damage " + hits + ", " + F(t) + " s" + (up ? "" : ", NO PLACE TO HANG"));
            }
            man.Instead = null;
        }
        /// <summary>"blind slug=lost-and-found beats=1": holds on to a wall, is pushed into it with the head, and keeps gripping: the hands have to let go by themselves after two seconds, and one has to come out again.</summary>
        IEnumerator BlindTest(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; yield return Down(new PitTrip { Slug = slug, Level = 0 }); if (Stage == null) yield break; var run = Stage.Run; var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; float yaw = 0f; bool grip = false; Vector3? hold = null; man.Instead = dt => rig.SmokePowers(yaw, 0f, free, hold, grip, false, false, false, 0f, dt);
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); yield return Wait(.5f); int room = run.Floor.Rooms.FindIndex(r => r.Id == run.Script.Beats[b].Room), tried = 0, held = 0, black = 0, freed = 0, saw = 0; float first = 0f, last = 0f; var box = run.Floor.Rooms[room].Boxes[0];
                for (int i = 0; i < 60 && tried < 8; i++)
                {
                    int node = run.Floor.Nav.NearestHere(new Vector3(Mathf.Lerp(box.min.x + 1f, box.max.x - 1f, Halt(i + 1, 2)), box.min.y + .2f, Mathf.Lerp(box.min.z + 1f, box.max.z - 1f, Halt(i + 1, 3))), 4f, true, room); if (node < 0) continue; var feet = run.Floor.Nav.Place(node); yaw = i * 90f; var way = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward; RaycastHit wall; if (!Physics.Raycast(feet + Vector3.up * 1.7f, way, out wall, 9f, run.Floor.Mask, QueryTriggerInteraction.Ignore) || wall.distance < .7f || Vector3.Dot(wall.normal, -way) < .95f) continue; tried++;
                    Stage.You.SafeFor = 99f; hold = null; grip = false; Stage.You.Place(PitNav.Flat(wall.point - way * .5f) + Vector3.up * feet.y, yaw); yield return Wait(.3f); hold = rig.Head.transform.position + way * .47f + Vector3.down * .1f; yield return Wait(.1f); grip = true; yield return Wait(.25f); var c = loop.Climbing; if (!c.LeftAnchored && !c.RightAnchored) continue; held++;
                    float deep = .47f + .07f * tried; rig.transform.position += way * deep; Physics.SyncTransforms(); yield return Wait(.2f); Say("    wall " + tried + ", pushed " + F(deep) + " m: " + (Stage.Enclosed(rig.Head.transform.position) ? "in the wall" : "free") + ", holds " + (c.LeftAnchored || c.RightAnchored) + ", eye now " + F(Vector3.Dot(rig.Head.transform.position - wall.point, way) * 100f, "0") + " cm behind the wall"); if (!Stage.Enclosed(rig.Head.transform.position)) continue; black++; int set = Stage.Unwalled; if (black == 1) Snap("blind-" + b + "-black"); float t = .2f; while (t < 4f && (c.LeftAnchored || c.RightAnchored)) { t += PitTest.Dt; yield return null; } if (t >= 4f) continue; freed++; first = first <= 0f ? t : Mathf.Min(first, t); last = Mathf.Max(last, t);
                    for (t = 0f; t < 4f && Stage.Enclosed(rig.Head.transform.position); t += PitTest.Dt) yield return null; bool free_ = !Stage.Enclosed(rig.Head.transform.position); if (free_) saw++; Say("        let go, out of it after " + F(t) + " s more" + (Stage.Unwalled > set ? ", set beside it" : "")); if (saw == 1) { yield return Wait(.3f); Snap("blind-" + b + "-after"); }
                }
                int under = 0, stuck = 0, off = 0, clear = 0; float soon = 9f, late = 0f; // the same under a ceiling, a platform, a beam: hangs by its hand, head pushed up into it
                for (int i = 0; i < 400 && under < 6; i++)
                {
                    var from = new Vector3(Mathf.Lerp(box.min.x + .5f, box.max.x - .5f, Halt(i + 1, 2)), Mathf.Lerp(box.min.y + 2f, box.max.y - 1f, Halt(i + 1, 5)), Mathf.Lerp(box.min.z + .5f, box.max.z - .5f, Halt(i + 1, 3))); RaycastHit roof, top; if (!run.Floor.Clear(from, from + Vector3.up * .1f) || !Physics.Raycast(from, Vector3.up, out roof, 4f, run.Floor.Mask, QueryTriggerInteraction.Ignore) || roof.normal.y > -.95f || !Physics.Raycast(roof.point + Vector3.up * 1f, Vector3.down, out top, .95f, run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue;
                    float thick = top.point.y - roof.point.y; if (thick < .12f) continue; under++; var side = Quaternion.Euler(0f, i * 90f, 0f) * Vector3.forward; Stage.You.SafeFor = 99f; hold = null; grip = false; yield return Wait(.2f); Stage.You.Place(roof.point + Vector3.down * 1.95f, i * 90f); yaw = i * 90f; hold = roof.point + side * .25f + Vector3.down * .03f; yield return null; grip = true; yield return Wait(.12f); var c = loop.Climbing; bool hangs = c.LeftAnchored || c.RightAnchored; if (!hangs) { Say("    under " + under + ": no hold there"); continue; }
                    rig.transform.position += Vector3.up * (roof.point.y + Mathf.Min(thick * .5f, .3f) - rig.Head.transform.position.y); Physics.SyncTransforms(); yield return null; yield return null; bool inside = Stage.Enclosed(rig.Head.transform.position); int let = Stage.LetGo, beside = Stage.Unwalled; if (inside && stuck++ == 0) Snap("blind-" + b + "-under"); float t = 0f, lost = -1f; while (t < 5f) { t += PitTest.Dt; yield return null; if (lost < 0f && !c.LeftAnchored && !c.RightAnchored) lost = t; if (lost >= 0f && t > lost + .3f && !Stage.Enclosed(rig.Head.transform.position)) break; }
                    bool well = !Stage.Enclosed(rig.Head.transform.position); if (inside) { if (Stage.LetGo > let) { off++; soon = Mathf.Min(soon, lost); late = Mathf.Max(late, lost); } if (well) clear++; } Say("    under " + under + " (" + F(thick) + " m thick) at " + (roof.point - PitStage.Home).ToString("0.0") + ": " + (inside ? "head in it" : "head pushed out again") + ", hands off after " + (lost < 0f ? "never" : F(lost) + " s") + (Stage.LetGo > let ? " by the rule" : " by themselves") + (Stage.Unwalled > beside ? ", set beside it" : "") + ", " + (well ? "free after " + F(t) + " s" : "STILL IN IT"));
                }
                Check(slug + " beat " + b + ": nobody stays with the head in a ceiling", clear == stuck, under + " places, head in it " + stuck + ", let go by the rule " + off + (off > 0 ? " after " + F(soon) + " to " + F(late) + " s" : "") + ", free again " + clear);
                Check(slug + " beat " + b + ": hands let go with the head in a wall", freed == black && saw == freed, tried + " walls, held on " + held + ", in the wall " + black + ", let go " + freed + " after " + F(first) + " to " + F(last) + " s, sees again " + saw);
            }
            man.Instead = null;
        }
        /// <summary>"fling slug=lost-and-found [beats=1,2] [n=6] [fast=13]": throws the body about in every room like somebody who pulls himself from wall to wall, four throws in a row, and reports who ends up outside the room, who comes to rest where nobody walks, and whether the story went on by itself.</summary>
        IEnumerator FlingTest(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; int n = o.TryGetValue("n", out s) ? int.Parse(s) : 6; float fast = o.TryGetValue("fast", out s) ? float.Parse(s, CultureInfo.InvariantCulture) : 13f; yield return Down(new PitTrip { Slug = slug, Level = 0 }); if (Stage == null) yield break; var run = Stage.Run; var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; float yaw = 0f, pitch = 20f; man.Instead = dt => rig.SmokePowers(yaw, pitch, free, null, false, false, false, false, 0f, dt);
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); yield return Wait(.5f); int room = run.Floor.Rooms.FindIndex(r => r.Id == run.Script.Beats[b].Room), outs = 0, back = 0, perched = 0, moved = 0; float longest = 0f, top = 0f; string where = "", perches = ""; var box = run.Floor.Rooms[room].Boxes[0]; foreach (var x in run.Floor.Rooms[room].Boxes) box.Encapsulate(x); int fetched = run.Fetched;
                for (int i = 0; i < n; i++)
                {
                    if (run.Script.At != b) { moved++; run.Script.Begin(b); yield return Wait(.4f); } int node = -1; for (int k = 0; k < 20 && node < 0; k++) node = run.Floor.Nav.NearestHere(new Vector3(Mathf.Lerp(box.min.x + 1f, box.max.x - 1f, Halt(i * 20 + k + 1, 2)), Mathf.Lerp(box.min.y, box.max.y, Halt(i * 20 + k + 1, 5)), Mathf.Lerp(box.min.z + 1f, box.max.z - 1f, Halt(i * 20 + k + 1, 3))), 4f, true, room); if (node < 0) break;
                    Stage.You.SafeFor = 99f; var feet = run.Floor.Nav.Place(node); Stage.You.Place(feet, i * 47f); yield return Wait(.1f); float away = 0f, still = 0f, t = 0f; int throws = 0; Vector3 worst = Vector3.zero, last = Stage.You.Feet;
                    while (t < 14f)
                    {
                        t += PitTest.Dt; if (throws < 4 && t > throws * 1.1f) { yaw = (i * 97 + throws * 61) % 360; SpeedModifierBus.RaiseVelocityImpulse(Quaternion.Euler(-(22f + (i * 31 + throws * 17) % 55), yaw, 0f) * Vector3.forward * fast, fast); throws++; } Stage.You.SafeFor = 99f; yield return null;
                        var you = Stage.You.Feet; top = Mathf.Max(top, you.y - feet.y); int at = run.Floor.RoomAt(you + Vector3.up); bool open = at >= 0 && at != room && run.Script.RoomNow == at; if (at != room && !open) { away += PitTest.Dt; worst = you; } else away = Mathf.Max(0f, away - PitTest.Dt * 4f); longest = Mathf.Max(longest, away); still = (you - last).magnitude / PitTest.Dt < .3f ? still + PitTest.Dt : 0f; last = you; if (throws >= 4 && still > 1.6f) break;
                    }
                    if (worst != Vector3.zero) { outs++; int at = run.Floor.RoomAt(Stage.You.Feet + Vector3.up); if (at == room || at == run.Script.RoomNow) back++; if (outs <= 5) where += " " + (worst - PitStage.Home).ToString("0.0"); }
                    var rest = Stage.You.Feet; if (!run.Floor.Nav.Walkable(rest, .75f)) { perched++; if (perched <= 6) perches += " " + (rest - PitStage.Home).ToString("0.0") + (rig.Supported || rig.SmokeGrounded ? "" : " in the air"); if (perched <= 2) Snap("fling-" + b + "-" + i + "-rest"); }
                }
                Check(slug + " beat " + b + " room " + run.Script.Beats[b].Room + ": thrown about " + n + " x 4", outs == back && longest < 4f, "highest " + F(top) + " m up, outside " + outs + (outs > 0 ? " (back " + back + ", longest " + F(longest) + " s)" + where : "") + ", rests off the ground " + perched + perches + (moved > 0 ? ", STORY WENT ON " + moved + "x" : "") + ", fetched " + (run.Fetched - fetched));
            }
            man.Instead = null;
        }
        /// <summary>"pick slug=lost-and-found": every golden pick of a floor from four meters away on a chair (eye at 1.2 m): it has to come within reach and be taken with a grip; the first one with its big tag.</summary>
        IEnumerator PickTest(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; PitStage.ForgetPick(); yield return Down(new PitTrip { Slug = slug, Level = 1 }); if (Stage == null) yield break; var run = Stage.Run; var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; float yaw = 0f, pitch = 0f; bool grip = false; Vector3? hand = null; int seen = 0;
            man.Instead = dt => rig.SmokePowers(yaw, pitch, free, hand, grip, false, false, false, 0f, dt);
            foreach (int b in Which(o, run.Script.Beats.Length))
            {
                run.Script.Begin(b); yield return Wait(.5f); int room = run.Floor.Rooms.FindIndex(r => r.Id == run.Script.Beats[b].Room); PitItem pick = null; foreach (var i in run.Items.All) if (i.What == "pick" && !i.Gone) pick = i; if (pick == null) continue; seen++; var home = pick.At;
                foreach (var f in run.Foes.ToArray()) if (!f.Dead) run.Kill(f, 0, Vector3.zero); Vector3 stand = Vector3.zero; bool found = false; float least = 1e9f; var room9 = run.Floor.Rooms[room].Boxes[0]; foreach (var x in run.Floor.Rooms[room].Boxes) room9.Encapsulate(x); for (int k = 1; k < 900; k++) { int at = run.Floor.Nav.NearestHere(new Vector3(Mathf.Lerp(room9.min.x, room9.max.x, Halt(k, 2)), Mathf.Lerp(room9.min.y, room9.max.y, Halt(k, 5)), Mathf.Lerp(room9.min.z, room9.max.z, Halt(k, 3))), 2f, false, room); if (at < 0) continue; var here = run.Floor.Nav.Place(at); float d = Vector3.Distance(here + Vector3.up * 1.7f, home + Vector3.up * .35f); if (d < least && d > 1.6f && PitStage.PickSeen(run.Floor, here + Vector3.up * 1.7f, home + Vector3.up * .35f)) { least = d; stand = here; } } Debug.Log("PIT PICK " + b + " seen from " + F(least) + " m"); found = least < 6.8f; for (int k = 72; k < 72 && !found; k++) { var to = home + Quaternion.Euler(0f, k * 45f, 0f) * Vector3.forward * (1.2f + k / 8 * .8f); int node = run.Floor.Nav.NearestHere(new Vector3(to.x, home.y - 2f, to.z), 3f, false, room); if (node < 0) continue; stand = run.Floor.Nav.Place(node); found = Vector3.Distance(stand + Vector3.up * 1.7f, home + Vector3.up * .35f) < 6.6f && run.Floor.Clear(stand + Vector3.up * 1.7f, home + Vector3.up * .35f) && run.Floor.Clear(stand + Vector3.up * 1.5f, home + Vector3.up * .35f) && run.Floor.Clear(stand + Vector3.up * 1.7f + Quaternion.Euler(0f, k * 45f, 0f) * Vector3.right * .25f, home + Vector3.up * .35f); }
                if (!found) { Check(slug + " beat " + b + " room " + run.Script.Beats[b].Room + ": a place that sees the pick", false, (home - PitStage.Home).ToString("0.0") + ", the nearest " + F(least) + " m away"); continue; }
                var look = PitNav.Flat(home - stand); yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg; Stage.You.SafeFor = 99f; Stage.You.Place(stand, yaw); hand = null; grip = false; for (float w = 0f; w < .6f; w += PitTest.Dt) { run.Script.Hold(); foreach (var f in run.Foes.ToArray()) if (!f.Dead) run.Kill(f, 0, Vector3.zero); yield return null; } float from = Stage.PickFar, t = 0f; string says = Stage.PickSays; Snap("pick-" + b + "-far"); while (t < 8f && (Stage.PickFar < 0f || Stage.PickFar > .78f)) { t += PitTest.Dt; Stage.You.SafeFor = 99f; run.Script.Hold(); foreach (var f in run.Foes.ToArray()) if (!f.Dead) run.Kill(f, 0, Vector3.zero); yield return null; } float near = Stage.PickFar; yield return Wait(.3f); Snap("pick-" + b + "-near"); for (float w = 0f; w < 4f; w += PitTest.Dt) { run.Script.Hold(); foreach (var f in run.Foes.ToArray()) if (!f.Dead) run.Kill(f, 0, Vector3.zero); yield return null; } bool stays = !pick.Gone && Stage.PickFar < .85f; int had = run.Script.Picks;
                hand = run.Items.Center(pick); yield return Wait(.2f); grip = true; yield return Wait(.3f); grip = false; hand = null; Check(slug + " beat " + b + " room " + run.Script.Beats[b].Room + ": the pick comes and is taken", near > 0f && near < .78f && stays && pick.Gone && run.Script.Picks == had + 1, "hung " + F(home.y + .35f - stand.y) + " m up, " + F(from) + " m from the eye, there after " + F(t) + " s at " + F(near) + " m, stays " + stays + ", taken " + pick.Gone + ", says: " + says);
            }
            Check(slug + ": picks on this floor", seen > 0, seen + ""); man.Instead = null;
        }
        static float Halt(int i, int b) { float f = 1f, r = 0f; while (i > 0) { f /= b; r += f * (i % b); i /= b; } return r; }
    }
}
#endif
