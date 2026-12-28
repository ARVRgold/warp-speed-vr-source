#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>LOCKJAW: stands in the row and breathes. The question: which locker is not a locker? The answer: tease it from a step away, let it snap, and hit the tongue while the door hangs open. Shut, it is a tin wall.</summary>
    internal sealed class Lockjaw : Floor1Brain
    {
        const float Near = 2.55f, Pain = 9.5f, Caught = 48f, Patience = 5f; static readonly PitShotKind Sneaker = new PitShotKind("sneaker") { Speed = 10.5f, Fall = 6f, Damage = 7f, Radius = .17f, Push = 3f, Ink = new Color(.4f, .9f, 1f), Spin = 720f };
        bool loose; float tongue, fog, stare; bool peeked;
        internal override bool Worth { get { return Me.Is(PitMood.Open) || Me.Is(PitMood.Stunned); } } internal override float Shy { get { return 1.5f; } }
        protected override PitHitKind Closed(PitHitKind kind) { return PitHitKind.Armor; }
        internal override void Setup() { On("do_bite", new PitBlow { Damage = Pain, Reach = 2.35f, Arc = 38f, Push = 4f }); On("do_spit", Sneaker, "mouth"); Me.Heft = 5f; Stagger = 0f; Me.TurnRate = 200f; Guts = PitBit.Confetti; GutsCount = 26; loose = Me.Variant == 1; }
        protected override IEnumerator Enter() { if (loose) yield return base.Enter(); }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); tongue = 0f; if (!loose) { yield return Lurk(); loose = true; if (Far < Near + .5f) { yield return Tell("tell_bite"); yield return Gape("do_bite", .55f); } else yield return Do("taunt"); yield break; }
            if (Far > 4.5f && SeesT && Chance(.5f)) { yield return Claim(false, 6f, 2f); if (Turn) { yield return Tell("tell_spit"); yield return Gape("do_spit", .7f); } Free(); yield return Innocent(Rnd(.3f, .6f)); yield break; }
            yield return Approach(2.1f, 3f, 2.5f); // hops along shut, a wardrobe in a hurry
            yield return Claim(true, 2.8f, 2.2f); if (!Turn) { yield return Innocent(Rnd(.8f, 1.4f)); yield break; } if (Far > 2.4f) yield return Approach(2.1f, 1.4f, 1.3f);
            if (Far < 3.1f) { yield return Tell("tell_bite"); yield return Gape("do_bite", .55f); } Free(); yield return Innocent(Chance(.25f) ? Rnd(.9f, 1.3f) : Rnd(.4f, .8f));
        }
        /// <summary>A locker among lockers. Fog out of the slits is the tell; whoever comes close gets an eye, then the door.</summary>
        IEnumerator Lurk()
        {
            float yaw = Me.Yaw; Me.Act("shutidle", 1f, true); for (float t = 0f; ; t += Dt)
            {
                Me.FaceNow(yaw); Me.Go(Vector3.zero); float near = 99f; foreach (var b in Run.Bodies) if (b.Standing) { var d = PitNav.Flat(b.Feet - Me.Pos); if (d.magnitude < near) near = d.magnitude; } stare = near < 5f ? stare + Dt : 0f;
                if (!peeked && near < 4.2f) { peeked = true; yield return Do("peek"); Me.Act("shutidle", 1f, true); } if (near < Near && t > .4f || stare > Patience || t > 60f) { if (Run.Tokens.Take(Me, Me.Target, true) || stare > Patience + 3f) yield break; } yield return null;
            }
        }
        /// <summary>Its door is open while it bites, and a bit longer than it would like.</summary>
        IEnumerator Gape(string clip, float rate) { Me.Act(clip, rate, false, T != null ? T.Chest : Me.Aim); Hold(PitMood.Open, true); int c = Me.Rig.ActionIndex; for (float t = 0f; t < 3f && Me.Rig.ActionIndex == c && Me.Rig.Busy; t += Dt) yield return null; if (Me.Model.Has("pant")) Me.Act("pant", 1f, true); yield return Still(.75f); Hold(PitMood.Open, false); Me.Rest(); }
        /// <summary>Nothing to see here. Only a locker.</summary>
        IEnumerator Innocent(float seconds) { Me.Act("shutidle", 1f, true); yield return Rest(seconds); Me.Rest(); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (!loose && amount <= 0f) stare = Patience; if (amount <= 0f || !Me.Is(PitMood.Open) || Me.Is(PitMood.Stunned)) return amount; tongue += amount; if (tongue > Caught && amount < Me.Hp) { tongue = -999f; Noise("lockjaw_hurt"); Me.Stun(1.9f); } return amount; // the door falls shut on its own tongue
        }
        internal override void Stopped(PitBody by) { Hold(PitMood.Open, true); tongue = -999f; Me.Stun(1.6f); }
        void Noise(string what) { Run.Sound.Play(what, Me.Middle, 1f); }
        internal override void Frame(float dt) { if (Run.Quiet || !In("shutidle") || (fog += dt) < 1.7f) return; fog = 0f; Fx.Burst(PitBit.Puff, Me.Pos + Vector3.up * Me.Tall * .72f + Me.Front * (Me.Radius * .5f + .15f), 4, .25f, .16f, 1.3f, new Color(.9f, .97f, 1f, .55f), -.35f, Me.Front * .55f, 1f, 2.4f); }
    }

    /// <summary>KLEPTO: takes the gun out of your hand and shows it to you from a perch. The question: where did my gun go? The answer: shoot it down or swat it when it comes to gloat; what it stole falls out of its claws.</summary>
    internal sealed class Klepto : Floor1Brain
    {
        const float Scratch = 9f, Reach = .62f; const int Word = 100; int seat; float showed; PitRig prize; string shown;
        internal override float Shy { get { return 3f; } } internal override bool Worth { get { return base.Worth && Me.Pos.y - Goal.y < 3.2f; } }
        internal override void Setup() { Me.Flying = true; Me.Heft = .5f; Stagger = .5f; ReelSeconds = .9f; Guts = PitBit.Feather; GutsCount = 14; GutsInk = new Color(.2f, .2f, .3f); Me.TurnRate = 620f; On("do_snatch", new PitBlow { Damage = Scratch, Point = "claws", Radius = Reach, Push = 1.5f, Then = Rob }); }
        /// <summary>Where the robbed one is: the thing leaves the hand there, and the host hears a number.</summary>
        void Rob(PitBody b) { if (Me.Loot != null) return; foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Kind == "klepto" && f.Loot != null) return; int n = Steal(b); if (n < 0) return; Me.Loot = Goods[n]; if (Run.Host) Heard(Word + n, b); else Run.Net?.Word(Me, Word + n); }
        internal override void Heard(int word, PitBody from) { if (word < Word || word - Word >= Goods.Length) return; Me.Loot = Goods[word - Word]; Run.Net?.Tell("loot", Me.Id, 0, Vector3.zero, Me.Loot); showed = 0f; Me.Rethink(Flee()); }
        protected override IEnumerator Life()
        {
            if (Me.Loot != null) { yield return Gloat(); yield break; }
            yield return Hover(4.4f, 2.2f, Rnd(.9f, 1.8f), .75f); yield return Claim(true, 4.2f, 2.5f); if (!Turn) { if (Chance(.4f)) yield return Do("taunt"); yield break; }
            yield return FlyTo(() => Goal + PitNav.Flat(Me.Pos - Goal).normalized * 3f + Vector3.up * 1.9f, .5f, 1.3f); yield return Tell("tell_snatch"); if (T == null) { Free(); yield break; }
            // The dive: the claws are where the hands are when the clip says so.
            const float dive = .36f; int c = Me.Model.Clip("do_snatch"); float ev = c < 0 ? .3f : Me.Model.Clips[c].EventAt("strike", .3f), rate = Mathf.Clamp(ev / dive, .4f, 2.5f); Me.Act("do_snatch", rate, true, T.Chest); var goal = T.Chest + T.Look * .2f + PitNav.Flat(T.Velocity) * (dive * .6f); var way = (goal - Me.Rig.Point("claws")) / (ev / rate); way = Vector3.ClampMagnitude(way, 12.5f); Me.Vel = way;
            for (float t = 0f; t < ev / rate + .06f; t += Dt) { Me.Go(way); Me.Face(Me.Pos + way); yield return null; } for (float t = 0f; t < .7f; t += Dt) { Me.Go(PitNav.Flat(way).normalized * 5f + Vector3.up * 3f); Me.Face(Me.Pos + way); yield return null; } Me.Rest(); Free();
        }
        IEnumerator Flee() { Me.Set(PitMood.Fast, true); if (Me.Model.Has("carry")) Me.Act("carry", 1f, true); yield return FlyTo(Perch(), .7f, 2.6f); Me.Set(PitMood.Fast, false); yield return Rest(.7f); }
        Func<Vector3> Perch()
        {
            Vector3 best = Me.Pos + Vector3.up; float most = -1f; int n = Run.Floor.Marks(Me.Room, "high"); for (int i = 1; i <= n; i++) { Vector3 at; float yaw; if (!Run.Floor.Mark(Me.Room, "high" + i, out at, out yaw)) continue; float d = PitNav.Flat(at - Goal).magnitude + Rnd(0f, 2f) - (i == seat ? 9f : 0f); if (d > most) { most = d; best = at; } } if (best.y - Goal.y > 3f) best.y = Goal.y + 3f; best = Run.Floor.Inside(best, Me.Room, .5f, Me.Tall); return () => best;
        }
        /// <summary>It cannot help itself: it has to come down and let you see it. Sometimes the thing goes off.</summary>
        IEnumerator Gloat()
        {
            Me.Act("carry", 1f, true); float a = Rnd(-50f, 50f); yield return FlyTo(() => Goal + Quaternion.Euler(0, a, 0) * (T == null ? Me.Front : PitNav.Flat(T.Look).normalized) * 2.7f + Vector3.up * 1.15f, .5f, 2.4f, .9f); Me.Act("gloat", 1f, true); showed++;
            for (float t = 0f; t < 2.1f; t += Dt) { Me.Go(new Vector3(0, (Goal.y + 1.05f + .12f * Mathf.Sin(Me.Age * 6f) - Me.Pos.y) * 3f, 0)); if (T != null) Me.Face(T.Feet); yield return null; } Me.Rest();
            if (Me.Loot != null && Me.Loot.StartsWith("gun:", StringComparison.Ordinal) && Chance(.4f)) { Me.Act("hurt"); Me.Push(-Me.Front * 5f); yield return Still(.2f); Me.Stun(1.4f); yield return null; }
            yield return FlyTo(Perch(), .7f, 2.2f); yield return Rest(Rnd(.4f, 1f));
        }
        internal override void Stopped(PitBody by) { Free(); Me.Rethink(Splat()); }
        /// <summary>Beak first into the umbrella, then flat on the floor.</summary>
        IEnumerator Splat() { Me.Rest(); Me.Set(PitMood.Stunned, true); for (float t = 0f; t < 1.7f; t += Dt) { Me.Go(new Vector3(0, Mathf.Clamp((Run.OnFloor(Me.Pos).y + .1f - Me.Pos.y) * 5f, -7f, 2f), 0)); yield return null; } Me.Set(PitMood.Stunned, false); yield return FlyTo(() => Me.Pos + Vector3.up, .2f, .5f); }
        internal override void Began(string clip) { if (clip == "hurt" && !Run.Quiet && Me.Loot != null) { var at = Me.Rig.Point("claws"); Fx.Hit(at + Me.Front * .3f, .8f, Gold); Fx.Burst(PitBit.Puff, at, 5, 1.6f, .22f, .4f, Color.white, 0f, Me.Front * 2f); Run.Sound.Play("boom", at, .35f); } }
        // What it carries hangs under its claws: our own things as they are, a gun as a golden sparkle.
        internal override void Frame(float dt)
        {
            if (Run.Quiet) return; if (Me.Loot != shown) { shown = Me.Loot; prize?.Dispose(); prize = null; var m = shown == null ? null : Run.Prop(shown.StartsWith("gun:", StringComparison.Ordinal) ? "ammo" : shown); if (m != null) prize = new PitRig(m, Run.Stage, "Stolen"); }
            if (prize != null) { prize.Root.SetPositionAndRotation(Me.Rig.Point("claws") + Vector3.down * .12f, Quaternion.Euler(12f * Mathf.Sin(Me.Age * 5f), Me.Yaw + 90f, 0)); prize.Light = Me.Rig.Light; prize.Step(dt); }
        }
        internal override void Fell(Vector3 push) { prize?.Dispose(); prize = null; shown = null; } internal override void Gone() { prize?.Dispose(); prize = null; }
    }

    /// <summary>BOXER SHORTS: heart-print shorts with fists. The question: when is he tired? The answer: hands up means bounce, jab, jab, hook; after the hook the gloves hang. Hitting the gloves only makes him angry.</summary>
    internal sealed class BoxerShorts : Floor1Brain
    {
        const float Tired = 1.55f, Behind = .28f, Fury = 70f, Snap = 60f; readonly PitBlow jab = new PitBlow { Damage = 8f, Reach = 1.95f, Arc = 34f, Push = 2f }, hook = new PitBlow { Damage = 15f, Reach = 2f, Arc = 62f, Push = 6f }, upper = new PitBlow { Damage = 21f, Reach = 1.9f, Arc = 40f, Push = 5f, Lift = 1.1f, Stoppable = false };
        float cross, band; int round;
        internal override bool Worth { get { return !Me.Is(PitMood.Open); } } internal override float Shy { get { return 2.6f; } } protected override bool Bare { get { return !Me.Is(PitMood.Open); } } // Open = gloves up
        internal override void Setup() { On("do_jab", jab); On("do_hook", hook); On("do_upper", upper); Me.Heft = 2.4f; Stagger = 0f; Guts = PitBit.Heart; GutsCount = 22; GutsInk = new Color(1f, .3f, .4f); }
        protected override IEnumerator Life()
        {
            band = 0f; Hold(PitMood.Open, true); Me.Act("guard", 1f, true); yield return Approach(3f, 4f, 1.2f); yield return Circle(2.6f, Rnd(.6f, 1.4f), 1.15f); if (cross > Fury) { cross = 0f; yield return Counter(); yield break; }
            yield return Claim(true, 2.6f, 2.6f); if (!Turn) { yield return Do("taunt"); yield break; } Me.Act("guard", 1f, true); yield return Approach(1.65f, 1f, 1.9f);
            yield return Tell("tell_jab"); yield return Jab(); yield return Close(1.6f, .25f); yield return Tell("tell_jab"); yield return Jab(); yield return Close(1.6f, .3f); yield return Tell("tell_hook"); bool missed = Far - PitBody.Thick > hook.Reach + 1.3f; yield return Punch("do_hook", 1f, 1.3f);
            Hold(PitMood.Open, false); Free(); round++; if (missed) { Me.Stun(Tired + .5f); yield return null; } else yield return Still(Tired); // a hook that finds nobody winds him up like a spring
        }
        IEnumerator Jab() { yield return Punch("do_jab", 1.35f, 1.5f); }
        /// <summary>A step into the punch: whoever only leans back gets it anyway.</summary>
        IEnumerator Punch(string clip, float rate, float step) { int c = Me.Model.Clip(clip); float hit = c < 0 ? .15f : Mathf.Max(.08f, Me.Model.Clips[c].EventAt("strike", .2f) / rate); step = Mathf.Clamp(Far - 1.1f, 0f, step); Me.Act(clip, rate, false, T != null ? T.Chest : Me.Aim); int now = Me.Rig.ActionIndex; for (float t = 0f; t < 2f && Me.Rig.ActionIndex == now && Me.Rig.Busy; t += Dt) { if (t < hit) Me.Go(Me.Front * (step / hit)); yield return null; } }
        IEnumerator Close(float near, float most) { Me.Act("guard", 1f, true); for (float t = 0f; t < most && Far > near; t += Dt) { Me.Walk(Goal, 1.8f); Me.Face(Goal); yield return null; } }
        IEnumerator Counter() { yield return Approach(1.6f, 1f, 2.2f); yield return Tell("tell_upper", false); yield return Punch("do_upper", 1f, .9f); Hold(PitMood.Open, false); yield return Still(Tired); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Me.Is(PitMood.Open)) { cross += amount; return amount * Behind; } if (OnWeak(at, "band", .3f)) { band += amount; if (band > Snap && !Me.Is(PitMood.Stunned) && amount < Me.Hp) { band = -999f; Me.Stun(2f); } } return amount; // the elastic snaps, the shorts drop
        }
        internal override void Stopped(PitBody by) { Hold(PitMood.Open, false); Me.Stun(1.3f); }
        internal override void Frame(float dt) { if (!Run.Quiet && Me.Is(PitMood.Stunned) && Fx.R(0, 1) < dt * 5f) Fx.Pop(PitBit.Heart, Me.Pos + Vector3.up * (Me.Tall + .25f) + Fx.Sphere() * .35f, .05f, .22f, .7f, GutsInk); }
    }

    /// <summary>CART BLANCHE: a shopping cart that thinks it is a bull, and it has no brakes. The question: which way do I step? The answer: any way but back; it runs until it hits something and then lies there with its belly up.</summary>
    internal sealed class CartBlanche : Floor1Brain
    {
        const float Rush = 11.5f, Bend = 13f, Down = 3.4f; readonly List<PitFoe> rammed = new List<PitFoe>(); float spark;
        internal override bool Worth { get { return Me.Is(PitMood.Open); } } internal override float Shy { get { return 6.5f; } } protected override PitHitKind Closed(PitHitKind kind) { return kind == PitHitKind.Weak ? PitHitKind.Armor : kind; }
        internal override void Setup() { Contact = new PitBlow { Damage = 18f, Radius = .62f, Push = 9f, Lift = .5f, High = 1.5f, Stoppable = false, Sound = "cartblanche_crash" }; ContactEvery = 1.5f; Me.Heft = 6f; Stagger = 0f; Me.TurnRate = 260f; Guts = PitBit.Spark; GutsInk = new Color(.8f, .55f, .3f); GutsCount = 26; }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); Me.Rest(); if (!SeesT) { yield return Approach(16f, 4f); yield break; } if (Far < 5f) yield return BackOff(7f, 2f, 2.7f); yield return Claim(true, 7f, 3f); if (!Turn) yield break;
            for (float t = 0f; t < .5f; t += Dt) { Me.Face(Goal); yield return null; } Me.FaceNow(YawTo(Ahead(Rush, .7f))); yield return Tell("tell_charge", false, false); rammed.Clear(); Me.Act("do_charge", 1f, false); for (float t = 0f; t < .16f; t += Dt) { Me.Go(Me.Front * Rush * .5f); Me.FaceNow(Me.Yaw); yield return null; }
            var from = Me.Pos; yield return Charge(Rush, 6f, Bend, "run", 60f); Free(); if (!Crashed) { yield return Still(.9f); yield break; }
            float ran = PitNav.Flat(Me.Pos - from).magnitude; Hold(PitMood.Open, true); yield return Do("crash"); Me.Act("flail", 1f, true); yield return Still(Down + Mathf.Min(3f, ran * .12f)); Hold(PitMood.Open, false); yield return Do("up"); yield return Rest(Rnd(.4f, 1f));
        }
        float YawTo(Vector3 at) { var d = at - Me.Pos; return Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; }
        internal override void Began(string clip)
        {
            if (Run.Quiet) return; int c = Me.Model.Clip(clip); if (clip == "tell_charge") Fx.Lane(Run.OnFloor(Me.Pos), YawTo(Me.Aim), 1.5f, 16f, Me.Model.Clips[c].Seconds * Run.Level.Tell + .35f, Red);
            else if (clip == "crash") { Run.Shake(Me.Pos, .8f); Fx.Sparks(Me.Pos + Me.Front * .9f + Vector3.up * .7f, -Me.Front, 22, new Color(1f, .8f, .3f), 8f); Fx.Dust(Me.Pos + Me.Front * .6f, .9f, Dusty); }
        }
        internal override void Frame(float dt)
        {
            if (!In("run")) return; if (!Run.Quiet && (spark += dt) > .05f) { spark = 0f; Fx.Sparks(Me.Rig.Point("wheel"), -Me.Front + Vector3.up * .5f, 2, new Color(1f, .75f, .2f), 4f); }
            if (Run.Host) foreach (var f in Run.Foes) if (f != Me && !f.Dead && !f.Flying && f.Heft < 5f && !rammed.Contains(f) && PitNav.Flat(f.Pos - Me.Pos).magnitude < Me.Radius + f.Radius + .15f) { rammed.Add(f); Run.Strike(f, -1, 45f, f.Middle, Me.Front + Vector3.up * .4f, null, 9f, PitPain.Bash, 1f); break; } // it takes along whoever stands there
        }
    }

    /// <summary>COAT CHECK: twelve empty sleeves and one hat it is very proud of. The question: how do I get out of its arms? The answer: shoot the hat off; without it the coats run round in panic and nobody holds you.</summary>
    internal sealed class CoatCheck : Floor1Brain
    {
        const float Hat = 165f, Coats = .28f, Naked = 1f, Fright = 3.8f; float hat = Hat; bool bald; readonly PitBlow reach = new PitBlow { Damage = 6f, Reach = 4.7f, Arc = 16f, Push = 0f, Sound = "grab" }, whip = new PitBlow { Damage = 15f, Reach = 3f, Arc = 75f, Push = 7f }; bool hangs;
        internal override float Shy { get { return 5f; } } protected override bool Bare { get { return !Me.Is(PitMood.Open); } } // Open = the hat is gone
        internal override void Setup() { reach.Then = Catch; On("do_reach", reach); On("do_whip", whip); Me.Heft = 4f; Stagger = 0f; Me.TurnRate = 170f; Guts = PitBit.Confetti; GutsCount = 30; }
        void Catch(PitBody b) { Run.Grab(b, new PitGrip { By = Me, Point = Me.Model.Points.ContainsKey("grab") ? "grab" : "mouth", Strength = 66f, Pull = 3.1f, Near = 1.7f, Damage = 3.5f, Every = .9f, Most = 4.2f }); }
        bool Holds { get { var t = T; return t != null && (t.Grip != null && t.Grip.By == Me || !t.Owned && Vector3.Dot(PitNav.Flat(t.Velocity), PitNav.Flat(Me.Pos - t.Feet).normalized) > 1.2f); } }
        protected override IEnumerator Life()
        {
            if (bald) { bald = false; hat = Hat * .75f; Hold(PitMood.Open, false); yield return Do("taunt"); } hangs = false; // twelve pockets, there is always another hat
            yield return Approach(7f, 5f, 2.8f); yield return Approach(4.1f, 4f, 2.1f); // it hurries when you do not look at the hat
            yield return Claim(true, 4.2f, 2.4f); if (!Turn) yield break;
            if (Far < 2.7f) yield return Strike("whip"); else { yield return Tell("tell_reach"); yield return Do("do_reach", .9f, T != null ? T.Chest : Me.Aim); if (Holds) { hangs = true; Me.Act("drag", 1f, true); for (float t = 0f; t < 4f && Holds; t += Dt) { if (T != null) Me.Face(T.Feet); if (Far < 2f && t > .5f) break; yield return null; } Me.Rest(); if (Far < 2.8f) yield return Strike("whip"); hangs = false; } }
            Free(); yield return Rest(Rnd(.7f, 1.2f));
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return 0f; if (bald) return amount * Naked; if (!OnWeak(at, "hat", .42f)) return amount * Coats; hat -= amount; if (hat <= 0f && amount * .6f < Me.Hp) { bald = true; Me.Rethink(Panic()); } return amount * .6f;
        }
        IEnumerator Panic()
        {
            Hold(PitMood.Open, true); Hold(PitMood.Stunned, true); yield return .15f; Hold(PitMood.Stunned, false); Me.Act("panic", 1f, true); float until = Fright; int n = Pick(97); while (until > 0f) { Vector3 at; if (!Run.Floor.Nav.Spot(Me.Pos, 2.5f, 6f, n++, out at, true)) at = Me.Pos + Me.Front; for (float t = 0f; t < 1.1f && until > 0f && PitNav.Flat(at - Me.Pos).magnitude > .6f; t += Dt) { until -= Dt; Me.Walk(at, 2.3f); yield return null; } until -= .05f; yield return null; } Me.Rest();
        }
        internal override void Heard(int word, PitBody from) { if (word == PitRun.WordGripBroken && hangs) { hangs = false; Me.Stun(1.2f); } }
        internal override void Stopped(PitBody by) { Free(); Me.Rethink(Tangled()); }
        bool off; internal override void Frame(float dt) { bool now = Me.Is(PitMood.Open); if (now != off) { off = now; Me.Rig.Hide("hat", off); } } // every machine: Open is the time without a hat
        IEnumerator Tangled() { Me.Rest(); yield return Reel(1.1f); } // the sleeves are knotted round the umbrella
        internal override void Began(string clip) { if (clip != "panic") return; Say("_hatoff"); if (Run.Quiet) return; var at = Me.Pos + Vector3.up * Me.Tall; Fx.Burst(PitBit.Disc, at, 1, 5f, .5f, 1.4f, new Color(.12f, .1f, .16f), 5f, Vector3.up * 5f); Fx.Hit(at, .9f, Gold); }
        void Say(string what) { Run.Sound.Play(Me.Kind + what, Me.Middle, 1f, Me.Rig.Root); }
    }
}
#endif
