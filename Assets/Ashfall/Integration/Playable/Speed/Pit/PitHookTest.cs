#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons; using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The lab's stand-in with a hook: when the floor names a ring (PitScript.PilotRing) it takes a moment to aim, throws, and flies the same arc as a real player.</summary>
    internal sealed partial class PitPilot
    {
        PitHook rope; float aims, hung; internal PitHook Rope { get { return rope; } }
        bool HookStep(float dt)
        {
            var s = Run.Script; if (s == null || !s.Has(PitPowers.Hook) || me.Down) { rope?.Drop(); return false; } if (rope == null) rope = new PitHook(); rope.Sit(Run.Players > 1 ? me.Index : -1, dt); hung = rope.Now == PitHook.Phase.Hang ? hung + dt : 0f; var ring = s.PilotRing(me); bool ready = false;
            if (ring != null && ring != rope.Ring && (rope.Now == PitHook.Phase.Idle || rope.Now == PitHook.Phase.Hang)) { var from = me.Chest; if (Vector3.Distance(from, ring.At) < PitHook.Reach && Run.Rings.Sees(from, ring.At)) { Doing = "aims the hook"; Look(ring.At, 1f - Mathf.Exp(-8f * dt)); if ((aims += dt) > .55f + (1f - Skill) * .7f) { aims = 0f; ready = true; } } } else aims = 0f;
            if (ready) { if (rope.Now != PitHook.Phase.Hang) rope.Drop(); rope.Fire(ring, me.Chest); s.Request("f9hook", ring.Id, ring.At, "", me); } if (rope.Now == PitHook.Phase.Out) { if (rope.Throw(dt, me.Chest)) rope.Pull(me.Feet, me.Velocity); else if (!rope.Owns) return ready || aims > 0f; }
            if (!rope.Owns) return aims > 0f && target == null; if (rope.Now == PitHook.Phase.Pull) Doing = "flies on the hook"; var v = rope.Step(me.Feet, 1.65f, hung > (s.Giant != null && s.Giant.Has(me) ? 45f : 12f), dt); me.Feet += v * dt; me.Head = me.Feet + Vector3.up * 1.65f; me.Velocity = v; before = me.Feet; air = 0f; if (rope.Now != PitHook.Phase.Hang) return true; Watch(dt); target = Choose(); if (target != null) Fight(dt); return true;
        }
    }

