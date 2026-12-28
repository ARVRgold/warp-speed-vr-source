#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The test player on floor 8: how it draws the bow, pushes the shield, throws a bottle. As shaky as the test wants.</summary>
    internal sealed partial class PitWalker
    {
        /// <summary>Degrees the bow points past the target; how long one shot takes; how far the string is pulled.</summary>
        internal float Shaky, ShotSeconds = 1.15f, Pulls = .44f; float bow, sway;
        void Draw(PitSelf you, Vector3 target, Vector3 left, Vector3 right, float dt)
        {
            var tool = you.Tools.Tool as Tools.Bow; if (tool == null) return; int b = tool.BowHand, s = 1 - b; var from = b == 0 ? left : right; var mine = s == 0 ? left : right; var d = (target - (from + mine) * .5f).normalized; if (bow <= 0f) { sway = UnityEngine.Random.value * 360f; bow = ShotSeconds; } bow -= dt; float t = 1f - bow / ShotSeconds;
            var side = Vector3.Cross(Vector3.up, d).normalized; d = Quaternion.AngleAxis(Shaky, Quaternion.AngleAxis(sway, d) * side) * d; var up = Vector3.ProjectOnPlane(Vector3.up, d).normalized; var at = Vector3.Lerp(from, mine, .35f) + d * .42f - Vector3.up * .08f; Hold(b, at, up, d); hand[b].Grip = 1f;
            var line = at + up * .085f; float rest = .175f + .045f; if (t < .22f) { Hold(s, line - d * rest, up, d); hand[s].Grip = t > .12f ? 1f : 0f; } else if (t < .88f) { float k = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((t - .22f) / .5f)); Hold(s, line - d * (rest + Pulls * k), up, d); hand[s].Grip = 1f; } else { Hold(s, line - d * (rest + Pulls), up, d); hand[s].Grip = 0f; }
        }
    }

