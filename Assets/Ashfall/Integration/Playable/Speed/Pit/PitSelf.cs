#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal struct PitHand { public Vector3 At, Was, V; public Quaternion Turn; public float Grip, Trigger, GripWas, TriggerWas; public bool Tracked; internal bool GripDown { get { return Grip > .6f && GripWas <= .6f; } } internal bool TriggerDown { get { return Trigger > .55f && TriggerWas <= .55f; } } internal bool TriggerUp { get { return Trigger < .35f && TriggerWas >= .35f; } } internal Vector3 Up { get { return Turn * Vector3.up; } } internal Vector3 Forward { get { return Turn * Vector3.forward; } } }

    /// <summary>You: the headset's body, its health in thirds, what it carries.</summary>
    internal sealed partial class PitSelf : PitBody
    {
        internal readonly R23PlayableLoop Loop; internal readonly PitHand[] Hands = new PitHand[2]; internal readonly PitTools Tools; float calm = 9f, hurtSound; bool first = true; internal float Taken; internal Action<float, Vector3> Pained;
        const float Shove = 4.5f; /// <summary>1 when the body has just been set somewhere else; the stage draws it as a blink.</summary>
        internal float Blink; internal PitSelf(R23PlayableLoop loop) { Loop = loop; Owned = true; Name = "YOU"; Tools = new PitTools(this); }
        R23HandsWeapons Guns { get { return Loop.Gameplay; } }
        internal int Main { get { return Loop.Rig.PrimaryHand == 0 ? 0 : 1; } }

        internal override void Step(float dt)
        {
            base.Step(dt); if (Blink > 0f) Blink -= dt * 3.4f; var rig = Loop.Rig; Head = rig.Head.transform.position; Feet = new Vector3(Head.x, rig.FeetWorld.y, Head.z); if (Head.y < Feet.y + .5f) Head.y = Feet.y + .5f; Velocity = rig.MotionVelocity; Look = rig.Head.transform.forward; Health = Guns.Health; Armor = Guns.Shield;
            Read(0, rig.Left, rig.LeftInput, dt); Read(1, rig.Right, rig.RightInput, dt); first = false;
            calm += dt; if (!Down && calm > 4f) { float top = Mathf.Min(100f, (Mathf.Floor((Health - .5f) / 33.4f) + 1f) * 33.4f); if (Health < top - .05f) Guns.ApplyPlayerGain(Mathf.Min(12f * dt, top - Health), 0f); }
            if (SlideFor > 0f) { var flat = PitNav.Flat(Velocity); if (flat.sqrMagnitude > .3f) SpeedModifierBus.RaiseVelocityImpulse(flat.normalized, flat.magnitude * dt * (SlideGrip < .7f ? 1.9f : 1.2f)); }
            Grapple(dt); Groove(dt); /* floor 9, PitHook.cs, PitBeat.cs */ Swim(dt); Carry(dt); Tools.Step(dt); LendAHand(dt); Rescue(dt); Wedged(dt); Astray(dt); Fallen(dt); Apart(dt);
        }
        /// <summary>Where a hand is right now, not at the last step.</summary>
        internal void Now(int hand, out Vector3 at, out Quaternion turn) { var t = hand == 0 ? Loop.Rig.Left : Loop.Rig.Right; at = t.position; turn = t.rotation * R23TrackedGripPose.LocalRotation; }
        /// <summary>Nobody stands inside somebody: whoever walks into a body slides back out of it. The arms of the chef do this themselves, the jelly wants you inside.</summary>
        void Apart(float dt)
        {
            if (!Standing || Grip != null) return; foreach (var f in Run.Foes)
            {
                Vector3 lies; float wide; for (int i = 0; i < 4 && !f.Dead && f.Brain.Bulk(i, out lies, out wide); i++) { var gap = PitNav.Flat(Head - lies); float deep = wide - gap.magnitude; if (deep <= 0f || Feet.y > lies.y + 2.4f) continue; var aside = gap.sqrMagnitude > .01f ? gap.normalized : PitNav.Flat(f.Front); SpeedModifierBus.RaiseVelocityImpulse(aside, Mathf.Min(deep * 45f + Mathf.Max(0f, -Vector3.Dot(PitNav.Flat(Velocity), aside)) * 9f, 50f) * dt); }
                if (f.Dead || f.Flying || f.Radius < .4f || f.Is(PitMood.Hidden) || f.Kind == "wobble" || f.Kind == "headliner" && f.Is(PitMood.Open) || f.Kind == "kingconga" || f.Kind == "offopen" || f.Kind == "vacuumtube" && f.Is(PitMood.Safe) /* floor 10 */ || f.Kind.StartsWith("cb_arm", StringComparison.Ordinal) || Head.y < f.Pos.y || Feet.y > f.Pos.y + f.Tall * .9f) continue; var off = PitNav.Flat(Head - f.Pos); float least = f.Tall > 1.4f && f.Tall < 10f ? f.Radius + (f.Tall > 2.2f ? .6f : .35f) : f.Radius * .9f + .1f, far = off.magnitude; /* nobody has a face, or a belly, right before their eyes */ if (far > least) continue;
                var way = far > .05f ? off / far : -PitNav.Flat(Look).normalized; float inward = Mathf.Max(0f, -Vector3.Dot(PitNav.Flat(Velocity), way)); SpeedModifierBus.RaiseVelocityImpulse(way, Mathf.Min((least - far) * 45f + inward * 9f, 60f) * dt);
            }
        }
        Vector3 pushed, pushedAt; float pushedFor, backFor;
        /// <summary>In a gap that is too narrow the mover lets nobody out, although nothing sits inside the body. Whoever leans on a wall gets away when they pull back; whoever has pushed one way and then the other and still stands there is stuck.</summary>
        bool Nowhere(float dt, float x, float y)
        {
            if (Down || Grip != null || Loop.Rig.MotionPaused || Swims /* up and down there is a way, too */ || PitNav.Flat(Feet - pushedAt).magnitude > .06f) { pushedAt = Feet; pushed = Vector3.zero; pushedFor = backFor = 0f; return false; } if (x * x + y * y < .3f) return false; float h = Loop.Rig.StickHeading, s = Mathf.Sin(h), c = Mathf.Cos(h); var way = new Vector3(x * c + y * s, 0f, y * c - x * s).normalized;
            if (pushed == Vector3.zero) pushed = way; float same = Vector3.Dot(pushed, way); if (same > .5f) pushedFor += dt; else if (same < -.4f) backFor += dt; if (pushedFor < .5f || backFor < .5f) return false; pushedAt = Vector3.one * 9999f; return true;
        }
        float stuckFor; Vector3 stuckAt; internal int Freed; static readonly Collider[] around = new Collider[16];
        /// <summary>A kick can throw a body into a niche between a wall and a prop where both overlap it, and then the mover lets it go nowhere. Pushing the stick for over a second without moving, inside something solid: back to the nearest free floor.</summary>
        void Wedged(float dt)
        {
            var stick = Loop.Rig.LastFrame; bool nowhere = Nowhere(dt, stick.MoveX, stick.MoveY); if (Down || Grip != null || Swims && (Feet - stuckAt).magnitude > .06f || !nowhere && Mathf.Abs(stick.MoveX) + Mathf.Abs(stick.MoveY) < .5f || !nowhere && PitNav.Flat(Feet - stuckAt).magnitude > .06f) { stuckFor = 0f; stuckAt = Feet; return; } if (!nowhere && (stuckFor += dt) < 1.2f) return; stuckFor = 0f;
            int n = Physics.OverlapCapsuleNonAlloc(Feet + Vector3.up * .45f, Head, .1f, around, Run.Floor.Mask, QueryTriggerInteraction.Ignore); bool solid = false; for (int i = 0; i < n; i++) if (!around[i].transform.IsChildOf(Loop.Rig.transform)) solid = true; if (!solid && !nowhere) return;
            int room = Home(), node = Run.Floor.Nav.NearestHere(Feet, 2.5f, false, room); Vector3? to = null; if (node >= 0) to = Run.Floor.Nav.Place(node); else if (room >= 0) { var way = PitNav.Flat(Run.Floor.Rooms[room].Middle - Feet); for (float d = .3f; d < way.magnitude && to == null; d += .25f) { var at = Run.OnFloor(Feet + way.normalized * d); if (Run.Floor.Nav.Walkable(at, .4f)) to = at; } }
            if (to == null) return; Freed++; Debug.Log("PIT freed a wedged body at " + (Feet - PitStage.Home).ToString("0.0") + " to " + (to.Value - PitStage.Home).ToString("0.0")); Place(to.Value, Mathf.Atan2(Look.x, Look.z) * Mathf.Rad2Deg);
        }
        /// <summary>The room this body belongs to right now: never the one behind a door that is shut.</summary>
        int Home() { int now = Run.Script == null ? -1 : Run.Script.RoomNow, at = Run.Floor.RoomAt(Feet); return now < 0 || at == now || Open(at) ? at : now; }
        bool Open(int room) { if (room < 0) return false; if (Run.Script != null && room == Run.Script.Bound) return true; var d = Run.Floor.DoorBetween(room, Run.Script == null ? -1 : Run.Script.RoomNow); return d != null && d.Open; }
        /// <summary>Whoever got behind a shut door by some push or crack is back with the others after three seconds: nobody can be locked out.</summary>
        void Astray(float dt)
        {
            int now = Run.Script == null || !Run.Script.Started ? -1 : Run.Script.RoomNow; if (now < 0 || Down || Grip != null || Run.Script.Given != PitPowers.None || Run.Floor.In(now, Feet) || Open(Run.Floor.RoomAt(Feet))) { astray = 0f; return; } if ((astray += dt) < 3f) return; astray = 0f;
            Vector3 at; float yaw = Mathf.Atan2(Look.x, Look.z) * Mathf.Rad2Deg; int node = Run.Floor.Nav.NearestHere(Feet, 5f, true, now); if (node >= 0) at = Run.Floor.Nav.Place(node); else if (!Run.Floor.Mark(now, "start" + (Index % 4 + 1), out at, out yaw) && !Run.Floor.Mark(now, "start1", out at, out yaw)) return;
            Freed++; Debug.Log("PIT back into the room from " + (Feet - PitStage.Home).ToString("0.0") + " to " + (at - PitStage.Home).ToString("0.0")); Place(at, yaw);
        }
        float astray, lostFor; Vector3 firm; int firmIn = -1; float firmFor; internal int Slips;
        /// <summary>High up nobody dies of a missed jump: whoever falls below the room, or flies out of it for more than two seconds, is set back to where they last stood in it, a scratch poorer.</summary>
        void Fallen(float dt)
        {
            int now = Run.Script == null || !Run.Script.Started ? -1 : Run.Script.RoomNow; if (now < 0 || Run.Script.Winged && Run.Script.Slug == "dead-air") { firmIn = -1; lostFor = 0f; return; } if (firmIn != now) { firmIn = now; firmFor = 0f; Vector3 s; float y; if (Run.Floor.Mark(now, "start1", out s, out y)) firm = s; else firm = Feet; }
            bool inside = Run.Floor.In(now, Feet); if (inside && Loop.Rig.Supported) { if ((firmFor += dt) > .35f && Run.Floor.Nav.Walkable(Feet, .4f)) { firm = Feet; firmFor = 0f; } } else firmFor = 0f; if (Down || Grip != null) { lostFor = 0f; return; }
            float low = Run.Floor.Bottom(now) - 3f; if (Feet.y > low && (Run.Script.Given == PitPowers.None /* indoors: Astray, without a scratch */ || Run.Floor.Near(now, Feet, 4f) || Open(Run.Floor.RoomAt(Feet)))) { lostFor = 0f; return; } if (Feet.y > low - 6f && (lostFor += dt) < (Feet.y > low ? 2f : .25f)) return; lostFor = 0f;
            Slips++; Place(firm, Mathf.Atan2(Look.x, Look.z) * Mathf.Rad2Deg); Run.Sound.Flat("down_you", .5f); if (Guns.Health + Guns.Shield > 12f) Guns.ApplyPlayerDamage(8f, firm); SafeFor = 1.2f;
        }
        bool armedOnce; float bareFor;
        /// <summary>Whoever lost or emptied everything in the middle of a fight does not have to finish it with bare hands: after a while something useful drops at their feet.</summary>
        void LendAHand(float dt)
        {
            if (Tools.Armed || Tools.AnyGun) { armedOnce = true; bareFor = 0f; return; } /* a gun without rounds: PitRescue.cs brings a box */ if (!armedOnce && Run.Script != null && Run.Script.Check >= 2) { armedOnce = true; bareFor = 6f; } /* came in late: the crew lends a hand soon */ if (!armedOnce || !Standing || Run.Alive == 0 || Run.Script == null || Run.Script.Bound >= 0) { bareFor = Mathf.Min(bareFor, 6f); return; }
            if ((bareFor += dt) < 11f) return; bareFor = -14f; var way = PitNav.Flat(Look).normalized * 1.1f; var at = Feet + (Run.Floor.Clear(Chest, Chest + way * 1.3f) ? way : Vector3.zero) + Vector3.up * 1.3f; Run.Script.Request("bare", 0, at, "", this);
        }
        void Read(int i, Transform t, Ashfall.Modules.Player.HandSample s, float dt)
        {
            var h = Hands[i]; h.Was = first ? t.position : h.At; h.At = t.position; h.Turn = t.rotation * R23TrackedGripPose.LocalRotation; var v = (h.At - h.Was) / Mathf.Max(.001f, dt); if (v.sqrMagnitude > 900f) v = Vector3.zero; v -= Loop.Rig.MotionVelocity * .9f; h.V = Vector3.Lerp(h.V, v, 1f - Mathf.Exp(-28f * dt)); h.GripWas = h.Grip; h.TriggerWas = h.Trigger; h.Grip = s.Grip; h.Trigger = s.Trigger; h.Tracked = s.Tracked; Hands[i] = h; if (h.GripDown) squeezed[i] = .3f; else squeezed[i] -= dt;
        }

        internal override float Hurt(float damage, Vector3 from, PitPain pain, Vector3 push)
        {
            Health = Guns.Health; Armor = Guns.Shield; if (!Standing || SafeFor > 0f || damage < 0f) return 0f; damage *= Run.Level.Damage * (Wear == null ? 1f : Wear.Skin); if (damage > 60f) damage = 60f; float before = Health + Armor;
            if (damage > 0f)
            {
                if (Armor + Health - damage < 1f) { Guns.ApplyPlayerDamage(Mathf.Max(0f, before - 1f), from); GoDown(); }
                else Guns.ApplyPlayerDamage(damage, from); calm = 0f; Taken += damage; if (damage >= 3f) SafeFor = .3f; Run.Script?.Blamed(Run.Blame, damage);
            }
            push.y = 0f; if (push.sqrMagnitude > .04f && Grip == null && !UI.Zine.ZineFeedback.ReduceMotion) SpeedModifierBus.RaiseVelocityImpulse(push.normalized, Mathf.Min(Shove, push.magnitude)); /* flat and short: a blow is felt in the hands, not in the stomach */ if (pain == PitPain.Ink && InkFor <= 0f) InkFor = 2f; if (pain == PitPain.Ice) Slow(1.2f, .5f); if (pain == PitPain.Goo) Slow(1.5f, .5f);
            Buzz(0, Mathf.Clamp01(.35f + damage * .03f), .12f); Buzz(1, Mathf.Clamp01(.35f + damage * .03f), .12f); if (Run.Clock - hurtSound > .4f) { hurtSound = Run.Clock; Run.Sound.Flat(pain == PitPain.Fire ? "you_burn" : pain == PitPain.Shock ? "you_shock" : "hurt_you", .8f); } Pained?.Invoke(damage, from); return Mathf.Max(damage, .01f);
        }
        internal void GoDown() { if (Down) return; Down = true; Health = 1f; Grip = null; Run.Falls++; Tools.Stow(); Run.Sound.Flat("down_you", 1f); }
        internal override void Rise(float health) { base.Rise(health); float want = Mathf.Max(health, 1f); if (Guns.Health < want) Guns.ApplyPlayerGain(want - Guns.Health, 0f); calm = 0f; Tools.Wake(); }
        internal override void Heal(float health, float armor) { Guns.ApplyPlayerGain(Mathf.Max(0f, health), Mathf.Clamp(50f - Guns.Shield, 0f, armor)); }
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { return Tools.Guard(at, way, size, damage, out back); }

        internal override void Place(Vector3 feet, float yaw)
        {
            base.Place(feet, yaw); Blink = 1.25f; var rig = Loop.Rig; var look = feet + Quaternion.Euler(0, yaw, 0) * Vector3.forward * 10f; Loop.Climbing?.ResetMotion(); rig.SetSpawn(feet + Vector3.up * .02f, look); Loop.Calibration?.NotifyRootPoseReset(); first = true;
        }
        internal override string Lose() { return Tools.Lose(); }
        /// <summary>On a wall: the hands slip. On top of something nobody gets to: set down beside the fight.</summary>
        internal override void Fetch(Vector3 at)
        {
            var c = Loop.Climbing; bool holds = c != null && (c.LeftAnchored || c.RightAnchored); Slips9 = 1.6f; if (holds) c.ResetMotion(); else Place(at, Mathf.Atan2(Look.x, Look.z) * Mathf.Rad2Deg); SafeFor = Mathf.Max(SafeFor, .8f); Debug.Log("PIT fetched down from " + (Feet - PitStage.Home).ToString("0.0") + (holds ? ", hands slipped" : ", set down at " + (at - PitStage.Home).ToString("0.0"))); Loop.UI.HudBand?.Slam("NOT UP THERE", "THE FIGHT IS DOWN HERE", UI.Zine.ZineTheme.Gold, UI.Zine.ZineTheme.Toner, 1.8f);
        }
        /// <summary>So long walls do not hold (Fetch).</summary>
        internal float Slips9;
        internal override void Save() { Tools.Save(); } internal override void Restore() { Tools.Restore(); }
        readonly float[] squeezed = new float[2]; // just closed: only that takes things from afar, not a fist that has been shut all along
        /// <summary>The same rule as the ring round a gun: near the hand, or up to two meters away with the hand pointing at it. What lies on the floor needs nobody to bend down.</summary>
        internal override bool Points(PitItem i, Vector3 at, bool take)
        {
            if (i.Wide) return false; for (int h = 0; h < 2; h++)
            {
                if (!Hands[h].Tracked || take && squeezed[h] <= 0f) continue; var to = at - Hands[h].At; float far = to.magnitude; bool low = at.y < Feet.y + .7f && PitNav.Flat(to).magnitude < .75f && to.y < .3f, near = far < .55f || low, aimed = far < HandsWeapons.R23WeaponPickupRules.Reach && Vector3.Dot(Hands[h].Forward, to / Mathf.Max(.01f, far)) > HandsWeapons.R23WeaponPickupRules.AimDot;
                if (!near && (!aimed || Run.Alive > 0 && Tools.Swaps(i.What)) || !Run.Floor.Clear(Hands[h].At, at)) continue; if (take) squeezed[h] = 0f; return true;
            }
            return false;
        }
        internal override bool Reaches(Vector3 at, bool wide)
        {
            if (wide) return PitNav.Flat(at - Feet).magnitude < .85f && at.y > Feet.y - .5f && at.y < Head.y + .5f || (Hands[0].At - at).magnitude < .4f || (Hands[1].At - at).magnitude < .4f;
            for (int i = 0; i < 2; i++) if (Hands[i].Grip > .6f && (Hands[i].At - at).magnitude < .38f) { return true; } return false;
        }
        internal override bool Take(string what, PitItem item)
        {
            if (what == "soda" || what == "tape") return base.Take(what, item); if (what == "ammo") return Tools.Ammo(1f); if (what == "pick") return true; return Tools.Take(what, item);
        }

        // Pulled by a grip: the rig moves you there, walls still count.
        /// <summary>Something else that carries this body right now, at the speed it gives (a rope line, floor 8). Null: nothing.</summary>
        internal Func<PitSelf, Vector3> Ride;
        void Carry(float dt)
        {
            var rig = Loop.Rig; if (Ride != null && Grip == null) { rig.PitCarry = Vector3.ClampMagnitude(Ride(this), 14f); rig.PitCarried = true; return; } var g = Grip; if (g == null || g.Pull <= 0f) { rig.PitCarry = Vector3.zero; rig.PitCarried = false; return; } var to = g.At - Chest; if (g.By != null && g.Near > 0f && PitNav.Flat(to).magnitude < g.Near) { rig.PitCarry = Vector3.zero; rig.PitCarried = true; return; } to.y = Mathf.Clamp(to.y, -.2f, .35f); rig.PitCarry = Vector3.ClampMagnitude(to * 6f, g.Pull); rig.PitCarried = true;
        }
        PitSwim swim; bool wetHead, wetBody; float bubbles; /// <summary>In the water: the rig swims (PitSwim.cs). Splash, bubbles from the mouth, a rustle for every stroke.</summary>
        internal bool Swims { get { return Loop.Rig.Swimming; } } internal float Strokes { get { return swim == null ? 0f : swim.Strokes; } }
        void Swim(float dt)
        {
            if (Float(dt)) return; /* floor 6, PitFloat.cs */ var rig = Loop.Rig; var script = Run.Script; bool can = Run.Water.On && script != null && script.Has(PitPowers.Swim); if (!can) { rig.PitSwims = null; wetBody = wetHead = false; return; } if (swim == null || swim.Water != Run.Water) swim = new PitSwim { Water = Run.Water }; swim.Scooter = script.Has(PitPowers.Jet); swim.Limp = Down; swim.Pace = Pace * PitWalk.Value; rig.PitSwims = swim; if (Run.Quiet) return;
            bool body = Run.Water.Wet(Feet + Vector3.up * .9f), head = Run.Water.Wet(Head); var at = new Vector3(Head.x, Run.Water.Top, Head.z); if (body != wetBody) { wetBody = body; if (Velocity.y < -1.5f || Velocity.y > 2f) { Run.Sound.Play("swim_splash", at, .8f); Run.Fx.Burst(PitBit.Drop, at, 14, 3f, .09f, .5f, new Color(.75f, .95f, 1f), 9f); Run.Fx.Flat(PitBit.Ring, at, .5f, 1.6f, .6f, new Color(.7f, .95f, 1f, .6f)); } }
            if (head != wetHead) { wetHead = head; if (Run.Sound != null) Run.Sound.Muffled = head; }
            for (int i = 0; i < 2; i++) if (swim.Pulled[i] > .35f && swim.Pulled[i] > pulled[i] + .2f) { Run.Sound.Play("swim_stroke", Hands[i].At, .25f + .3f * swim.Pulled[i]); Bubble(Hands[i].At, 3); Buzz(i, .12f + .2f * swim.Pulled[i], .04f); pulled[i] = swim.Pulled[i]; } else pulled[i] = Mathf.Min(pulled[i], swim.Pulled[i]);
            if (swim.Rushing && (whirr -= dt) < 0f) { whirr = .96f; Run.Sound.Play("scooter_loop", Hands[1 - Main].At, .8f); } else if (!swim.Rushing) whirr = 0f; if (head && (bubbles -= dt) < 0f) { bubbles = swim.Rushing ? .12f : 2.6f; Bubble(Head + Look * .25f + Vector3.down * .12f, swim.Rushing ? 2 : 5); }
        }
        float whirr; readonly float[] pulled = new float[2]; void Bubble(Vector3 at, int n) { Run.Fx.Burst(PitBit.Ring, at, n, .5f, .035f, 1.3f, new Color(.8f, .97f, 1f, .7f), -2.2f); }
        internal static void Buzz(int hand, float amplitude, float seconds) { var device = InputDevices.GetDeviceAtXRNode(hand == 0 ? XRNode.LeftHand : XRNode.RightHand); if (device.isValid) device.SendHapticImpulse(0u, Mathf.Clamp01(amplitude), seconds); }
    }
}