#if UNITY_EDITOR || UNITY_STANDALONE
    /// <summary>The headset made of code with a hook: looks at the ring, points the free hand, holds the trigger until it is there.</summary>
    internal sealed partial class PitWalker
    {
        float hookAim, hookGive; internal int Hooked; PitRing hookOn; string hookWas = ""; int hookStuck, hookLines;
        /// <summary>One line for every hop on a giant, and what the body touches when the rope says something is in the way.</summary>
        void HookLog(PitSelf you, PitHook hk)
        {
            string now = hk.Now + " " + (hk.Ring == null ? 0 : hk.Ring.Id); if (hk.Blocked < hookStuck) hookStuck = 0; bool stuck = hk.Blocked != hookStuck; hookStuck = hk.Blocked; if (now == hookWas && !stuck || hookLines > 400) return; hookWas = now; if (hk.Ring != null && hk.Ring.Id < 100) return; hookLines++; string by = "";
            if (stuck) { int n = Physics.OverlapSphereNonAlloc(you.Head, 1f, hookHits, ~0, QueryTriggerInteraction.Ignore); for (int i = 0; i < n; i++) { var c = hookHits[i]; by += " " + c.name + "/" + (c.transform.parent == null ? "" : c.transform.parent.parent == null ? c.transform.parent.name : c.transform.parent.parent.name) + ":" + c.gameObject.layer + " " + (c is MeshCollider m && !m.convex ? "" : Vector3.Distance(you.Head, c.ClosestPoint(you.Head)).ToString("0.00")); } }
            Debug.Log("PIT HOP " + (stuck ? "BLOCKED " + hk.Blocked + " " : "") + now + " at " + (you.Feet - PitStage.Home).ToString("0.0") + (hk.Ring == null ? "" : " ring " + (hk.Ring.At - PitStage.Home).ToString("0.0") + (hk.Ring.Away == null ? "" : " away " + hk.Ring.Away().ToString("0.0"))) + by);
        }
        static readonly Collider[] hookHits = new Collider[24]; static readonly RaycastHit[] hookRay = new RaycastHit[16]; float hookLook;
        /// <summary>Hanging at the bow tie: what does a shot from here meet, in order?</summary>
        void HookSight(PitRun run, PitSelf you, float dt)
        {
            if ((hookLook += dt) < 1f || !(run.Script is Floors.BlockParty block)) return; hookLook = 0f; foreach (var f in run.Foes) { Vector3 at; if (f.Dead || !(f.Brain is Brains.KingConga || f.Brain is Brains.TrafficJam jam9 && jam9.Heart) || !block.Sees9(f, you.Head, out at)) continue; var from = Rig.PrimaryHand == 0 ? Rig.Left.position : Rig.Right.position; string s = ""; int n = Physics.RaycastNonAlloc(from, (at - from).normalized, hookRay, 30f, ~0, QueryTriggerInteraction.Ignore); Array.Sort(hookRay, 0, n, Comparer<RaycastHit>.Create((a, b) => a.distance.CompareTo(b.distance)));
                for (int i = 0; i < n && i < 5; i++) { PitRun.Shape o; bool his = run.Owners.TryGetValue(hookRay[i].collider, out o); s += " " + hookRay[i].distance.ToString("0.0") + " " + (his ? o.Foe.Kind + " " + o.Foe.Model.Bones[o.Foe.Model.Hits[o.Index].Bone] + " " + o.Foe.KindOf(o.Index) : hookRay[i].collider.name + ":" + hookRay[i].collider.gameObject.layer) + ","; } Debug.Log("PIT SIGHT to " + (f.Brain is Brains.TrafficJam ? "the heart " : "the bow tie ") + Vector3.Distance(from, at).ToString("0.0") + " m:" + s + " look off " + Vector3.Angle(look, at - you.Head).ToString("0") + ", dealt " + (f.Most - f.Hp).ToString("0") + " of " + f.Most.ToString("0")); }
        }
        bool HookStep(float dt)
        {
            var stage = Stage; if (stage == null || !stage.Entered || stage.You == null || stage.You.Down || stage.You.Grip != null || Frozen) return false; var you = stage.You; var hk = you.Hooks; if (hk == null) return false; HookLog(you, hk); if (hk.Now == PitHook.Phase.Hang && hk.Ring != null && hk.Ring.Id == 114 || hk.Now == PitHook.Phase.Idle && stage.Run.Foes.Exists(f => !f.Dead && f.Brain is Brains.TrafficJam)) HookSight(stage.Run, you, dt); var ring = stage.Run.Script.PilotRing(you); bool flies = hk.Now == PitHook.Phase.Out || hk.Now == PitHook.Phase.Pull; if (flies) ring = hk.Ring; if (ring == null || !flies && (ring == hk.Ring || Vector3.Distance(you.Chest, ring.At) > PitHook.Reach - 1f || !stage.Run.Rings.Sees(you.Chest, ring.At))) { hookAim = 0f; return false; } if (ring != hookOn) { hookOn = ring; hookGive = 0f; }
            if (!flies && (hookGive += dt) > 6f) { if (hookGive > 9f) hookGive = 0f; return false; } /* does not get it from here: walk on a little */ clock += dt; still = 0f; last = you.Feet; int free = 1 - (Rig.PrimaryHand == 0 ? 0 : 1); hookAim += dt; Doing = flies ? "flies on the hook" : "aims the hook"; var hand = free == 0 ? Rig.Left : Rig.Right; var way = (ring.At - hand.position).normalized; look = Vector3.Slerp(look, (ring.At - you.Head).normalized, 1f - Mathf.Exp(-9f * dt)).normalized; bool pull = flies || hookAim > .5f && you.Aimed == ring && hookAim % .5f > .2f; if (pull && !flies && hk.Now != PitHook.Phase.Out) Hooked++;
            Rig.SmokeHook(Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg, Mathf.Clamp(Mathf.Asin(Mathf.Clamp(look.y, -1f, 1f)) * Mathf.Rad2Deg, -70f, 60f), free, way, pull ? 1f : 0f, false, false, 0f, 0f, dt, 1.7f); return true;
        }
    }
