#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// The five of the round table; each has one trick and a red crest. a THE GOOD throws his halo and it comes back; b THE GLAD laughs a ring one jumps; c THE TINY steps out from behind armor that falls forward;
    /// d THE LATE strikes when everybody has stopped waiting; e SIR PLUS throws what is left over. Seated they turn with the record until it throws them.
    /// </summary>
    internal sealed class Knight : RealmBrain
    {
        readonly char which; int seat = -1; Vector3 to, from; bool flies; float air; internal Knight(char which) { this.which = which; } internal bool Seated { get { return seat >= 0; } } internal override bool Worth { get { return base.Worth && !Seated; } } internal override float Shy { get { return 4f; } }
        internal override void Setup()
        {
            Stagger = .55f; Guts = PitBit.Star; GutsInk = RealmShots.Silver; if (Me.Variant >= 1 && Me.Variant <= 5) { seat = Me.Variant; Drives = Rooted = true; Me.Flying = true; } switch (which)
            {
                case 'a': On("do_trick", RealmShots.Halo, "trick"); break; case 'e': On("do_trick", RealmShots.Spare, "trick"); break;
                case 'b': On("do_trick", "shock", () => { Run.Hazards.Ring(Me.Pos, 7.5f, 13f, 10f, 4f, RealmShots.Gold, PitPain.Noise); if (!Run.Quiet) Fx.Burst(PitBit.Note, Me.Rig.Point("mouth"), 8, 4f, .22f, .9f, RealmShots.Gold, -.5f); }); break;
                case 'c': On("do_trick", "strike", () => Run.Hazards.Blast(Me.Pos + Me.Front * 1.9f, 2.1f, .02f, 16f, 6f, RealmShots.Silver, PitPain.Bash, false, null, "thump")); break; case 'd': On("do_trick", new PitBlow { Damage = 17f, Reach = 2.7f, Arc = 60f, Push = 6f, Sound = "axe_hit" }); break;
            }
        }
        /// <summary>On every machine: the circle on the floor fills where he will come down.</summary>
        internal override void Began(string clip) { if (clip == "flung") { seat = -1; Run.Hazards.Blast(Me.Aim, 1.7f, .95f, 13f, 6f, RealmShots.Silver, PitPain.Bash, true, null, "thump"); if (!Run.Quiet) Run.Sound.Play("cleaver_swing_hard", Me.Middle, 1f); } }
        /// <summary>Host: the table lets go of him.</summary>
        internal void Throw(Vector3 at) { int n = Run.Floor.Nav.Nearest(at, 5f); to = n >= 0 ? Run.Floor.Nav.Place(n) : Run.OnFloor(at + Vector3.up); from = Me.Pos; flies = true; air = 0f; seat = -1; Me.Rethink(Lands()); Me.Act("flung", 1f, true, to); }
        IEnumerator Lands() { while (flies) yield return null; Me.Rest(); yield return Do("stagger"); }
        internal override void Drive(float dt)
        {
            if (Rides) { base.Drive(dt); return; } if (seat >= 0) { Vector3 at; if (RoundTable.Seat(Run, seat, out at)) Me.Pos = at; var d = RoundTable.Middle_ - Me.Pos; Me.FaceNow(Mathf.Atan2(-d.x, -d.z) * Mathf.Rad2Deg); return; }
            if (!flies) { Drives = Rooted = false; Me.Flying = false; return; } air += dt; float k = Mathf.Clamp01(air / .95f); Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (10f * k * (1f - k)); Me.FaceNow(Me.Yaw + 540f * dt); if (k >= 1f) { flies = false; Drives = Rooted = false; Me.Flying = false; }
        }
        protected override IEnumerator Enter() { if (Seated) yield break; if (Me.Model.Has("spawn")) yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (Seated) { Loop("sit"); yield return .15f; yield break; } if (T == null) { yield return .3f; yield break; } bool near = which == 'c' || which == 'd'; if (near) { yield return Approach(5f, 2.5f, 1.2f); if (Far > 3.4f) yield return Hops(); } else if (Far > 9f || !SeesT) yield return Approach(which == 'b' ? 5.5f : 8f, 3.5f, 1.1f); else yield return Circle(which == 'b' ? 5f : 6.5f, Rnd(.6f, 1.3f));
            yield return Claim(near, 4.5f, 2.6f); if (!Turn) { Free(); yield break; } if (near) yield return Approach(2.3f, 1.4f, 1.35f); yield return Tell("tell_trick", true, true, "trick"); yield return Do("do_trick", 1f, T == null ? Me.Aim : which == 'a' || which == 'e' ? Ahead(9.5f, .5f) : T.Chest); Free(); if (which == 'c') yield return Lies("stagger", 1.5f); yield return Rest(Rnd(.5f, 1.1f));
        }
        /// <summary>Armor is heavy, but it jumps: from five meters away to right in front of you.</summary>
        IEnumerator Hops() { if (T == null) yield break; Me.Act("jump", 1f, true); yield return Still(.2f); var goal = Goal + PitNav.Flat(Me.Pos - Goal).normalized * 1.7f; yield return Leap(Vector3.MoveTowards(Me.Pos, goal, 6.5f), 1.3f, .5f, false); if (!Run.Quiet) { Fx.Dust(Me.Pos, .8f, new Color(.8f, .75f, .8f, .8f)); Run.Sound.Play("thump", Me.Pos, .9f); } Me.Rest(); }
        protected override void Shoved(PitBody by) { if (!Seated && !flies) Me.Stun(1.6f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Seated ? .35f : Me.Is(PitMood.Open) ? 1.7f : 1f; }
        internal override void Frame(float dt) { if (Me.Dead) return; if (!Run.Host && Doing("sit") && Me.Variant >= 1) { Vector3 at; if (RoundTable.Seat(Run, Me.Variant, out at)) { Me.Pos = Me.NetPos = at; Me.NetVel = Vector3.zero; } } if (Doing("tell_trick")) Beacon(Me.Rig.Point("trick"), .4f, dt, RealmShots.Rune); }
    }

    /// <summary>
    /// THE ROUND TABLE, a record that thinks it is a king. The question: how does one hurt a thing that never stands still? The answer: pull the yellow lance down (or shoot it down); the record stops, the hole in the middle opens and sings one long wrong note. Six seconds.
    /// Until then it throws the knights who sit on it, scratches rings over the floor, tips its edge at whoever is near and sings at whoever is far.
    /// </summary>
    internal sealed class RoundTable : RealmBrain
    {
        internal static PitFoe It; internal static Vector3 Middle_ { get { return It == null ? Vector3.zero : It.Pos + Vector3.up * 1.2f; } } /// <summary>Every machine: where seat n is right now.</summary>
        internal static bool Seat(PitRun run, int n, out Vector3 at) { at = Vector3.zero; if (It == null || It.Run != run || It.Dead) return false; at = It.Rig.Point("seat" + n); return true; }
        static readonly Color Loud_ = new Color(.35f, 1f, .95f); /* the floor is crimson: pink rings were hard to see */ internal const float Stuck_ = 6f; int turn, groove; float lance, ready; internal int Stops; internal bool Stopped_ { get { return Doing("stuck") || Doing("needle"); } } /// <summary>Host: the lance can be pulled now.</summary>
        internal bool Ready { get { return !Me.Dead && ready <= 0f && !Stopped_ && !Doing("free") && !Doing("wake") && !Doing("sleep"); } } internal override float Shy { get { return 6.5f; } } internal override bool Worth { get { return base.Worth && !Doing("sleep"); } }
        internal override void Setup()
        {
            It = Me; Stagger = 0f; Drives = Rooted = Fireproof = true; Me.Flying = true; Me.Heft = 99f; Me.TurnRate = 0f; Guts = PitBit.Note; GutsInk = new Color(1f, .35f, .54f); GutsCount = 60; Linger = 2f; ready = 9f;
            On("free", "open", () => Wave(7f)); On("wake", "shock", () => { Wave(7f); if (!Run.Quiet) Run.Shake(Me.Pos, 1.4f); }); On("scratch", "shock", () => { int g = groove++ % 3; if (g == 0) Wave(7f); else if (g == 2 && Run.Level.Melee > 1) Wave(7f, 5.2f); /* a quick ring and a slow one: time to land in between */ if (!Run.Quiet) Run.Sound.Play("worm_pull", Me.Middle, 1f); }); On("do_tilt", "strike", () => { var way = PitNav.Flat(Me.Aim - Me.Pos).normalized; Run.Hazards.Blast(Me.Pos + way * 5.2f, 3.2f, .02f, 20f, 8f, GutsInk, PitPain.Bash, false); Run.Hazards.Ring(Me.Pos + way * 4.5f, 8.5f, 12f, 7f, 5f, Loud_); if (!Run.Quiet) Run.Shake(Me.Pos, 1.6f); });
            On("sing", "fire", () => Shoot(RealmShots.Wrong, "hole", Me.Aim, 3 + Run.Level.Ranged, 46f)); On("needle", "crack", () => { if (Run.Quiet) return; Run.Sound.Play("worm_strike", Me.Rig.Point("needle"), 1f); Run.Shake(Me.Pos, 1.2f); Fx.Burst(PitBit.Star, Me.Rig.Point("needle"), 26, 7f, .22f, .8f, RealmShots.Gold, 6f); });
        }
        /// <summary>A ring over the floor from under the rim; the table itself is no hiding place.</summary>
        void Wave(float damage, float speed = 8f) { Run.Hazards.Ring(Me.Pos, speed, 21f, damage, 5f, Loud_, PitPain.Noise); }
        internal override void Drive(float dt) { ready -= dt; } internal override void Gone() { if (It == Me) It = null; }
        protected override IEnumerator Enter() { yield break; }
        internal void Wake() { if (Doing("sleep")) Me.Rethink(Wakes()); } IEnumerator Wakes() { yield return Do("wake"); awake = true; } bool awake;
        protected override IEnumerator Life()
        {
            if (!awake) { if (Me.Variant == 1) { Loop("sleep"); yield return .2f; yield break; } awake = true; yield return Do("wake"); } if (T == null) { yield return .4f; yield break; } yield return Still(Rnd(.7f, 1.2f) * (Me.Share < .5f ? .6f : 1f)); int next = turn++ % 4; var rider = Rider();
            if (next == 0 || next == 2) { if (rider != null) { yield return Slings(rider); yield break; } if (next == 0) { yield return Sings(); yield break; } if (Far > 9.5f) next = 1; } if (next == 1) { yield return Scratches(); yield break; } if (Far < 9.5f && (next == 2 || rider != null)) { yield return Tell("tell_tilt", false, false, "mouth"); yield return Do("do_tilt", 1f, T == null ? Me.Aim : T.Chest); } else yield return Sings();
        }
        Knight Rider() { var on = new List<Knight>(); foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Knight k && k.Seated) on.Add(k); return on.Count == 0 ? null : on[Pick(on.Count)]; } internal int Riders { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Knight k && k.Seated) n++; return n; } }
        /// <summary>Faster and faster, and then somebody lets go.</summary>
        IEnumerator Slings(Knight k) { Me.Say("_tell"); Me.Act("fast", .6f, true); yield return Still(.8f * Run.Level.Tell); Me.Act("fast", 1.25f, true); Run.Glint(k.Me, "mouth", false); yield return Still(.45f); if (!k.Me.Dead && k.Seated && T != null) { var at = T.Feet + PitNav.Flat(T.Velocity) * (.8f * Run.Level.Lead); k.Throw(at); } yield return Still(.35f); Me.Rest(); yield return Still(.5f); }
        IEnumerator Scratches() { Me.Say("_tell"); Run.Glint(Me, "needle", false); yield return Still(.45f * Run.Level.Tell); yield return Do("scratch", Run.Level.Melee > 2 ? 1.15f : 1f); }
        IEnumerator Sings() { Me.Say("_tell"); Run.Glint(Me, "hole", true); yield return Still(.5f * Run.Level.Tell); yield return Do("sing", 1f, Ahead(RealmShots.Wrong.Speed, .5f)); if (Me.Share < .6f || Run.Level.Melee > 1) { yield return Still(.2f); yield return Do("sing", 1.2f, Ahead(RealmShots.Wrong.Speed, .8f)); } }
        /// <summary>Host: the lance is down.</summary>
        internal void Down() { if (Me.Dead || Stopped_) return; lance = 0f; Stops++; Me.Rethink(Stands()); }
        IEnumerator Stands() { yield return Do("needle"); Hold(PitMood.Open, true); Loop("stuck"); yield return Still(Stuck_); Hold(PitMood.Open, false); ready = Run.Level.Melee == 1 ? 6f : 11f; yield return Do("free"); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Ready && amount > 0f && (At(at, "handle", .7f) || At(at, "needle", .8f))) { lance += amount; if (lance > 150f) Down(); } return Mathf.Min(amount, Me.Is(PitMood.Open) ? amount : Mathf.Max(0f, Me.Hp - 1f)); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Doing("sleep") ? 0f : Me.Is(PitMood.Open) ? WeakShape(shape) ? 1.5f : 1.1f : .14f; }
        internal override void Frame(float dt) { It = Me; if (Me.Dead) return; if (Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("hole"), 1.1f, dt, RealmShots.Rune); }
    }

    /// <summary>
    /// HOARD ROCK, forty meters, oldest of the realm; lies on six hundred amplifiers and has never plugged one in. Act one, on his gold: he turns his head after you, sweeps fire (a rock or the shield), snaps at who is near, drags his tail over the floor (jump), rains hot coins on whoever he cannot see.
    /// Shoot the red fuses round his bed: the gold slides, his chin hits the floor. Act two, in the air: balls of fire (the shield sends them home), a breath that follows, bursts where you are going, a dive; and then he hangs there with his chest bare: one scale is missing.
    /// Act three belongs to the script: the last string between his teeth, and the first chord he ever heard. Variant 1 begins in the air, variant 2 with the string.
    /// </summary>
    internal sealed class HoardRock : RealmBrain, IAirFoe
    {
        internal const float One = .62f, Two = .1f; const float Half = 56f, Far_ = 44f, Near_ = 12f, Tail = 30f; internal int Act_ = 1; int turn, burnt; float burn, was; readonly float ground = -5f; bool tailOn; int tailHit; float tailAge; Action<PitFx> show; Vector3 home; bool homeSet; float swing, pass; Vector3 lunge; bool lunges; float beamYaw, beamPitch, beamBurn; bool beams; internal float Halls = 18f;
        internal override float Shy { get { return 14f; } } internal override bool Worth { get { return base.Worth && Act_ < 3 && (Act_ != 1 || FuseAmp.Live == 0 || Me.Is(PitMood.Open)) && !Doing("sleep") && !Doing("harp") && !Doing("takeoff"); } }
        internal override void Setup()
        {
            Stagger = 0f; Drives = Rooted = Fireproof = true; Me.Flying = true; Me.Heft = 999f; Me.TurnRate = 16f; Guts = PitBit.Star; GutsInk = RealmShots.Gold; GutsCount = 90; Linger = 3f; Act_ = Me.Variant == 0 ? 1 : Me.Variant + 1; /* 1 in the air, 2 with the string, 3 only passes over the canyon */ home = Me.Pos;
            On("slide", "shock", () => { Run.Hazards.Ring(Low(Me.Pos), 11f, 42f, 10f, 5f, RealmShots.Gold); if (Run.Quiet) return; Run.Shake(Run.Eye, 1.6f); Run.Sound.Play("boom", Me.Pos, 1f); for (int i = 0; i < 9; i++) Fx.Burst(PitBit.Star, Low(Me.Pos) + Quaternion.Euler(0f, i * 40f, 0f) * Vector3.forward * 17f + Vector3.up * 2f, 10, 7f, .3f, 1.4f, RealmShots.Gold, 7f); });
            On("wake", "land", () => { }); On("do_bite", "strike", () => { var at = Me.Rig.Point("mouth"); if (Run.Quiet) Debug.Log("REALM8 bite: mouth " + Me.Rig.Root.InverseTransformPoint(at).ToString("0.0") + ", circle at " + Me.Rig.Root.InverseTransformPoint(Bite_).ToString("0.0")); if (!Run.Quiet) { Run.Sound.Play("worm_strike", at, 1f); Run.Shake(at, 1.5f); Fx.Dust(at, 2f, new Color(1f, .9f, .6f, .8f)); } });
            On("do_tail", "strike", () => { tailOn = true; tailAge = 0f; tailHit = 0; if (!Run.Quiet) Run.Sound.Play("cleaver_swing_hard", Low(Me.Pos) + Me.Front * 20f, 1f); }); On("do_dive", "strike", () => { var at = Me.Aim; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, at) < 5f) b.Hurt(20f, Me.Rig.Point("mouth"), PitPain.Bash, Vector3.back * 6f); if (!Run.Quiet) { Run.Sound.Play("worm_strike", at, 1f); Run.Shake(at, 1.8f); } });
            foreach (string clip in new[] { "takeoff", "fall", "die" }) On(clip, clip == "takeoff" ? "step" : "land", () => { if (Run.Quiet) return; Run.Shake(Run.Eye, 1.8f); Run.Sound.Play("boom", Low(Me.Pos), 1f); Fx.Dust(Low(Me.Pos) + Me.Front * 6f, 6f, new Color(1f, .85f, .5f, .8f)); }); if (!Run.Quiet) { show = Show; Fx.Extra += show; }
        }
        /// <summary>Where his teeth will come down: a circle on the floor, on every machine, from the first moment of the warning. Whoever steps out of it is not bitten.</summary>
        internal override void Began(string clip) { if (clip == "slide") { Sideways(); return; } if (clip != "tell_bite") return; int c = Me.Model.Clip("tell_bite"), d = Me.Model.Clip("do_bite"); float wait = (c < 0 ? .8f : Me.Model.Clips[c].Seconds) * Mathf.Max(.7f, Run.Level.Tell) + (d < 0 ? .22f : Me.Model.Clips[d].EventAt("strike", .22f)); Bite_ = Run.OnFloor(Me.Pos + Me.Front * Bite + Vector3.up * -3f); Run.Hazards.Blast(Bite_, 3.6f, wait, 22f, 9f, new Color(1f, .3f, .15f), PitPain.Bash, true, null, "thump"); } Vector3 Bite_; float Bite { get { return PitNav.Flat(Me.Rig.Point("mouth") - Me.Pos).magnitude + 6f; } }
        internal override void Gone() { if (show != null) Run.Fx.Extra -= show; } Vector3 Low(Vector3 at) { return new Vector3(at.x, Me.Pos.y + (Act_ == 2 ? home.y - Me.Pos.y : 0f) + ground, at.z); }
        /// <summary>Degrees from the way he looks to somebody: his right is plus.</summary>
        float Off(Vector3 at) { var d = PitNav.Flat(at - Me.Pos); return Mathf.DeltaAngle(Me.Yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg); }
        internal static bool Asleep; /* host: nobody has woken him yet */ protected override IEnumerator Enter() { while (Asleep) { Loop("sleep"); yield return .2f; } if (Act_ == 1) yield return Do("wake"); }
        protected override IEnumerator Life()
        {
            if (Act_ == 4) { Loop("glide"); yield return Still(1.1f); if (T != null && pass > 1f && pass < 5.5f) Run.Script.Tell("f8blob", Me.Id, Me.NextShot(), T.Chest + T.Velocity * .6f); yield break; } if (Act_ == 3) { if (!Me.Rig.Busy) Loop("harp"); yield return .2f; yield break; } if (T == null) { yield return .4f; yield break; } if (Act_ == 2) yield return Air(); else yield return Bed();
        }

        // ---------------------------------------------------------------- act one: on his gold

        IEnumerator Bed()
        {
            for (float t = 0f; t < .75f + (Run.Level.Melee == 1 ? 1f : 0f) && T != null; t += Dt) { Me.Face(T.Feet); yield return null; } if (T == null) yield break; float off = Mathf.Abs(Off(T.Feet)), far = Far; turn++; bool low = T.Feet.y < Me.Pos.y - 2.5f; if (off > 62f) { yield return Rains(); yield break; }
            if (Mathf.Abs(far - Bite) < 4.6f && off < 14f && turn % 2 == 0) yield return Bites(); else if (turn % 3 == 0) yield return Rains(); else if (turn % 3 == 1 || !low || far > Tail - 1f) yield return Sweeps(); else yield return Swipes();
        }
        /// <summary>Slows the event of a clip down until it falls at the end of the warning.</summary>
        IEnumerator Bites() { yield return Tell("tell_bite", false, false, "teeth"); yield return Do("do_bite", 1f, T == null ? Me.Aim : T.Chest); }
        /// <summary>The fire goes from his right to his left, as high as you are. Behind a rock nobody burns.</summary>
        IEnumerator Sweeps() { yield return Tell("tell_fire", false, false, "mouth"); burnt = 0; yield return Do("do_fire", 1f, T == null ? Me.Aim : T.Chest); }
        IEnumerator Swipes() { Me.Say("_tell"); int c = Me.Model.Clip("tell_tail"); yield return Tell("tell_tail", false, false, "tail"); Me.Act("do_tail", .55f, true, T == null ? Me.Aim : T.Chest); yield return Still(2.3f); Me.Rest(); }
        /// <summary>Hot coins, for whoever stands where neither fire nor teeth get to: behind him, on a gallery, in the air.</summary>
        IEnumerator Rains() { Me.Say("_tell"); Me.Act("taunt", 1.2f, false); Run.Glint(Me, "tail", false); yield return Still(.5f * Run.Level.Tell); int n = 2 + Run.Level.Ranged; for (int i = 0; i < n && T != null; i++) { Coins(T, i); yield return Still(.42f); } yield return Still(.6f); }
        /// <summary>One handful: aimed where somebody will be. On the floor a circle fills, in the air a ring closes (every machine, word f8coin).</summary>
        void Coins(PitBody t, int i) { float wait = 1.15f * Mathf.Max(.85f, Run.Level.Tell); var at = t.Feet + PitNav.Flat(t.Velocity) * (i % 2 == 0 ? wait * Run.Level.Lead : .2f) + (i == 0 ? Vector3.zero : Quaternion.Euler(0f, i * 137f + turn * 40f, 0f) * Vector3.forward * 1.3f); bool air = Lofty(t); if (air) { wait *= 1.5f; /* a dragon is slower than feet */ at = t.Chest + new Vector3(i % 2 == 0 ? 0f : t.Velocity.x * wait * .5f, i % 2 == 0 ? 0f : t.Velocity.y * wait * .5f, 0f); } Run.Script.Tell("f8coin", Mathf.RoundToInt(wait * 100f), air ? 1 : 0, at); }
        /// <summary>Is this body off the ground (a flyer, the seat on ASHLEY)?</summary>
        bool Lofty(PitBody b) { if (PitDragon.Now != null && PitDragon.Now.Carries(b)) return true; var floor = Run.OnFloor(b.Feet + Vector3.up * .3f); return b.Feet.y - floor.y > 1.6f; }
        /// <summary>Every machine: the handful comes down.</summary>
        internal void Coin(Vector3 at, float wait, bool air) { var blame = Run.Blame; Run.Blame = Me.Kind; if (air) Run.Hazards.Burst(at, 2.5f, wait, 8f, 5f, PitPain.Fire, RealmShots.Gold); else { Run.Hazards.Blast(at, 2.3f, wait, 14f, 5f, RealmShots.Gold, PitPain.Fire, true); } Run.Blame = blame; if (Run.Quiet) return; var from = air ? Me.Rig.Point("tail") : at + Vector3.up * 14f; Fx.Line(from, Vector3.Lerp(from, at, .4f), .35f, wait * .8f, RealmShots.Gold); Fx.Burst(PitBit.Star, from, 5, 3f, .3f, wait, RealmShots.Gold, 9f); }
        /// <summary>Host: so many fuses are blown. Every second one takes the gold away under him.</summary>
        internal void Blown(int n) { Me.Hp = Mathf.Max(Me.Most * One, Me.Hp - Me.Most * .035f); if (n % 2 == 0) Me.Rethink(Slides()); } IEnumerator Slides() { yield return Do("slide"); Hold(PitMood.Open, true); Loop("stun"); yield return Still(Run.Level.Melee == 1 ? 6.5f : 5f); Hold(PitMood.Open, false); Me.Rest(); yield return Still(.6f); }

        // ---------------------------------------------------------------- act two: in the air

        /// <summary>Host: up. Afterwards he flies his eights before the riders.</summary>
        internal void Rises() { Me.Rethink(TakesOff()); } IEnumerator TakesOff() { Hold(PitMood.Open, false); Me.Say("_tell"); yield return Do("takeoff"); Tell_(2); }
        internal void Tell_(int act) { Run.Script.Tell("f8act", Me.Id, act); }
        bool steady; /* one long breath, not balls of fire (every machine) */ internal void Become(int act) { if (act >= 20) { steady = act == 21; return; } Act_ = act; if (act == 2) { swing = 0f; Me.TurnRate = 90f; } }
        IEnumerator Air()
        {
            Me.Rest(); yield return Still(Rnd(1f, 1.6f)); int next = turn++ % 4; if (next == 0) yield return Volley(); else if (next == 1) yield return Handfuls(); else if (next == 2) yield return Breathes(); else yield return Dives(); if (next % 2 == 1) yield return Bares();
        }
        IEnumerator Volley() { Tell_(20); yield return Tell("tell_breath", true, true, "mouth"); Me.Act("do_breath", .8f, true, T == null ? Me.Aim : T.Chest); yield return Still(.25f); int n = 1 + Run.Level.Ranged; for (int i = 0; i < n && T != null; i++) { var at = T.Chest + T.Velocity * (Vector3.Distance(T.Chest, Me.Rig.Point("mouth")) / RealmShots.Far.Speed) * (i % 2 == 0 ? Run.Level.Lead : 0f) + new Vector3(Rnd(-1f, 1f), Rnd(-.6f, .6f), 0f); Run.Script.Tell("f8blob", Me.Id, Me.NextShot(), at); yield return Still(.6f); } Me.Rest(); }
        /// <summary>Every machine: one ball of fire, slow enough to steer away from or to send home.</summary>
        internal void Blob(Vector3 at) { var from = Me.Rig.Point("mouth"); var s = Run.Shots.Fire(RealmShots.Far, from, (at - from).normalized * RealmShots.Far.Speed, Me, Me.Target); s.Power = Me.Might; if (Run.Quiet) return; Run.Sound.Play("spell_off", from, 1f); Fx.Burst(PitBit.Star, from, 8, 5f, .6f, .4f, RealmShots.Ember, 0f); }
        IEnumerator Handfuls() { Me.Say("_tell"); Me.Act("tell_dive", .8f, false); Run.Glint(Me, "tail", false); yield return Still(.5f * Run.Level.Tell); int n = 1 + Run.Level.Ranged; for (int i = 0; i < n && T != null; i++) { Coins(T, i); yield return Still(.75f); } yield return Still(.7f); }
        IEnumerator Breathes() { Tell_(21); yield return Tell("tell_breath", false, true, "mouth"); Me.Act("do_breath", .62f, true, T == null ? Me.Aim : T.Chest); for (float t = 0f; t < 3.3f; t += Dt) yield return null; Me.Rest(); }
        /// <summary>Teeth first at where you are now, not at where you go: a lane of red shows it, and one gets out of it to the side.</summary>
        IEnumerator Dives()
        {
            if (T == null) yield break; Me.Say("_tell"); float want = 1.35f * Mathf.Max(.8f, Run.Level.Tell); lunge = T.Chest; Me.Act("tell_dive", .8f / want, true, lunge); for (float t = 0f; t < want; t += Dt) { if (t < want - .55f && T != null) lunge = T.Chest; yield return null; } Run.Glint(Me, "teeth", false); lunges = true; Me.Act("do_dive", 1f, true, lunge); yield return Still(.55f); yield return Still(.35f); lunges = false; yield return Still(.7f); Me.Rest();
        }
        /// <summary>Out of breath: he hangs there, and there it is.</summary>
        IEnumerator Bares() { Hold(PitMood.Open, true); Loop("bare"); yield return Still(Run.Level.Melee == 1 ? 5f : 4f); Hold(PitMood.Open, false); Me.Rest(); }
        internal override void Drive(float dt)
        {
            if (Act_ == 4) { var d = PitDragon.Now; if (d == null) return; pass += dt; Me.Pos = d.Place(d.Dist + Mathf.Lerp(110f, -60f, pass / 9f), 4f, 21f); Me.FaceNow(180f); if (pass > 9f) { GutsCount = 0; Linger = 0f; Run.Kill(Me, -1, Vector3.zero); } return; } if (Act_ != 2) return; if (!homeSet) { homeSet = true; if (PitDragon.Now != null) home = new Vector3(home.x, PitDragon.Now.Home.y + 8.5f, home.z + 4f); else home += Vector3.up * 9f; } if (T != null && !lunges) Me.Face(T.Feet); bool slow = Me.Is(PitMood.Open); swing += dt * (slow ? .12f : .42f); Vector3 to = home + new Vector3(Mathf.Sin(swing) * 14f, Mathf.Sin(swing * 2f) * 4f, Mathf.Cos(swing * 2f) * 3f); if (slow) to.y = Mathf.Max(to.y, home.y + 1.5f);
            if (lunges) { var mouth = Quaternion.Euler(0f, Me.Yaw, 0f) * new Vector3(0f, 1.5f, 17f); to = lunge - mouth; to += (Me.Pos - to).normalized * 3.4f; /* his teeth stop before the face, not round it */ Me.Pos = Vector3.MoveTowards(Me.Pos, to, 46f * dt); return; } Me.Pos = Vector3.Lerp(Me.Pos, to, 1f - Mathf.Exp(-1.8f * dt));
        }

        // ---------------------------------------------------------------- act three: what the script asks for

        internal void Plays(string clip, bool hold) { Me.Act(clip, 1f, hold); } internal void Falls_() { Tell_(3); Me.Rethink(Drops()); } IEnumerator Drops() { yield return Do("fall"); while (true) yield return 1f; }

        // ---------------------------------------------------------------- what every machine judges by itself

        float FireShare { get { if (!Doing("do_fire")) return -1f; int c = Me.Model.Clip("do_fire"); float from = Me.Model.Clips[c].EventAt("fire", .2f), to = Me.Model.Clips[c].EventAt("stop", 2.4f); return (Me.Rig.ActionTime - from) / (to - from); } }
        internal override void Frame(float dt)
        {
            if (Me.Dead) { tailOn = beams = false; return; } if (Me.Is(PitMood.Open)) Beacon(Act_ == 2 ? Me.Rig.Point("scale") : Me.Rig.Point("eye1"), Act_ == 2 ? 2.2f : 1.4f, dt, RealmShots.Rune); if (Act_ == 1) Aside(dt);
            float k = FireShare; if (k >= 0f && k <= 1f) { var mouth = Me.Rig.Point("mouth"); float yaw = Me.Yaw + Mathf.Lerp(Half, -Half, k); var blame = Run.Blame; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (burnt & 1 << b.Index) != 0) continue; float far = PitNav.Flat(b.Feet - Me.Pos).magnitude; if (far < Near_ || far > Far_ || Mathf.Abs(Mathf.DeltaAngle(yaw, Me.Yaw + Off(b.Feet))) > 7f) continue; burnt |= 1 << b.Index; if (!Run.Floor.Clear(mouth, b.Chest)) { Run.Dodged(b); continue; } var way = (b.Chest - mouth).normalized; Vector3 back; if (b.Guard(b.Chest - way * .35f, way * 6f, .5f, 20f, out back) != PitGuard.None) { Run.Blocked(b, b.Chest - way * .5f); continue; } b.Hurt(20f, mouth, PitPain.Fire, way * 3f); } if (!Run.Quiet) Flames(mouth, yaw, dt); } else if (k < 0f) burnt = 0;
            if (tailOn) { was = tailAge; tailAge += dt; float before = TailYaw(was), now = TailYaw(tailAge); if (tailAge > TailTime) tailOn = false; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (tailHit & 1 << b.Index) != 0) continue; float far = PitNav.Flat(b.Feet - Me.Pos).magnitude, off = Off(b.Feet); if (far > Tail || far < 15f || off > before + 3f || off < now - 3f) continue; tailHit |= 1 << b.Index; if (b.Feet.y - Low(b.Feet).y > (b is PitPuppet ? .26f : .5f)) { Run.Dodged(b); continue; } b.Hurt(17f, Me.Pos, PitPain.Bash, Quaternion.Euler(0f, Me.Yaw + off - 90f, 0f) * Vector3.forward * 9f + Vector3.up * 3f); } if (!Run.Quiet) { var way = Quaternion.Euler(0f, Me.Yaw + now, 0f) * Vector3.forward; Fx.Dust(Low(Me.Pos) + way * Fx.R(19f, 29f), 1.3f, new Color(1f, .88f, .6f, .8f)); } }
            bool on = steady && Doing("do_breath") && Me.Rig.ActionTime > .2f && Me.Rig.ActionTime < 1.8f; if (on)
            {
                var who = Me.Target >= 0 && Me.Target < Run.Bodies.Count ? Run.Bodies[Me.Target] : null; var a = Me.Rig.Point("mouth"); var d = (who != null ? who.Chest : Me.Aim) - a; float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, pitch = Mathf.Atan2(d.y, PitNav.Flat(d).magnitude) * Mathf.Rad2Deg; if (!beams) { beamYaw = yaw + (who != null && who.Velocity.x > 0f ? 17f : -17f); beamPitch = pitch; beamBurn = 0f; } float quick = Mathf.Lerp(.6f, 1.15f, Run.Level.Lead); beamYaw = Mathf.MoveTowardsAngle(beamYaw, yaw, 11f * quick * dt); beamPitch = Mathf.MoveTowards(beamPitch, pitch, 7f * quick * dt); beamBurn -= dt; var way = Beam; if (beamBurn <= 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; Vector3 at; if (b.Miss(a, a + way * 80f, out at) > 1.25f) continue; Vector3 back; beamBurn = .6f; if (b.Guard(b.Chest - way * .35f, way * 6f, .5f, 6f, out back) != PitGuard.None) { Run.Blocked(b, b.Chest - way * .5f); continue; } b.Hurt(6f, a, PitPain.Fire, way * 2f); }
                if (!Run.Quiet) for (int i = 0; i < 3; i++) Fx.Burst(PitBit.Drop, a + way * Fx.R(1f, 26f), 1, 2f, Fx.R(.6f, 1.5f), .35f, i == 0 ? new Color(1f, .85f, .3f) : RealmShots.Ember, -2f, way * 14f, .2f, 1.8f);
            }
            beams = on;
        }
        /// <summary>The gold goes from under him: his chin comes down on the lane before him, and nobody stays in that lane.</summary>
        void Sideways() { var way = PitNav.Flat(Me.Front).normalized; var right = Vector3.Cross(Vector3.up, way); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(b.Feet - Me.Pos); float far = Vector3.Dot(d, way), off = Vector3.Dot(d, right); if (far < 4f || far > 30f || Mathf.Abs(off) > 3.6f) continue; Shoves(b, right * ((off < 0f ? -1f : 1f) * (3.6f - Mathf.Abs(off) + 1.5f) * 1.7f)); } }
        static void Shoves(PitBody b, Vector3 by) { if (b is PitSelf) SpeedModifierBus.RaiseVelocityImpulse(by.normalized, by.magnitude); else if (b is PitPuppet p) p.Push += by; }
        float aside; /// <summary>His neck and his chin come down where people stand: whoever is about to have them in his eyes is pushed out to the side, on his own machine.</summary>
        void Aside(float dt)
        {
            if ((aside -= dt) > 0f) return; aside = .05f; var way = PitNav.Flat(Me.Rig.Point("mouth") - Me.Pos); if (way.sqrMagnitude < 1f) way = Me.Front; way.Normalize(); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || PitNav.Flat(b.Feet - Me.Pos).sqrMagnitude > 1100f) continue; var maw = Maw - b.Head; bool near = PitNav.Flat(maw).sqrMagnitude < 5.3f && Mathf.Abs(maw.y) < 2.4f; for (int i = 0; i < Me.Model.Hits.Length && !near; i++) { var c = Me.ShapeCollider(i); if (c != null && c.enabled) near = (c.ClosestPoint(b.Head) - b.Head).sqrMagnitude < .64f || (c.ClosestPoint(b.Chest) - b.Chest).sqrMagnitude < .3f; } if (!near) continue; var side = PitNav.Flat(b.Feet - Me.Pos); side -= way * Vector3.Dot(side, way); if (side.sqrMagnitude < .01f) side = Vector3.Cross(Vector3.up, way); Shoves(b, side.normalized * 1.5f); }
        }
        Vector3 Beam { get { return Quaternion.Euler(-beamPitch, beamYaw, 0f) * Vector3.forward; } } const float TailTime = .95f; static float TailYaw(float t) { return Mathf.Lerp(95f, -95f, t / TailTime); }
        void Flames(Vector3 mouth, float yaw, float dt) { var way = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward; var end = Me.Pos + way * 36f; end.y = Mathf.Clamp(Me.Aim.y, Low(end).y, Low(end).y + 14f); var d = end - mouth; for (int i = 0; i < 5; i++) { float s = Fx.R(0f, 1f); Fx.Burst(PitBit.Drop, mouth + d * s, 1, 1.6f, Mathf.Lerp(.6f, 2.6f, s), .42f, i % 2 == 0 ? RealmShots.Ember : new Color(1f, .85f, .3f), -3f, d.normalized * 16f, .25f, 1.5f); } }
        /// <summary>He breathes in or out: time to be behind a rock.</summary>
        internal bool Burns { get { return !Me.Dead && Act_ == 1 && (Doing("tell_fire") || Doing("do_fire")); } } internal Vector3 Maw { get { return Me.Rig.Point("mouth"); } }
        internal override float Due(PitBody b, out bool low)
        {
            low = true; if (tailOn && (tailHit & 1 << b.Index) == 0) { float off = Off(b.Feet), far = PitNav.Flat(b.Feet - Me.Pos).magnitude; if (far > Tail || far < 15f) return 99f; float at = Mathf.InverseLerp(95f, -95f, off) * TailTime; return at < tailAge ? 99f : at - tailAge; } return 99f;
        }
        /// <summary>For simulated players: the breath, the balls of fire and the teeth, as a person sees them; and which way it goes past.</summary>
        public object Threat(PitBody b, Vector3 going, out Vector3 away)
        {
            away = Vector3.zero; if (beams) { var a = Me.Rig.Point("mouth"); var d = b.Chest - a; var off = d - Vector3.Project(d, Beam); if (off.magnitude < 4f) { away = (off.normalized + Vector3.up * .25f).normalized; return "breath"; } } if (lunges || Doing("tell_dive") && lunge != Vector3.zero) { var d = b.Chest - lunge; if (d.magnitude < 6f) { away = Mathf.Abs(d.x) > .4f ? new Vector3(Mathf.Sign(d.x), 0f, 0f) : b.Chest.x > home.x ? Vector3.left : Vector3.right; return "dive"; } }
            foreach (var s in Run.Shots.Live) { if (s.Friendly || s.Gone || s.By != Me) continue; var to = b.Chest - s.At; float time = to.magnitude / Mathf.Max(1f, s.V.magnitude); if (time > 1.6f) continue; Vector3 on; float miss = b.Miss(s.At, s.At + (s.V - going) * (time + .2f), out on); if (miss > 2.6f) continue; var side = Vector3.ProjectOnPlane(b.Chest - s.At, s.V); away = side.sqrMagnitude > .05f ? side.normalized : Vector3.right; away.z = 0f; return s; } return null;
        }
        internal override bool LastStand(int by) { Me.Hp = 1f; return Act_ < 3; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Act_ == 3) return 0f; if (Act_ == 2 && Me.Is(PitMood.Open) && amount > 30f && !Me.Rig.Busy) Me.Say("_hurt"); return Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Me.Most * (Act_ == 1 ? One : Two))); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Act_ >= 3 || Doing("sleep")) return 0f; if (Act_ == 1) return Me.Is(PitMood.Open) ? 1.1f : .16f; return Me.Is(PitMood.Open) ? WeakShape(shape) ? 1.6f : 1f : .4f; }

        /// <summary>What he is about to do is painted before he does it: the wedge the fire will cross, the way of the tail, the lane of the teeth, the breath itself.</summary>
        void Show(PitFx fx)
        {
            if (Me.Dead) return; float beat = .5f + .5f * Mathf.Sin(Me.Age * 18f); var red = new Color(1f, .2f, .15f); if (Doing("tell_fire") || Doing("do_fire")) { float k = Mathf.Clamp01(FireShare); const int n = 22; for (int i = 0; i < n; i++) { float a = Mathf.Lerp(Half, -Half, i / (float)n), b = Mathf.Lerp(Half, -Half, (i + 1f) / n); if (Doing("do_fire") && i < k * n) continue; float lit = Mathf.Repeat(Me.Age * 1.4f, 1f), glow = Mathf.Clamp01(1f - Mathf.Abs(lit * n - i) / 4f); Slice(fx, a, b, 19f, 40f, new Color(1f, .35f, .1f, .10f + .4f * glow)); } }
            if (Doing("tell_tail") || tailOn) { const int n = 24; for (int i = 0; i < n; i++) { float a = Mathf.Lerp(95f, -95f, i / (float)n), b = Mathf.Lerp(95f, -95f, (i + 1f) / n); if (tailOn && a > TailYaw(tailAge)) continue; float glow = Mathf.Clamp01(1f - Mathf.Abs(Mathf.Repeat(Me.Age * 1.6f, 1f) * n - i) / 4f); Slice(fx, a, b, 17f, Tail, new Color(1f, .8f, .2f, .10f + .45f * glow)); } }
            if (beams) { var a = Me.Rig.Point("mouth"); var e = a + Beam * 60f; var side = Vector3.Cross(e - a, Run.Eye - a).normalized; fx.Fill(a - side * .5f, a + side * .5f, e + side * 1.7f, e - side * 1.7f, new Color(1f, .45f, .1f, .55f)); fx.Fill(a - side * .25f, a + side * .25f, e + side * .7f, e - side * .7f, new Color(1f, .9f, .45f, .8f)); }
            if (Act_ == 2 && (Doing("tell_dive") || Doing("do_dive") && Me.Rig.ActionTime < .55f) && Vector3.Distance(Me.Aim, Me.Pos) > 1f) { var at = Doing("tell_dive") && Run.Host && lunge != Vector3.zero ? lunge : Me.Aim; Vector3 x = Run.Gaze * Vector3.right, y = Run.Gaze * Vector3.up; float r = 4.6f; fx.Quad(at - (x + y) * r, at + (y - x) * r, at + (x + y) * r, at + (x - y) * r, PitBit.Ring, new Color(1f, .2f, .15f, .55f + .45f * beat)); var from = Me.Rig.Point("teeth"); var side = Vector3.Cross(at - from, Run.Eye - from).normalized * 2.2f; fx.Fill(from - side * .3f, from + side * .3f, at + side, at - side, new Color(1f, .15f, .12f, .12f + .12f * beat)); }
        }
        void Slice(PitFx fx, float a, float b, float near, float far, Color ink) { var o = Low(Me.Pos) + Vector3.up * .06f; Vector3 p = Quaternion.Euler(0f, Me.Yaw + a, 0f) * Vector3.forward, q = Quaternion.Euler(0f, Me.Yaw + b, 0f) * Vector3.forward; fx.Fill(o + p * near, o + p * far, o + q * far, o + q * near, ink); }
    }
}
#endif
