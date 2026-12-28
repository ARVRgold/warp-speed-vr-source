#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>RINGMASTER: a planet in a tail coat. The question: what protects him? The answer: his three rings, and he throws them. Float through a ring and it flies back at him; when all are out he is naked.</summary>
    internal sealed class RingMaster : StarBrain
    {
        const int WordHoop = 50; const float Wide = 1.75f, Tube = .5f; sealed class Hoop { public Vector3 At, V, Way; public float Age, Turn; public bool Back, Done; public PitRig Rig; public int Had, Passed; }
        readonly List<Hoop> hoops = new List<Hoop>(); int outNow, turns; static readonly string[] Bone = { "", "ring1", "ring2", "ring3" }; internal static int Through; readonly PitBlow lash = new PitBlow { Damage = 13f, Push = 6f, Pain = PitPain.Cut, Sound = "hit" }; Vector3 post; internal override float Shy { get { return 6f; } } internal override bool Worth { get { return true; } }
        internal bool Naked { get { return outNow >= 3 && Me.Is(PitMood.Open); } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Rooted = true; Fireproof = true; Stagger = 0f; Me.Heft = 40f; Me.TurnRate = 110f; Guts = PitBit.Star; GutsInk = StarShots.Gold; GutsCount = 30; post = Me.Pos; for (int i = 1; i <= 3; i++) { string clip = "throw" + i; int n = i; On(clip, "throw", () => Hurl(n)); } On("whip", "strike", Lash); On("jump", "jump", () => { Me.Say("_do"); Shoot(StarShots.MoonBall, "mouth", Me.Aim, 3, 46f); }); }
        /// <summary>Every machine throws its own ring from the same aim; whoever it touches is hurt where they are at home, whoever goes through the middle tells the host.</summary>
        void Hurl(int n)
        {
            Me.Say("_do"); Me.Rig.Hide(Bone[n]); outNow = Mathf.Max(outNow, n); var from = Me.Rig.Point("handR"); var way = (Me.Aim - from).normalized; var h = new Hoop { At = from + way, V = way * 6.2f, Way = way }; if (!Run.Quiet) { var m = Run.Prop("ringshot"); if (m != null) { h.Rig = new PitRig(m, Run.Stage, "Ring"); h.Rig.Light = Color.white; } } hoops.Add(h);
        }
        void Lash() { Me.Say("_do"); var a = Me.Rig.Point("handR"); var b = Me.Aim + (Me.Aim - a).normalized * 1.5f; b = a + Vector3.ClampMagnitude(b - a, 32f); /* as long as his tent is wide: nobody floats too far away for it */ swept = 0; Sweep(a, b, .4f, lash); if (!Run.Quiet) { for (int i = 0; i < 3; i++) Fx.Line(a, b, .16f - .04f * i, .16f + .08f * i, i == 0 ? Color.white : StarShots.Gold); Fx.Burst(PitBit.Star, b, 12, 4f, .14f, .7f, StarShots.Gold, 0f); Run.Sound.Play("coatcheck_do_whip", b, 1f); } }
        void Back() { outNow = 0; for (int i = 1; i <= 3; i++) Me.Rig.Hide(Bone[i], false); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turns++; int k = turns % 3; yield return Drift(Rnd(.7f, 1.3f)); if (T == null) yield break;
            if (k == 0 && Me.Share < .85f) { yield return Windup("jump", "jump", 1.1f, true, "mouth", 7f); yield return Still(.4f); Me.Rest(); yield return Drift(.6f); if (T == null) yield break; } yield return Windup("whip", "strike", 1.1f, true, "handR", Mathf.Max(6f, Vector3.Distance(T.Chest, Me.Pos) / .4f)); yield return Still(.3f); Me.Rest(); yield return Drift(.6f);
            for (int n = 1; n <= 3; n++) { yield return Windup("throw" + n, "throw", n == 1 ? 1.2f : .85f, false, "handR", 6.2f); yield return Still(.35f); yield return Drift(Me.Share < .4f ? .25f : .6f); }
            Me.Rest(); if (Me.Model.Has("naked")) Me.Act("naked", 1f, true); Hold(PitMood.Open, true); Run.Script?.Tell("naked", 1, Me.Id); yield return Still(5.6f); Hold(PitMood.Open, false); Run.Script?.Tell("naked", 0, Me.Id); yield return Do("call"); Me.Rest();
        }
        IEnumerator Drift(float seconds) { float a = Me.Age * 21f; for (float t = 0f; t < seconds; t += Dt) { a += 16f * Dt; var to = post + new Vector3(Mathf.Cos(a * Mathf.Deg2Rad) * 4f, Mathf.Sin(a * Mathf.Deg2Rad * 2f) * 1.6f, Mathf.Sin(a * Mathf.Deg2Rad) * 4f); Slide(to, 2.2f); if (T != null) Me.Face(T.Feet); yield return null; } }
        void Slide(Vector3 to, float fast) { Me.Pos = Vector3.MoveTowards(Me.Pos, to, Mathf.Min(fast, Vector3.Distance(to, Me.Pos)) * Dt); }
        internal override void Began(string clip) { if (clip == "call") Back(); if (clip == "whip") { Me.Say("_tell"); locked = !locked && Me.Age - whipAt < 3f; whipAt = Me.Age; } }
        internal override void Heard(int word, PitBody from) { if (word != WordHoop) return; Through++; Run.Script?.Tell("hoop", from == null ? -1 : from.Index, Me.Id, Me.Pos); Me.Wound(130f, Me.Middle, Vector3.zero, PitPain.Bash, from == null ? -1 : from.Index, 0f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.9f : .55f; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) { Drop(); return; } base.Frame(dt); Lean = 0f; for (int i = hoops.Count - 1; i >= 0; i--)
            {
                var h = hoops[i]; h.Age += dt; h.Turn += dt * 200f; if (h.Back) { var to = Me.Middle - h.At; h.V = Vector3.RotateTowards(h.V, to.normalized * 13f, 6f * dt, 40f * dt); if (to.magnitude < 2f) { if (!Run.Quiet) { Fx.Pop(PitBit.Star, h.At, 1f, 4f, .25f, StarShots.Gold); Fx.Burst(PitBit.Star, h.At, 16, 6f, .2f, .7f, StarShots.Gold, 0f); Run.Sound.Play("weak_ping", h.At, 1f); } End(i); continue; } }
                var before = h.At; h.At += h.V * dt; if (h.Rig != null) { h.Rig.Root.SetPositionAndRotation(h.At, Quaternion.LookRotation(h.Way) * Quaternion.Euler(0f, 0f, h.Turn)); h.Rig.Glow = h.Back ? 1.8f : 1.2f; h.Rig.Tint = h.Back ? StarShots.Gold : Color.white; h.Rig.Step(dt); }
                if (!h.Back) foreach (var b in Run.Bodies)
                    {
                        if (!b.Owned || !b.Standing || (h.Had & 1 << b.Index) != 0) continue; var c = b.Chest; float was = Vector3.Dot(before - c, h.Way), now = Vector3.Dot(h.At - c, h.Way); if (was > .1f || now < -.1f) continue; h.Had |= 1 << b.Index; float off = Vector3.ProjectOnPlane(c - h.At, h.Way).magnitude; if (Mathf.Abs(off - Wide) < Tube + .05f) { b.Hurt(14f, h.At, PitPain.Bash, h.Way * 5f); if (!Run.Quiet) Fx.Hit(c, .7f, StarShots.Gold); } else if (off < Wide) { Run.Dodged(b); h.Back = true; if (b is PitSelf) { PitSelf.Buzz(0, .8f, .12f); PitSelf.Buzz(1, .8f, .12f); } if (!Run.Quiet) { Fx.Pop(PitBit.Ring, h.At, 1.5f, 5f, .4f, StarShots.Gold); Run.Sound.Play("weak_ping", h.At, 1f); } if (Run.Host) Heard(WordHoop, b); else Run.Net?.Word(Me, WordHoop); break; } else Run.Dodged(b);
                    }
                if (h.Age > 6.5f || !Run.Quiet && !h.Back && h.Age > .6f && !Run.Floor.Near(Me.Room, h.At, 3f)) End(i);
            }
            if (Run.Quiet) return; if (Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("face"), 1f, dt);
            // The whip shows its way: a thin line that goes along with you, then stays (red) for a moment, then it cracks there.
            if (Doing("whip") && Me.Rig.ActionTime < .84f && T != null) { var a = Me.Rig.Point("handR"); var to = locked ? Me.Aim : T.Chest; Fx.Line(a, to + (to - a).normalized * 2f, locked ? .12f : .05f, .05f, Fade(locked ? StarShots.Hot : StarShots.Gold, locked ? .95f : .6f)); }
        }
        bool locked; float whipAt = -9f; void End(int i) { hoops[i].Rig?.Dispose(); hoops.RemoveAt(i); } void Drop() { for (int i = hoops.Count - 1; i >= 0; i--) End(i); } internal override void Gone() { Drop(); }
        /// <summary>For the test players, and for the arrows: is a ring coming at this body, and where is its middle?</summary>
        internal bool Coming(PitBody b, out Vector3 middle) { middle = Vector3.zero; foreach (var h in hoops) { if (h.Back) continue; var d = b.Chest - h.At; float along = Vector3.Dot(d, h.Way); if (along < 0f || along > 9f) continue; middle = h.At + h.Way * along; return true; } return false; }
        internal override bool Tumbles { get { return false; } }
    }

    /// <summary>SUPER NOVA, first body: a diva who is a star. The question: when is she not looking? The answer: she admires herself; then her crown is soft. Her song goes round the hall as a ring: up or down. A spotlight wanders after you and burns.</summary>
    internal sealed class SuperNova : StarBrain
    {
        sealed class Wave { public Vector3 At; public float R, High; public int Had; } readonly List<Wave> waves = new List<Wave>(); int turns; Vector3 post, spot; float spotFor, burnt; internal override float Shy { get { return 8f; } } internal override bool Worth { get { return true; } } internal bool Finished { get { return done; } } bool done; const float Fast = 9f;
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 60f; Me.TurnRate = 120f; Guts = PitBit.Star; GutsInk = StarShots.Orange; post = Me.Pos; On("sing", "shock", Sing); On("flare", "fire", () => { Me.Say("_do"); Shoot(StarShots.Flare, "handR", Me.Aim, Me.Share < .5f ? 5 : 3, Me.Share < .5f ? 60f : 34f); }); }
        protected override IEnumerator Enter() { yield break; }
        internal override void Drive(float dt) { var to = post + new Vector3(Mathf.Sin(Me.Age * .23f) * 3f, Mathf.Sin(Me.Age * .5f) * .7f, Mathf.Cos(Me.Age * .19f) * 2f); Me.Pos = Vector3.MoveTowards(Me.Pos, to, 1.6f * dt); }
        void Sing() { waves.Add(new Wave { At = Me.Rig.Point("mouth"), High = Me.Aim.y }); if (!Run.Quiet) Run.Sound.Play("nova_sing", Me.Pos, 1f); }
        protected override IEnumerator Life()
        {
            if (T == null || done) { yield return .3f; yield break; } turns++; yield return Rest(Rnd(.5f, .9f)); if (T == null) yield break; int k = turns % 4;
            if (k == 1 || k == 3) { for (int i = 0; i < (Me.Share < .62f ? 3 : 2) && T != null; i++) { yield return Windup("sing", "shock", i == 0 ? 1.4f : .9f, false, "mouth"); yield return Still(.45f); } Me.Rest(); }
            else if (k == 2) { for (int i = 0; i < (Me.Share < .5f ? 3 : 2) && T != null; i++) { yield return Windup("flare", "fire", 1.1f, true, "handR", 8f); yield return Still(.35f); } Me.Rest(); }
            else { Me.Act("point", 1f, true, T.Chest); Run.Script?.Tell("spot", Me.Id, Me.Target, T.Chest, "6"); yield return Rest(2.2f); yield return Windup("flare", "fire", 1f, true, "handR", 8f); yield return Still(.4f); Me.Rest(); }
            Hold(PitMood.Open, true); Me.Act("vain", 1f, true); Run.Script?.Tell("vain", Me.Id); for (float t = 0f; t < 3.4f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Hold(PitMood.Open, false); Me.Rest();
        }
        internal void Spot(Vector3 at, float seconds) { spot = at; spotFor = seconds; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool crown = shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; return Me.Is(PitMood.Open) ? crown ? 1.5f : 1.1f : crown ? .8f : .5f; }
        /// <summary>She does not fall, she swells: the story takes over.</summary>
        internal override bool LastStand(int by) { Me.Hp = 1f; if (!done) { done = true; Hold(PitMood.Hot, false); Hold(PitMood.Safe, true); Me.Rethink(Swell()); } return true; }
        IEnumerator Swell() { Me.Act("swell", 1f, true); Me.Say("_spawn"); while (true) yield return null; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; base.Frame(dt); for (int i = waves.Count - 1; i >= 0; i--)
            {
                var w = waves[i]; float was = w.R; w.R += Fast * dt; if (w.R > 40f) { waves.RemoveAt(i); continue; } float y = Mathf.Lerp(w.At.y, w.High, Mathf.Clamp01(w.R / 9f)); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (w.Had & 1 << b.Index) != 0) continue; float far = PitNav.Flat(b.Chest - w.At).magnitude; if (far < was || far > w.R) continue; w.Had |= 1 << b.Index; if (Mathf.Abs(b.Chest.y - y) < .75f) b.Hurt(far < 7f ? 7f : 13f /* close by there is no time to get out of it */, w.At, PitPain.Noise, PitNav.Flat(b.Chest - w.At).normalized * 5f); else Run.Dodged(b); }
                if (Run.Quiet) continue; int n = Mathf.Clamp((int)(w.R * 4f), 16, 72); var ink = Fade(StarShots.Hot, .85f * Mathf.Clamp01((40f - w.R) / 10f)); for (int k = 0; k < n; k++) { float a = k * 6.2831853f / n, c = (k + 1) * 6.2831853f / n; Vector3 p = new Vector3(w.At.x + Mathf.Cos(a) * w.R, y, w.At.z + Mathf.Sin(a) * w.R), q = new Vector3(w.At.x + Mathf.Cos(c) * w.R, y, w.At.z + Mathf.Sin(c) * w.R); Fx.Line(p, q, .34f, .035f, ink); if (k % 3 == 0) Fx.Line(p + Vector3.up * .3f, q + Vector3.up * .3f, .1f, .035f, StarShots.Gold); }
            }
            if (spotFor > 0f)
            {
                spotFor -= dt; var t = T; if (t != null) spot = Vector3.MoveTowards(spot, t.Chest, 2.1f * dt); burnt -= dt; bool hot = spotFor < 4.8f; var from = Me.Rig.Point("crown") + Vector3.up * 9f; if (hot && burnt < 0f) foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Cross(b.Chest - from, (spot - from).normalized).magnitude < 1.05f) { burnt = .5f; b.Hurt(4f, spot, PitPain.Fire, Vector3.zero); }
                if (!Run.Quiet) { var way = (spot - from).normalized; var end = spot + way * 9f; Fx.Line(from, end, hot ? 1.5f : .5f, .05f, Fade(hot ? StarShots.Hot : StarShots.Gold, hot ? .32f : .22f)); Fx.Pop(PitBit.Ring, spot, hot ? 1.1f : .6f, hot ? 1.15f : .65f, .06f, hot ? StarShots.Hot : StarShots.Gold); }
            }
            if (!Run.Quiet && Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("crown"), 1.1f, dt);
        }
        /// <summary>For test players: her ring is about to pass at my height; which way is shorter? 0: nothing.</summary>
        internal int Escape(PitBody b) { foreach (var w in waves) { float far = PitNav.Flat(b.Chest - w.At).magnitude - w.R; if (far < 0f || far > 9f) continue; float y = Mathf.Lerp(w.At.y, w.High, Mathf.Clamp01((w.R + far) / 9f)), d = b.Chest.y - y; if (Mathf.Abs(d) < 1.05f) return d > 0f ? 1 : -1; } return 0; } internal bool Burns(PitBody b) { return spotFor > 0f && spotFor < 5.6f && Vector3.Distance(spot, b.Chest) < 1.9f; } internal Vector3 Spot_ { get { return spot; } }
        internal override bool Tumbles { get { return false; } }
    }

    /// <summary>SUPER NOVA, second body: a red giant that fills half the dome and wants everything. The question: how does one fight a sun? The answer: hold on, and feed her: moons.</summary>
    internal sealed class RedGiant : StarBrain, IPull, IGulp
    {
        internal const int Need = 4; internal int Eaten; float streak, eatenAt; int turns; bool burst; readonly PitBlow hand = new PitBlow { Damage = 16f, Push = 7f, Pain = PitPain.Fire, Stoppable = false, Sound = "thump" }; internal override float Shy { get { return 14f; } } internal override bool Worth { get { return Me.Is(PitMood.Open); } } internal bool Bursts { get { return burst; } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 999f; Me.TurnRate = 14f; Guts = PitBit.Star; GutsInk = StarShots.Hot; GutsCount = 60; Linger = 0f; home = Me.Pos; Me.Scale = .7f; side = Me.Rig.Root.InverseTransformPoint(Me.Rig.Point("handR")).x < 0f ? -1f : 1f; }
        internal override float Blend { get { return .22f; } } /// <summary>Moons eaten, known on every machine: each makes her bigger.</summary>
        internal int Fed; Vector3 home; float side = 1f, lift, high; internal bool Sweeps { get { return Doing("sweep") && Me.Rig.ActionTime < 1.42f; } } const float Under_ = 5.7f;
        /// <summary>Where the back of her hand is while it goes across, 0 to 1: from beside her ear in a wide bow into the hall (the clip itself: 17 m to the side, 25 in front, 13 to the other side, times her size).</summary>
        Vector3 Palm(float s) { var at = Me.Pos + Quaternion.Euler(0f, Me.Yaw, 0f) * new Vector3(side * Mathf.Lerp(17f, -13.5f, s), 0f, Mathf.Lerp(18f, 21f, s) + 7f * Mathf.Sin(Mathf.PI * s) + 1f) * Me.Scale; at.y = high; return at; }
        protected override IEnumerator Enter() { yield break; } internal override void Drive(float dt) { }
        float pulling; internal bool Sucks { get { return pulling > .9f && !Me.Dead; } }
        public Vector3 Pull(Vector3 at) { if (!Sucks) return Vector3.zero; var d = Me.Rig.Point("mouth") - at; float far = d.magnitude; return far < 1f || far > 70f ? Vector3.zero : d / far * Mathf.Lerp(3.1f, 2.1f, far / 45f); }
        public bool Gulps(Vector3 at) { return !burst && (Eaten == 0 || Me.Age - eatenAt > 3f) /* one at a time */ && Vector3.Distance(at, Me.Rig.Point("mouth")) < 4.2f * Me.Scale; }
        public void Gulp(PitFoe what)
        {
            if (burst) return; Eaten++; eatenAt = Me.Age; Run.Script?.Tell("eaten", Eaten, Need, Me.Rig.Point("mouth")); Me.Wound(Me.Most * .21f, Me.Rig.Point("mouth"), Vector3.zero, PitPain.Bash, what.LastBy, 0f); lift = 0f; if (Eaten >= Need) { burst = true; Me.Rethink(End()); } else Me.Rethink(Sick());
        }
        IEnumerator Sick() { Hold(PitMood.Hot, false); Me.Act("swallow", 1.3f, true); yield return Still(.8f); Hold(PitMood.Open, true); Me.Act("sick", 1f, true); yield return Still(3.4f); Hold(PitMood.Open, false); Me.Rest(); }
        IEnumerator End() { Hold(PitMood.Safe, true); Me.Act("sick", 1f, true); yield return Still(1.6f); Me.Act("burst", 1f, true); while (true) yield return null; }
        protected override IEnumerator Life()
        {
            if (T == null || burst) { yield return .3f; yield break; } turns++; yield return Still(turns == 1 ? 1.2f : .8f); if (T == null) yield break;
            if (turns % 3 == 2) { Me.Say("_do"); Me.Aim = T.Chest; float at = EventAt("sweep", "strike", 1.3f), want = Mathf.Max(1.3f, 1.6f * Run.Level.Tell); Hold(PitMood.Hot, true); float to = Mathf.Clamp(T.Chest.y, home.y - 11.5f, home.y + 1f); /* all of her rises or sinks until the hand is as high as you are */ lift = to - (home.y - Under_ * Me.Scale); Run.Script?.Tell("sweeps", Me.Id, 0, new Vector3(0f, to, 0f)); Me.Act("sweep", at / want, true, T.Chest); yield return Still(want + .75f); lift = 0f; Hold(PitMood.Hot, false); Me.Rest(); yield return Still(.8f); yield break; }
            Me.Say("_tell"); Run.Script?.Tell("sucks", Me.Id, 1); yield return Still(1.2f); Me.Act("pull", 1f, true, T.Chest); Hold(PitMood.Hot, true); yield return Still(6.2f); if (T != null) Run.Script?.Tell("spit", Me.Id, Me.Share < .55f ? 6 : 5, T.Chest); yield return Still(Out_ + .5f); Hold(PitMood.Hot, false); Me.Rest(); yield return Still(1.2f);
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? .55f : .16f; }
        /// <summary>Bullets help a little, but only moons finish her.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (by < 0 || Me.Age - eatenAt < .001f) return Mathf.Min(amount, Mathf.Max(0f, Me.Hp - 1f)); return Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Mathf.Max(.02f, 1f - (Eaten + 1) * .24f) * Me.Most)); }
        internal override bool LastStand(int by) { Me.Hp = 1f; if (!burst) { burst = true; Me.Rethink(End()); } return true; } internal void Ease() { Gulp(Me); }
        const float Out_ = 1.1f; float spitIn; int spits; Vector3 spitAt;
        /// <summary>What goes in comes out: burning crumbs that fly after you, however far away you hang. Every machine fires them from the same word.</summary>
        internal void Spit(int n, Vector3 at) { spits = n; spitAt = at; spitIn = Out_; if (!Run.Quiet) Run.Sound.Play("glint_red", Run.Eye + (Me.Rig.Point("mouth") - Run.Eye).normalized * 6f, .8f); }
        void Spits(float dt)
        {
            var mouth = Me.Rig.Point("mouth"); if (!Run.Quiet) { float k = 1f - spitIn / Out_; Fx.Pop(PitBit.Ring, mouth, 9f * (1f - k) + 2f, 9f * (1f - k) + 1.6f, .06f, Fade(StarShots.Hot, .4f + .6f * k)); Fx.Pop(PitBit.Star, mouth, 1f + 4f * k, 1f + 4f * k, .05f, StarShots.Gold); } if ((spitIn -= dt) > 0f) return;
            Me.Say("_do"); var way = Quaternion.LookRotation((spitAt - mouth).normalized); for (int i = 0; i < spits; i++) { float a = (i - (spits - 1) * .5f) * 15f; Run.Shots.Fire(StarShots.Crumb, mouth + way * Vector3.forward * 2f, way * Quaternion.Euler(i % 2 == 0 ? 0f : -7f, a, 0f) * Vector3.forward * StarShots.Crumb.Speed, Me, Me.Target); }
        }
        internal void Aimed(Vector3 at) { high = at.y; swept = 0; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; base.Frame(dt); pulling = Doing("pull") ? pulling + dt : 0f; /* the clip runs in a circle, its own clock starts over each time */ var mouth = Me.Rig.Point("mouth"); Me.Scale = Mathf.MoveTowards(Me.Scale, 1.3f + .07f * Fed, dt * .4f); if (Run.Host && !burst) Me.Pos.y = Mathf.MoveTowards(Me.Pos.y, home.y + lift, 7f * dt); if (Doing("sweep")) Across(dt); if (spitIn > 0f && !burst) Spits(dt);
            if (Sucks && (hurt -= dt) < 0f) foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, mouth) < 4.6f * Me.Scale) { hurt = 1f; b.Hurt(18f, mouth, PitPain.Fire, Vector3.zero); Run.Script?.Request("spat", b.Index, b.Chest, "", b); }
            if (Run.Quiet) return; if (Sucks && (streak -= dt) < 0f) { streak = .02f; for (int i = 0; i < 2; i++) { var at = Run.Eye + Run.Fx.Sphere() * Run.Fx.R(3f, 10f); Fx.Line(at, at + (mouth - at).normalized * 1.6f, .03f, .3f, Fade(StarShots.Orange, .5f)); } }
        }
        /// <summary>Drawn while she winds up: the hand itself passes behind most people's eyes, so a red band as tall as the danger stands between her and them. Above it or below it is safe; the arrows run the way the hand will come.</summary>
        internal void Warn(PitFx fx)
        {
            if (!Sweeps || Me.Dead) return; const int n = 14; float beat = .5f + .5f * Mathf.Sin(Me.Age * 16f), come = Mathf.Clamp01(Me.Rig.ActionTime / .3f); var her = new Vector3(Me.Pos.x, high, Me.Pos.z); Vector3 tall = Vector3.up * 1.5f, rim = Vector3.up * .16f;
            for (int i = 0; i < n; i++) { Vector3 a = Vector3.Lerp(her, Palm(i / (float)n), .62f), b = Vector3.Lerp(her, Palm((i + 1f) / n), .62f); fx.Fill(a - tall, a + tall, b + tall, b - tall, Fade(StarShots.Hot, (.26f + .14f * beat) * come)); for (int k = -1; k <= 1; k += 2) { var c = tall * k; fx.Fill(a + c - rim, a + c + rim, b + c + rim, b + c - rim, Fade(StarShots.Hot, .95f * come)); } }
            for (int i = 0; i < 6; i++) { float s = Mathf.Repeat(Me.Age * .5f + i / 6f, 1f); Vector3 a = Vector3.Lerp(her, Palm(s), .61f), go = (Vector3.Lerp(her, Palm(s + .02f), .61f) - a).normalized * .95f, up = Vector3.up * 1.05f; fx.Quad(a - up - go, a - up + go, a + up + go, a + up - go, PitBit.Chevron, Fade(new Color(1f, .93f, .75f), Mathf.Sin(s * Mathf.PI) * come)); }
        }
        /// <summary>The back of a hand as long as a bus: whoever is as high as the red line and near where it passes gets it; a body length up or down is enough.</summary>
        void Across(float dt)
        {
            float t = Me.Rig.ActionTime; if (t < .98f) { whoosh = false; return; } if (t > 1.42f) return; float s = Mathf.Pow((t - .98f) / .44f, 2f); var palm = Palm(s);
            foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (swept & 1 << b.Index) != 0 || PitNav.Flat(b.Chest - palm).magnitude > 4.2f * Me.Scale) continue; swept |= 1 << b.Index; if (Mathf.Abs(b.Chest.y - high) < 1.5f) Land(hand, b, palm); else Run.Dodged(b); }
            if (Run.Quiet) return; if (!whoosh) { whoosh = true; Run.Sound.Play("comet_dash", Vector3.Lerp(Run.Eye, Palm(.5f), .5f), 1f); } Fx.Burst(PitBit.Star, palm, 3, 4f, .5f, .8f, StarShots.Hot, 0f);
        }
        bool whoosh; float hurt; internal override bool Tumbles { get { return false; } }
    }

    /// <summary>SUPER NOVA, third body: 60 cm of rage. The question: how does one catch that? The answer: wait; she comes to you, kicks, squeaks at you for a moment, and then two hands are quicker.</summary>
    internal sealed class WhiteDwarf : StarBrain
    {
        internal const int WordCaught = 60; internal static Action<int> Caught; internal bool Held; int missed; float squeak; internal override float Shy { get { return .3f; } } internal override bool Worth { get { return Near_; } } internal bool Near_ { get { return Doing("squeak") || Doing("dodge") && missed > 2; } } readonly PitBlow nip = new PitBlow { Damage = 7f, Push = 1f, Pain = PitPain.Bash, Stoppable = false, Sound = "hit" };
        internal override void Setup() { Me.Flying = Me.Keel = true; Rooted = true; Fireproof = true; Drives = false; Stagger = 0f; Me.TurnRate = 900f; Me.Heft = .3f; Me.Hp = Me.Most = 1e5f; Guts = PitBit.Star; GutsInk = Color.white; } protected override IEnumerator Enter() { yield break; }
        protected override IEnumerator Life()
        {
            if (T == null || Held) { yield return .2f; yield break; } var room = Run.Floor.Rooms[Me.Room].Boxes[0]; Me.Act("run", 1.4f, true); for (int i = 0; i < (missed > 1 ? 1 : 2) && T != null; i++) { var at = T.Chest + Quaternion.Euler(0f, Rnd(-80f, 80f), 0f) * PitNav.Flat(T.Look).normalized * Rnd(3f, 5f) + Vector3.up * Rnd(-.8f, 1.6f); for (float t = 0f; t < .9f && Vector3.Distance(at, Me.Pos) > .3f; t += Dt) { Me.Pos = Vector3.MoveTowards(Me.Pos, at, 7f * Dt); Me.Face(at); yield return null; } }
            // Straight at you, a kick, and then she has to tell you what she thinks of you, at arm's length and at the height of your chest.
            for (float t = 0f; t < 1.4f && T != null && Vector3.Distance(Front_, Me.Pos) > .15f; t += Dt) { Me.Pos = Vector3.MoveTowards(Me.Pos, Front_, 6f * Dt); Me.Face(T.Feet); yield return null; } if (T == null) yield break; Run.Script?.Tell("nip", Me.Id, Me.Target); Me.Act("squeak", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "dwarf_squeak"); for (float t = 0f; t < 2.1f + .5f * missed && T != null; t += Dt) { Me.Pos = Vector3.Lerp(Me.Pos, Front_, 1f - Mathf.Exp(-4f * Dt)); Me.Face(T.Feet); yield return null; } missed++; yield return Do("dodge", 1.4f);
        }
        Vector3 Front_ { get { var t = T; return t.Chest + PitNav.Flat(t.Look).normalized * .62f + Vector3.down * .05f; } }
        internal void Nip(int who) { if (who >= 0 && who < Run.Bodies.Count && Run.Bodies[who].Owned) Land(nip, Run.Bodies[who], Me.Pos); }
        internal override void Heard(int word, PitBody from) { if (word == WordCaught && !Held && from != null) { Held = true; Me.Rethink(In()); Caught?.Invoke(from.Index); } } IEnumerator In() { Me.Act("caught", 1f, true); while (true) yield return null; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && !Held && Run.Host && Me.Age - squeak > .5f) { squeak = Me.Age; Run.Script?.Tell("sound", 80, 0, Me.Pos, "dwarf_squeak"); } return 0f; }
        /// <summary>She hands it over: the orb leaves her belly.</summary>
        internal void Give() { Me.Act("give", 1f, true); } bool given;
        float told; internal override void Frame(float dt)
        {
            if (Me.Dead) return; base.Frame(dt); if (!given && Doing("give") && Me.Rig.ActionTime > 1.13f) { given = true; Me.Rig.Hide("echo"); Fx.Pop(PitBit.Star, Me.Middle, .3f, 1.6f, .3f, StarShots.Gold); } told -= dt; if (!Held && told < 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; bool got = false; if (you != null) for (int h = 0; h < 2; h++) got |= you.Hands[h].Grip > .5f && Vector3.Distance(you.Hands[h].At, Me.Middle) < .36f; else got = Doing("squeak") && Vector3.Distance(b.Chest, Me.Pos) < 1.2f && Me.Rig.ActionTime > .7f; if (!got) continue; told = 1f; PitSelf.Buzz(0, 1f, .2f); PitSelf.Buzz(1, 1f, .2f); if (Run.Host) Heard(WordCaught, b); else Run.Net?.Word(Me, WordCaught); return; }
            if (!Run.Quiet && Near_) Beacon(Me.Middle, .35f, dt);
        }
    }
}
#endif