#endif
}

#if UNITY_EDITOR || UNITY_STANDALONE
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        /// <summary>One frame of somebody with the hook in the free hand: head, stick, where that hand points, its trigger, the jump button, wings.</summary>
        internal void SmokeHook(float yaw, float pitch, int free, Vector3 aim, float trigger, bool jump, bool wings, float stickX, float stickY, float seconds, float tall)
        {
            if (UnityEngine.XR.XRSettings.isDeviceActive) throw new InvalidOperationException("Smoke body requires XR disabled"); if (enabled) enabled = false; SpeedModifierBus.OnVelocityImpulseRequested -= QueueFlightImpulse; SpeedModifierBus.OnVelocityImpulseRequested += QueueFlightImpulse; Tracking = SessionFocused = DisplayRunning = true; TraversalInputAllowed = true; var head = Head.transform;
            head.localPosition = new Vector3(0f, tall, 0f); head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(transform.eulerAngles.y, yaw), 0f); var look = head.rotation; var hold = look * Quaternion.Inverse(R23TrackedGripPose.LocalRotation); bool wide = wings && SpeedControlsConfig.AllowsTPoseFlight; Left.SetPositionAndRotation(head.position + look * (wide ? new Vector3(-.78f, -.2f, .05f) : new Vector3(-.21f, -.22f, .38f)), hold); Right.SetPositionAndRotation(head.position + look * (wide ? new Vector3(.78f, -.2f, .05f) : new Vector3(.21f, -.22f, .38f)), hold); if (!wide && aim.sqrMagnitude > .01f) (free == 0 ? Left : Right).rotation = Quaternion.LookRotation(aim, Mathf.Abs(aim.normalized.y) > .95f ? -transform.forward : Vector3.up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation);
            if (!input.LeftReady) { stickX = stickY = trigger = 0f; jump = false; } HandSample Side(int i) { return new HandSample { Tracked = true, Primary = i == free && jump, Secondary = i == free && wings && !wide, Trigger = i == free ? trigger : 0f, StickX = i == 0 ? stickX : 0f, StickY = i == 0 ? stickY : 0f, Position = F(transform.InverseTransformPoint((i == 0 ? Left : Right).position)) }; }
            LeftInput = Side(0); RightInput = Side(1); LeftAimTracked = RightAimTracked = true; LeftAimPosition = Left.position; RightAimPosition = Right.position; LeftAimRotation = RightAimRotation = look; if (UseSourceHeadHull && !CarrierActive) SynchronizeSourceHead(); if (Calibration != null) Calibration.Tick(true, true, false, seconds);
            Advance(R23InputProjection.Sample(true, true, F(transform.InverseTransformPoint(head.position)), LeftInput, RightInput, MotionPaused, PrimaryHand, ReservePrimaryMarkTurn, gripSprint), seconds); TickHeadRecovery(); Physics.SyncTransforms();
        }
    }
}
#endif