#if UNITY_EDITOR
    /// <summary>Job "bow": the bow alone in the plain yard. Reaching, clicks, both hands, pointing badly, near and far, being hit in it, fire, a hook and the line, and two rounds.</summary>
    internal sealed partial class PitSmoke
    {
        IEnumerator Archer(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Wide = 24f; Floors.Yard.Deep = 44f; Floors.Yard.Who = new[] { "oddsock", "binbelly", "brollybat" }; Floors.Yard.With = new[] { "bow", "arrow", "arrow_fire", "arrow_rope", "torch" }; Floors.Yard.Kit = new string[0];
            yield return Down(new PitTrip { Slug = "yard" }); Floors.Yard.Wide = 16f; Floors.Yard.Deep = 20f; if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var heard = new Dictionary<string, int>(); run.Sound.Heard = (n, at) => { int k; heard.TryGetValue(n, out k); heard[n] = k + 1; }; Func<string, int> noise = n => { int k; return heard.TryGetValue(n, out k) ? k : 0; };
            run.Items.Put("bow", Ahead(1.6f), 0f, true); man.Fights = false; yield return For(() => you.Tools.Has("bow"), 9f); man.Fights = true; if (!Check("takes the bow", you.Tools.Has("bow"), Bag(you))) yield break; yield return Wait(.4f); var bow = you.Tools.Tool as Tools.Bow; Check("the bow is in the hand without a gun", bow != null && bow.BowHand == 1 - you.Main); if (bow == null) yield break; Snap("bow-rest");

            // By hand, step by step: what a person sees and feels.
            man.Frozen = true; var home = you.Feet; yield return Wait(.3f); var stand = run.Spawn("binbelly", run.OnFloor(home + Vector3.forward * 11f), 180f, 0, 0, 20f); stand.Rethink(Still()); Vector3 head = loop.Rig.Head.transform.position; Vector3 grip = head + new Vector3(-.12f, -.24f, .46f); man.Instead = null; var pose = new Pose8(); man.Frozen = false; man.Instead = dt => Pose(pose, dt); pose.Bow = grip; pose.Aim = (stand.Middle - grip).normalized; pose.Pull = 0f; pose.Close = false; yield return Wait(.5f); Snap("bow-raised");
            pose.Close = true; yield return Wait(.15f); Check("closing the hand near the string takes it", bow.Using); int clicks = noise("bow_click"); for (float p = 0f; p <= .45f; p += .02f) { pose.Pull = p; yield return null; yield return null; if (Mathf.Abs(p - .22f) < .009f) Snap("bow-half"); } yield return Wait(.25f); Check("clicks on the way back, one knock at the full draw", noise("bow_click") - clicks >= 6 && noise("bow_full") == 1, (noise("bow_click") - clicks) + " clicks, " + noise("bow_full") + " knocks, pulled " + F(bow.Pulled, "0.00")); Check("it knows whom it means", ReferenceEquals(bow.Goal, stand)); Snap("bow-full"); yield return Wait(.1f);
            float hp = stand.Hp; pose.Close = false; yield return Wait(.12f); Snap("bow-shot"); yield return Wait(.9f); Check("the arrow arrives and hurts", stand.Hp < hp - 60f, F(hp - stand.Hp, "0") + " damage"); Snap("bow-stuck");
            // A short tug puts the arrow back.
            int shot = run.Archery.Shot; pose.Pull = 0f; yield return Wait(.3f); pose.Close = true; yield return Wait(.12f); pose.Pull = .04f; yield return Wait(.1f); pose.Close = false; yield return Wait(.2f); Check("a short tug shoots nothing", run.Archery.Shot == shot);
            // Pointing badly, near and far, lying flat, and with the hand anywhere near the string.
            foreach (float far in new[] { 3.5f, 11f, 20f, 30f }) foreach (float off in new[] { 0f, 5f, 9f, 13f })
                {
                    stand.Pos = run.OnFloor(home + Vector3.forward * far); int met = 0; for (int i = 0; i < 6; i++) { stand.Hp = stand.Most; hp = stand.Hp; float turn = i * 60f + 10f; pose.Pull = 0f; pose.Close = false; yield return Wait(.1f); var d = (stand.Middle - grip).normalized; pose.Aim = Quaternion.AngleAxis(off, Quaternion.AngleAxis(turn, d) * Vector3.right) * d; pose.Tilt = i * 18f; pose.Off = new Vector3((i % 3 - 1) * .14f, (i % 2) * -.2f, -.05f * i); yield return Wait(.12f); pose.Close = true; yield return Wait(.08f); pose.Off = Vector3.zero; pose.Pull = .4f; yield return Wait(.32f); if (far == 11f && i == 1 && off > 4f) Snap("bow-off-" + F(off, "0")); pose.Close = false; yield return Wait(.12f + far / 30f); if (stand.Hp < hp - 1f) met++; }
                    if (far == 11f || off < 10f) Check("points " + F(off, "0") + " degrees past it at " + F(far, "0") + " m", off > 12f ? met <= 6 : met >= 5, met + " of 6 hit");
                }
            // Away from everybody it flies where it points.
            stand.Pos = run.OnFloor(home + new Vector3(8f, 0, 3f)); pose.Tilt = 0f; pose.Off = Vector3.zero; pose.Pull = 0f; pose.Close = false; pose.Aim = new Vector3(0, .05f, 1).normalized; yield return Wait(.3f); pose.Close = true; yield return Wait(.1f); pose.Pull = .42f; yield return Wait(.35f); Check("nobody there: no ring", bow.Goal == null); Snap("bow-nobody"); pose.Close = false; yield return Wait(.1f);

            // Fire.
            run.Archery.Flames.Add(grip + new Vector3(.25f, .1f, .6f)); pose.Pull = 0f; yield return Wait(.3f); pose.Aim = new Vector3(.3f, .1f, 1f).normalized; yield return Wait(.5f); Check("held into a flame it burns", bow.Lit == 5, "burns " + bow.Lit); Snap("bow-fire"); run.Archery.Flames.Clear(); stand.Hp = stand.Most; stand.Pos = run.OnFloor(home + Vector3.forward * 9f); pose.Aim = (stand.Middle - grip).normalized; yield return Wait(.1f); pose.Close = true; yield return Wait(.1f); pose.Pull = .42f; yield return Wait(.35f); Snap("bow-fire-full"); pose.Close = false; yield return Wait(.8f); Check("a burning arrow sets fire", stand.Fire > 0f || stand.LastPain == PitPain.Fire, "fire " + F(stand.Fire)); bow.Lit = 0;
            // Being hit, going down.
            pose.Pull = 0f; pose.Close = true; yield return Wait(.12f); pose.Pull = .42f; yield return Wait(.3f); you.SafeFor = 0f; you.Hurt(12f, stand.Middle, PitPain.Bash, Vector3.back * 3f); yield return Wait(.2f); Check("a blow does not take the string out of the hand", bow.Using && bow.Pulled > .3f, F(bow.Pulled, "0.00")); for (int i = 0; i < 6 && !you.Down; i++) { you.SafeFor = 0f; you.Hurt(60f, you.Chest, PitPain.Bash, Vector3.zero); } yield return null; Check("whoever goes down lets go", you.Down && !bow.Using); man.Instead = null; pose.Close = false; yield return For(() => !you.Down, 9f); yield return Wait(.5f); you.Take("bow", null); yield return Wait(.3f); Check("up again, with the bow", !you.Down && you.Tools.Held != null && you.Tools.Held.What == "bow", Bag(you)); run.ClearFoes(); bow = you.Tools.Tool as Tools.Bow; if (bow == null) yield break;
            // The other hand.
            home = you.Feet; head = loop.Rig.Head.transform.position; int was = bow.BowHand; pose = new Pose8 { Swap = true, Bow = head + new Vector3(-.12f, -.24f, .46f), Aim = Vector3.forward }; man.Instead = dt => Pose(pose, dt); yield return Wait(.3f); pose.Close = true; yield return Wait(.15f); Check("closing the other hand on the grip changes hands", bow.BowHand == 1 - was, was + " to " + bow.BowHand); pose.Swap = false; pose.Close = false; yield return Wait(.3f); stand = run.Spawn("binbelly", run.OnFloor(home + Vector3.forward * 11f), 180f, 0, 0, 20f); stand.Rethink(Still()); pose.Bow = head + new Vector3(.12f, -.24f, .46f); pose.Aim = (stand.Middle - pose.Bow).normalized; yield return Wait(.2f); pose.Close = true; yield return Wait(.1f); pose.Pull = .42f; yield return Wait(.35f); Snap("bow-right"); hp = stand.Hp; pose.Close = false; yield return Wait(.8f); Check("and shoots from there", stand.Hp < hp - 60f); run.ClearFoes();
            // A hook, a rope, a ride.
            var hook = new PitArchery.Hook { At = run.OnFloor(home + new Vector3(0, .5f, 15f)) + Vector3.up * 3.2f, From = head + new Vector3(.3f, .45f, .4f), Index = 1 }; run.Archery.Hooks.Add(hook); PitArchery.Line line = null; run.Archery.Hooked = h => line = run.Archery.Span(h.From, h.At); pose.Pull = 0f; pose.Aim = Quaternion.Euler(-6, 7, 0) * (hook.At - pose.Bow).normalized; yield return Wait(.3f); Snap("hook"); pose.Close = true; yield return Wait(.1f); pose.Pull = .42f; yield return Wait(.35f); Check("a hook asks for a rope", ReferenceEquals(bow.Goal, hook)); Snap("hook-aimed"); pose.Close = false; yield return Wait(1f); Check("the line hangs", line != null && hook.Done); if (line != null) { Snap("line"); pose.Pull = 0f; pose.Reach = line.A + line.Way * .5f; yield return Wait(.2f); pose.Close = true; var from = you.Feet; yield return Wait(.2f); Check("a hand on the line takes you along", run.Archery.Slides); float fast = 0f, t = 0f; while (run.Archery.Slides && t < 8f) { t += PitTest.Dt; fast = Mathf.Max(fast, you.Velocity.magnitude); if (Mathf.Abs(t - .8f) < .015f) Snap("line-ride"); yield return null; } Check("to the other end, softly", (you.Feet - from).magnitude > 9f && fast < 9.5f, F((you.Feet - from).magnitude) + " m in " + F(t) + " s, " + F(fast) + " m/s at most"); } run.Archery.Clear(); man.Instead = null; yield return Wait(1f);

            // Rounds, played as a person would: shaky, two foes at a time.
            foreach (float shaky in new[] { 3f, 8f }) { man.Shaky = shaky; man.Prefer = "bow"; yield return Bout("bow", "oddsock", 3, 60f); yield return Bout("bow", "brollybat", 2, 60f); yield return Bout("bow", "binbelly", 2, 80f); } man.Prefer = null; man.Shaky = 0f; string s = ""; foreach (var p in heard) if (p.Key.StartsWith("bow", StringComparison.Ordinal)) s += p.Key + " " + p.Value + ", "; Say("    noises: " + s);
        }
        sealed class Pose8 { public Vector3 Bow, Aim = Vector3.forward, Off; public Vector3? Reach; public float Pull, Tilt; public bool Close, Swap, Trigger; }
        /// <summary>Two hands exactly where the test wants them; the head looks along the arrow.</summary>
        void Pose(Pose8 p, float dt)
        {
            var bow = Stage.You.Tools.Tool as Tools.Bow; int b = bow == null ? 0 : bow.BowHand; if (p.Swap && swapFrom < 0) swapFrom = b; if (p.Swap) b = swapFrom; else swapFrom = -1; var up = Quaternion.AngleAxis(p.Tilt, p.Aim) * Vector3.ProjectOnPlane(Vector3.up, p.Aim).normalized; var turn = Quaternion.LookRotation(p.Aim, up); var line = p.Bow + up * .085f; var pull = p.Reach ?? (p.Swap ? p.Bow + turn * new Vector3(0, .02f, .02f) : line - p.Aim * (.22f + p.Pull) + turn * p.Off); man.Pose(b, p.Bow, turn, 1f, pull, turn, p.Close ? 1f : 0f, p.Aim, dt);
        }
        int swapFrom = -1;
    }
    internal sealed partial class PitWalker
    {
        /// <summary>For tests that play the body themselves: hand a, the other hand, where the eyes look.</summary>
        internal void Pose(int a, Vector3 at, Quaternion turn, float grip, Vector3 other, Quaternion otherTurn, float otherGrip, Vector3 eyes, float dt)
        {
            hand[0] = new Ashfall.Modules.Player.HandSample { Tracked = true }; hand[1] = new Ashfall.Modules.Player.HandSample { Tracked = true }; look = eyes; Rig.SmokeBody(Mathf.Atan2(eyes.x, eyes.z) * Mathf.Rad2Deg, Mathf.Asin(Mathf.Clamp(eyes.normalized.y, -1f, 1f)) * Mathf.Rad2Deg, false, false, false, 0f, dt, 0f); Hold(a, at, turn * Vector3.up, turn * Vector3.forward); Hold(1 - a, other, otherTurn * Vector3.up, otherTurn * Vector3.forward); hand[a].Grip = grip; hand[1 - a].Grip = otherGrip;
            for (int i = 0; i < 2; i++) { var t = i == 0 ? Rig.Left : Rig.Right; var p = Rig.transform.InverseTransformPoint(t.position); hand[i].Position = new Core.Float3(p.x, p.y, p.z); } Rig.SmokeTrackedHands(hand[0], hand[1]);
        }
    }
#endif
}
#endif