namespace Ashfall.Integration.Playable
{
    using Ashfall.Core;
    public sealed partial class R23VRRig
    {
        // THE PIT: a foe that has hold of you moves you (PitSelf.Carry). Same door into the motion as a grapple pull.
        internal bool PitCarried; internal Vector3 PitCarry;
        bool EvaluatePitCarry(InputFrame frame, float dt, out Vector3 delta, out Vector3 velocity)
        {
            delta = velocity = Vector3.zero; if (!PitCarried || CarrierActive || Riding || GameplayBlocked || MenuLocomotion || !frame.Tracked || frame.Paused) return false; velocity = PitCarry; delta = velocity * dt; if (Climbing != null) Climbing.ResetMotion(); /* the hands come along (as in PitSwim) */ return true;
        }
        bool AcceptPitCarry() { if (!PitCarried) return false; motor.SetVelocity(F(PitCarry)); grounded = FeetOnFloor(transform.position); return true; }
    }
}

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        /// <summary>THE PIT: where the gun in the hand really points.</summary>
        internal bool PitBore(out Vector3 from, out Vector3 way) { from = way = Vector3.zero; if (muzzle == null || !HasWeapon) return false; from = muzzle.position; way = muzzle.forward; return true; }
        /// <summary>THE PIT: where the blade in the hand is right now.</summary>
        /// <summary>For the test player: where the free hand takes hold for the next step of the M60's reload, and which way it goes from there.</summary>
        internal int PitBelt(out Vector3 grab, out Vector3 move)
        {
            grab = move = Vector3.zero; if (!IsM60 || !M60Ready || round == null) return 0; var s = round.M60.Stage; if (s == R24M60Stage.Ready) return 0; bool left = primaryHand == 0; var model = m60View.Model; grab = model.TransformPoint(From(R24M60Definition.Grab(s, left)));
            move = model.TransformVector(s == R24M60Stage.CoverOpen ? new Vector3(0, -.13f, 0) : s == R24M60Stage.NeedsFeed ? new Vector3(left ? -.12f : .12f, 0, 0) : s == R24M60Stage.BoxSeated ? new Vector3(0, -.11f, 0) : s == R24M60Stage.NeedsCharge ? new Vector3(0, 0, -.14f) : Vector3.zero); return (int)s;
        }
        internal int PitOwned { get { return ownedWeaponOrder.Count; } }
        /// <summary>A gun that lies in the world although nobody left it: back among the guns this player carries, with every round it had. false: there is no such gun any more.</summary>
        internal bool PitReturn(string id)
        {
            R23WeaponInstanceInfo info; if (round == null || id == null || ownedWeapons.Contains(id) || !droppedWeapons.ContainsKey(id) || !round.TryReadWeaponInstance(id, out info)) return false; WorldWeapon ground; if (droppedWeapons.TryGetValue(id, out ground) && ground.Visual != null) { ground.Visual.gameObject.SetActive(false); Destroy(ground.Visual.gameObject); }
            droppedWeapons.Remove(id); starterWorldAtHome.Remove(id); ownedWeapons.Add(id); ownedWeaponOrder.Add(id); UpdateWeaponPresentation(); return true;
        }
        /// <summary>So many rounds are in this gun, the pocket stays as it is.</summary>
        internal Transform PitHeldRoot { get { return weapon; } }
        /// <summary>For the tests: what the game holds, and whether one sees it.</summary>
        internal string PitSeen { get { if (!HasWeapon) return "no gun"; int n = 0; foreach (var r in weapon.GetComponentsInChildren<Renderer>()) if (r.enabled) n++; return ResolveWeaponProfile(activeActionId) + (weapon.gameObject.activeInHierarchy && n > 0 ? " seen" : " NOT SEEN") + (presentationSuppressed ? ", suppressed" : "") + (gameplayPaused ? ", paused" : "") + (hadFocus ? "" : ", no focus") + (displayedPoseValid ? "" : ", no pose"); } }
        internal bool PitRounds(string id, int loaded)
        {
            R23WeaponInstanceInfo info; if (round == null || !round.TryReadWeaponInstance(id, out info)) return false; loaded = Mathf.Clamp(loaded, 0, info.Capacity); bool pair = R23RoundState.IsDualProfile(info.ProfileId); return ReconcileNetworkAmmo(id, loaded, pair ? (loaded + 1) / 2 : -1, pair ? loaded / 2 : -1, round.ReadReserve(id));
        }
        /// <summary>Takes every round out of a gun and puts them back into the pocket.</summary>
        internal bool PitUnload(string id) { if (round == null || !ownedWeapons.Contains(id)) return false; int all = ReadReserve(id) + ReadWeaponState(id).Loaded; if (!round.ReconcileNetworkAmmo(id, 0, -1, -1, all)) return false; UpdateWeaponPresentation(); return true; }
        internal bool PitBlade(out Vector3 low, out Vector3 tip) { low = tip = Vector3.zero; var owner = round == null ? null : round.Melee; if (!KnifeUsable || owner == null || weapon == null) return false; low = weapon.TransformPoint(From(owner.BladeBasePoint)); tip = weapon.TransformPoint(From(owner.BladeTipPoint)); return true; }
    }
}
#endif