#if UNITY_EDITOR
namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>"hook" for tools/speed-pit/play.sh: the grapple alone, in a plain yard with roofs made of bricks. Everything a player can do with it, measured, sitting and standing.</summary>
    internal sealed partial class PitSmoke
    {
        float hYaw, hPitch, hTrigger, hX, hY, hTall = 1.2f; bool hJump, hWings; Vector3? hAt; int hFree;
        void HookFrame(float dt)
        {
            var hand = hFree == 0 ? loop.Rig.Left : loop.Rig.Right; var way = hAt.HasValue ? (hAt.Value - hand.position).normalized : Quaternion.Euler(-hPitch, hYaw, 0f) * Vector3.forward; if (hAt.HasValue) { var to = hAt.Value - loop.Rig.Head.transform.position; hYaw = Mathf.MoveTowardsAngle(hYaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, 240f * dt); hPitch = Mathf.Lerp(hPitch, Mathf.Clamp(Mathf.Atan2(to.y, PitNav.Flat(to).magnitude) * Mathf.Rad2Deg, -50f, 55f), 1f - Mathf.Exp(-9f * dt)); }
            loop.Rig.SmokeHook(hYaw, hPitch, hFree, way, hTrigger, hJump, hWings, hX, hY, dt, hTall);
        }
        sealed class Flight { public string When = ""; public float Seconds, Fastest, Jolt, Touch, Miss, Turned, First; public bool There, Stands; public Vector3 End; }
        /// <summary>Points at a ring, pulls, holds (or lets go after so many seconds) and measures the way.</summary>
        IEnumerator Fly(PitRing ring, Flight f, float letGo = 99f, Action<float> meanwhile = null, string snap = null)
        {
            var you = Stage.You; var rig = loop.Rig; hAt = ring.At; hTrigger = 0f; yield return Secs(.7f); hAt = ring.At; yield return Secs(.1f); f.First = you.Aimed == ring ? 1f : 0f; float yaw = rig.transform.eulerAngles.y, t = 0f; hTrigger = 1f; int lands = you.Hooks.Lands, hangs = you.Hooks.Hangs; Vector3 v = rig.MotionVelocity, slow = v; bool began = false; if (snap != null) Snap(snap + "-aim"); float began_ = 0f; bool mid = false;
            while (t < 9f) { hAt = ring.At; if (t > letGo) hTrigger = 0f; t += PitTest.Dt; meanwhile?.Invoke(t); yield return null; var now = rig.MotionVelocity; if (you.Hooks.Owns && !began) { began = true; began_ = t; } if (began) { f.Fastest = Mathf.Max(f.Fastest, now.magnitude); var s = Vector3.Lerp(slow, now, .45f); float jolt = (s - slow).magnitude / PitTest.Dt; if (jolt > f.Jolt) { f.Jolt = jolt; f.When = F(t - began_, "0.00") + " s after the pull"; } slow = s; } if (!mid && t > .85f && snap != null) { mid = true; Snap(snap + "-fly"); } if (you.Hooks.Now != PitHook.Phase.Idle || you.Hooks.Lands > lands) f.Touch = Mathf.Max(0f, -now.y); if (you.Hooks.Lands > lands || you.Hooks.Hangs > hangs) { f.There = true; break; } if (t > letGo + .1f && !you.Hooks.Owns) break; if (began && !you.Hooks.Owns && you.Hooks.Now == PitHook.Phase.Idle) break; }
            f.Seconds = t; hTrigger = 0f; f.Turned = Mathf.Abs(Mathf.DeltaAngle(yaw, rig.transform.eulerAngles.y)); if (letGo < 9f) yield break; for (int i = 0; i < 12; i++) yield return null; f.End = you.Feet; f.Stands = rig.SmokeGrounded; f.Miss = ring.Land.HasValue ? (you.Feet - ring.Land.Value).magnitude : 0f;
        }
        static string Tell_(Flight f) { return F(f.Seconds, "0.00") + " s, fastest " + F(f.Fastest) + " m/s, hardest change " + F(f.Jolt) + " m/s2 " + f.When + ", turned " + F(f.Turned) + " deg, touches at " + F(f.Touch) + " m/s, misses by " + F(f.Miss, "0.00") + " m, lets " + F(f.First, "0") + (f.Stands ? ", stands" : ", in the air"); }
        IEnumerator Hook(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new[] { "grapple", "claw", "hookring" }; Floors.Yard.Kit = new string[0]; Floors.Yard.Wide = 48f; Floors.Yard.Deep = 60f; yield return Down(new PitTrip { Slug = "yard" }); Floors.Yard.Wide = 16f; Floors.Yard.Deep = 20f; if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var rig = loop.Rig; var home = PitStage.Home; var root = Stage.transform.Find("Plain yard"); { var sky = run.Floor.Rooms[0].Boxes[0]; sky.SetMinMax(sky.min, new Vector3(sky.max.x, sky.min.y + 40f, sky.max.z)); run.Floor.Rooms[0].Boxes[0] = sky; }
            Brick(root, new Vector3(0, 2f, -8f), new Vector3(8f, 4f, 6f)); Brick(root, new Vector3(0, 9f, 4f), new Vector3(8f, 18f, 6f)); Brick(root, new Vector3(16f, 5f, 22f), new Vector3(8f, 10f, 8f)); Brick(root, new Vector3(-16f, 2.9f, -13.6f), new Vector3(4f, .2f, 2.6f)); Brick(root, new Vector3(-16f, 5.9f, -19.4f), new Vector3(4f, .2f, 2.6f)); Brick(root, new Vector3(-16f, 5f, -12f), new Vector3(4.4f, 10f, .4f)); Physics.SyncTransforms();
            var rings = run.Rings; PitRing Put(int id, Vector3 at, Vector3? land) { return rings.Add(id, home + at, land.HasValue ? home + land.Value : (Vector3?)null, 180f); } var r1 = Put(1, new Vector3(0, 5.9f, -10.2f), new Vector3(0, 4f, -9f)); var r2 = Put(2, new Vector3(0, 20f, 1.8f), new Vector3(0, 18f, 2.8f)); var r3 = Put(3, new Vector3(11f, 22f, 12f), null); var r4 = Put(4, new Vector3(16f, 12f, 18.8f), new Vector3(16f, 10f, 20.2f)); var hidden = Put(5, new Vector3(0, 3f, 12f), null); var far = Put(6, new Vector3(20f, 3f, 8f), null); var e1 = Put(7, new Vector3(-16f, 4.9f, -14.5f), new Vector3(-16f, 3f, -13.5f)); var e2 = Put(8, new Vector3(-16f, 7.9f, -18.5f), new Vector3(-16f, 6f, -19.4f));
            man.Instead = HookFrame; hFree = rig.PrimaryHand == 0 ? 1 : 0; hYaw = 0f; hPitch = 0f; hAt = null; you.Place(home + new Vector3(0, 0, -20f), 0f); yield return Secs(.6f); Check("without the power there is no hook", you.Hooks == null); run.Script.Perform("powers", (int)PitPowers.Hook, 0, Vector3.zero, ""); yield return Secs(.5f); Check("the hook is in the free hand", you.Hooks != null && run.Prop("grapple") != null); Snap("yard");
            foreach (float tall in new[] { 1.2f, 1.7f }) { hTall = tall; string who = tall < 1.5f ? "sitting: " : "standing: "; you.Place(home + new Vector3(0, 0, -20f), 0f); hYaw = 0f; yield return Secs(.6f); foreach (var r in new[] { r1, r2, r3, r4 }) { var f = new Flight(); yield return Fly(r, f, 99f, null, tall < 1.5f ? "ring" + r.Id : null); bool hang = !r.Land.HasValue; Check(who + "ring " + r.Id + (hang ? ", hangs" : ""), f.There && f.Fastest < 11.4f && f.Jolt < 26f && f.Turned < 1f && (hang ? you.Hooks.Now == PitHook.Phase.Hang : f.Stands && f.Miss < .5f), Tell_(f)); if (tall < 1.5f) Snap("ring" + r.Id + "-there"); if (hang) { var a = you.Feet; yield return Secs(1.2f); Check(who + "hangs still without a finger on the trigger", you.Hooks.Now == PitHook.Phase.Hang && (you.Feet - a).magnitude < .5f, F((you.Feet - a).magnitude, "0.00") + " m, " + rig.MotionVelocity.ToString("0.00")); } } }
            // Up a fire escape: over the head, and back over the shoulder.
            hTall = 1.2f; you.Place(home + new Vector3(-16f, 0, -18f), 0f); yield return Secs(.6f); { var f = new Flight(); yield return Fly(e1, f, 99f, null, "stairs1"); Check("fire escape, first landing", f.There && f.Stands && f.Miss < .5f, Tell_(f)); f = new Flight(); yield return Fly(e2, f, 99f, null, "stairs2"); Check("fire escape, second landing behind", f.There && f.Stands && f.Miss < .5f, Tell_(f)); }
            // What cannot be hooked.
            you.Place(home + new Vector3(0, 0, -20f), 0f); hAt = hidden.At; yield return Secs(.9f); Check("no ring through a wall", you.Aimed != hidden); hAt = far.At; yield return Secs(.9f); Check("no ring beyond 25 m", you.Aimed != far, F(Vector3.Distance(you.Chest, far.At)) + " m"); hAt = null; hYaw = 180f; yield return Secs(.8f); int shots = you.Hooks.Shots; hTrigger = 1f; yield return Secs(.2f); hTrigger = 0f; yield return Secs(.2f); Check("a pull at nothing does nothing", you.Hooks.Shots == shots && rig.SmokeGrounded);
            // Letting go early: on with what one had.
            you.Place(home + new Vector3(16f, 0, 2f), 0f); hYaw = 0f; yield return Secs(.5f); { var f = new Flight(); yield return Fly(r4, f, 1.2f); var v = rig.MotionVelocity; var a = you.Feet; Snap("letgo"); yield return Secs(.3f); var w = rig.MotionVelocity; Check("lets go: keeps flying the same way", !you.Hooks.Owns && PitNav.Flat(v).magnitude > 1f && Vector3.Angle(PitNav.Flat(v), PitNav.Flat(w)) < 12f && PitNav.Flat(w).magnitude > PitNav.Flat(v).magnitude * .6f, v.ToString("0.0") + " then " + w.ToString("0.0")); float most = 0f; for (float t = 0f; t < 4f && !rig.SmokeGrounded; t += PitTest.Dt) { most = Mathf.Max(most, -rig.MotionVelocity.y); yield return null; } Check("comes down on its feet", rig.SmokeGrounded, "after " + F((you.Feet - a).magnitude) + " m, falls with at most " + F(most) + " m/s"); }
            // With the wings of floor 4: let go high up and glide.
            run.Script.Perform("powers", (int)(PitPowers.Hook | PitPowers.Glide), 0, Vector3.zero, ""); you.Place(home + new Vector3(0, 18f, 2.8f), 90f); hYaw = 90f; yield return Secs(.5f); { var f = new Flight(); yield return Fly(r3, f); hAt = null; hYaw = 180f; hPitch = -6f; yield return Secs(.4f); hJump = true; yield return Secs(.12f); hJump = false; var a = you.Feet; hWings = true; hY = 1f; yield return Secs(1.6f); var d = you.Feet - a; Check("wings carry on after the hook", PitNav.Flat(d).magnitude > 6f && PitNav.Flat(d).magnitude > -d.y, "flew " + d.ToString("0.0")); Snap("wings"); hWings = false; hY = 0f; } run.Script.Perform("powers", (int)PitPowers.Hook, 0, Vector3.zero, "");
            // Being hit on the way, going down on the way and in the air.
            you.Place(home + new Vector3(0, 0, -20f), 0f); hYaw = 0f; yield return Secs(.6f); { var f = new Flight(); bool hit = false; yield return Fly(r1, f, 99f, t => { if (!hit && t > .6f) { hit = true; you.SafeFor = 0f; you.Hurt(12f, you.Chest + Vector3.right, PitPain.Bash, Vector3.left * 6f); } }); Check("a blow on the way does not throw it off", hit && f.There && f.Stands && f.Miss < .5f, Tell_(f)); loop.Gameplay.ApplyPlayerGain(100f, 0f); }
            you.Place(home + new Vector3(0, 0, -20f), 0f); yield return Secs(.6f); { var other = new PitPuppet { Owned = false }; run.Add(other); other.Place(home + new Vector3(3f, 0, -20f), 0f); var f = new Flight(); bool down = false; yield return Fly(r1, f, 99f, t => { if (!down && t > .6f) { down = true; you.GoDown(); } }); Check("goes down on the way: is brought to the roof all the same", down && f.There && you.Down, Tell_(f)); run.Script.Perform("f9hook", other.Index, 1, r1.At, ""); yield return Secs(.4f); Snap("friend"); you.Rise(100f); yield return Secs(.4f); run.Bodies.Remove(other); }
            // A ring on the back of somebody who climbs: 3.75 m/s up in steps, a step aside.
            float went = 0f; var at0 = home + new Vector3(12f, 6f, -8f); r3.On = false; var mover = Put(9, at0 - home, null); mover.Where = () => at0 + new Vector3(Mathf.Sin(went * 1.3f) * .5f, Mathf.Floor(went / 2.4f) * 4.5f + 4.5f * Mathf.SmoothStep(0f, 1f, went % 2.4f / 1.5f), 0f); you.Place(home + new Vector3(12f, 0, -20f), 0f); yield return Secs(.6f); { var f = new Flight(); yield return Fly(mover, f, 99f, t => went += PitTest.Dt); float worst = 0f, fast = 0f; for (float t = 0f; t < 6f; t += PitTest.Dt) { went += PitTest.Dt; hAt = null; hPitch = 0f; yield return null; if (t > .8f) { worst = Mathf.Max(worst, Mathf.Abs(Vector3.Distance(you.Head, mover.At) - .6f)); fast = Mathf.Max(fast, rig.MotionVelocity.magnitude); } } Check("a ring that climbs takes you along", f.There && you.Hooks.Now == PitHook.Phase.Hang && worst < .7f, Tell_(f) + "; off by at most " + F(worst, "0.00") + " m, " + F(fast) + " m/s, " + F(you.Feet.y - home.y) + " m up"); Snap("climber"); }
            // A gun in the other hand still shoots while one hangs.
            { hAt = null; hJump = true; yield return Secs(.2f); hJump = false; yield return Secs(.1f); Check("the jump button lets go", !you.Hooks.Owns); yield return For(() => rig.SmokeGrounded, 5f); Check("and one lands", rig.SmokeGrounded, At_()); }
            man.Instead = null;
        }
        /// <summary>The beat window: the same blow at many moments round a beat, on MEDIUM and EASY; landings; the band on the wrist.</summary>
        IEnumerator BeatTest(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock", "watch" }; Floors.Yard.With = new[] { "grapple", "claw", "hookring" }; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var home = PitStage.Home; PitRun.GrooveTest = true; var level = run.Level;
            foreach (string name in new[] { "MEDIUM", "EASY" })
            {
                foreach (var l in PitLevel.All) if (l.Name == name) run.Level = l; run.ClearFoes(); you.SafeFor = 99f; float half = name == "EASY" ? .11f : .08f; float early = 9f, late = -9f; int on = 0, off = 0; bool right = true; double beat = run.Score.Beat; for (float t = 0f; t < 4f; t += PitTest.Dt)
                {
                    you.SafeFor = 9f; if (run.Foes.Count == 0 || run.Foes[0].Dead) { var f = run.Spawn("oddsock", home + new Vector3(0, 0, 4f), 180f); f.Hp = f.Most = 9999f; } var foe = run.Foes[0]; float from = run.FromBeat; int body = -1; for (int i = 0; i < foe.Model.Hits.Length; i++) if (foe.KindOf(i) == PitHitKind.Body) body = i; float got = run.Strike(foe, body, 10f, foe.Middle, Vector3.forward, you, 0f, PitPain.Shot); bool louder = got > 12f; if (louder) { on++; early = Mathf.Min(early, from); late = Mathf.Max(late, from); } else off++; right &= louder == Mathf.Abs(from) <= half; yield return null;
                }
                Check(name + ": only hits within " + F(half * 1000f, "0") + " ms of a beat ring", right && on > 10 && off > 10, on + " on, " + off + " off, from " + F(early * 1000f, "0") + " to " + F(late * 1000f, "0") + " ms after the beat one hears"); if (name == "MEDIUM") Snap("ring-on-the-beat");
            }
            run.Level = level; run.ClearFoes(); you.SafeFor = 9f; hFree = loop.Rig.PrimaryHand == 0 ? 1 : 0; hAt = null; hYaw = 0f; hPitch = -12f; man.Instead = HookFrame; run.Script.Perform("powers", (int)PitPowers.Hook, 0, Vector3.zero, ""); yield return For(() => run.Pulse9 > .95f, 2f); Snap("band-bright"); yield return For(() => run.Pulse9 < .15f, 2f); Snap("band-dark");
            // Feet that come down from the hook push the others over.
            var ring = run.Rings.Add(1, home + new Vector3(0, 3.4f, -1f), home + new Vector3(0, 0f, 1.5f), 180f); you.Place(home + new Vector3(0, 0, -8f), 0f); var a = run.Spawn("oddsock", home + new Vector3(1.2f, 0, 2f), 180f); a.Hp = a.Most = 500f; a.Brain.Rooted = true; a.Stun(9f); int had = you.Stomps, blows = 0; string moods = ""; Action<PitFoe, float, int> heard = (who, much, by) => { blows++; moods += " " + F(much) + " by " + by; }; run.Damaged += heard; yield return Secs(.4f); { var f = new Flight(); yield return Fly(ring, f, 99f, null, "stomp"); yield return Secs(.3f); Check("landing pushes whoever stands near", you.Stomps > had && a.Hp < a.Most, Tell_(f) + "; took " + F(a.Most - a.Hp) + ", stomps " + (you.Stomps - had) + ", " + F((a.Pos - you.Feet).magnitude) + " m away, " + (a.Targetable ? "" : "not ") + "targetable, " + (run.Foes.Contains(a) ? "here" : "gone") + ", pushed from " + (you.Stomped - home).ToString("0.0") + ", foe " + (a.Pos - home).ToString("0.0") + " gap " + F(a.Gap(you.Stomped, you.Stomped), "0.00") + (run.Floor.Clear(you.Stomped + Vector3.up * .15f, a.Middle) ? "" : ", something between") + ", mood " + a.Mood + ", blows " + blows + moods); run.Damaged -= heard; }
            // The watch on the quarter.
            run.ClearFoes(); int back = Brains.NightWatch.Rewound; var w = run.Spawn("watch", home + new Vector3(0, 0, 6f), 180f); w.Hp = w.Most = 9999f; yield return Secs(1.2f); yield return For(() => Mathf.Abs(run.FromBeat) > .2f, 2f); run.Strike(w, -1, 10f, w.Middle, Vector3.forward, you, 0f, PitPain.Shot); yield return Secs(.1f); bool still = Brains.NightWatch.Rewound == back; yield return For(() => run.OnBeat, 2f); run.Strike(w, -1, 10f, w.Middle, Vector3.forward, you, 0f, PitPain.Shot); yield return Secs(.2f); Check("NEIGHBORHOOD WATCH runs backward only when hit on the beat", still && Brains.NightWatch.Rewound == back + 1); yield return Secs(.5f); Snap("rewind"); yield return Secs(.3f); man.Instead = null; PitRun.GrooveTest = false;
        }
    }
}
#endif
#endif
