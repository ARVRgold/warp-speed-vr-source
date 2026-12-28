#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>YES MAN: a rank of suits that marches at you in step and takes turns with paper planes that home. The question: where do I hit it? The answer: knock the head off its spring, one blow with anything. The others nod: they agree.</summary>
    internal sealed class YesMan : DeadBrain
    {
        const float RankWide = 1.35f, Near = 5.4f, HeadBlow = 18f; bool headless; /// <summary>In the office (01 to 03) they are the whole fight: the first plane at once, then one every other beat, and from farther off. Later they are company for somebody else.</summary>
        bool Busy { get { return Me.Room < 3 && Me.Room >= 0 && Run.Script != null; } } bool thrown; /// <summary>The clerk at the desk: he only nods until the script says otherwise.</summary>
        internal bool Greets; internal override bool Dozes { get { return Greets; } } bool polite; internal override float Shy { get { return 3.2f; } } internal override bool Worth { get { return !headless && !Greets && base.Worth; } }
        internal override void Setup() { On("do_plane", DeadShots.Plane, "hand", 2, 56f); On("do_case", new PitBlow { Damage = 10f, Reach = 1.75f, Arc = 60f, Push = 4f }); Me.Heft = .9f; Stagger = .6f; Guts = PitBit.Confetti; GutsInk = DeadShots.Paper; GutsCount = 14; }
        /// <summary>My place in the rank: they are counted by age, the oldest stands left.</summary>
        void Count(out int mine, out int all, out Vector3 middle) { mine = all = 0; middle = Vector3.zero; foreach (var f in Run.Foes) { var y = f.Brain as YesMan; if (y == null || f.Dead || y.headless || f.Target != Me.Target) continue; if (f.Id < Me.Id) mine++; all++; middle += f.Pos; } if (all > 0) middle /= all; else { all = 1; middle = Me.Pos; } }
        protected override IEnumerator Life()
        {
            if (Greets) { Hold(PitMood.Safe, true); polite = true; yield return Loop("nod", .6f); yield break; } if (polite) { polite = false; Hold(PitMood.Safe, false); } int mine, all; Vector3 middle; double began = Beat; float near = Near;
            for (float t = 0f; t < 7f && T != null; t += Dt)
            {
                Count(out mine, out all, out middle); if (Far < 1.9f) { yield return Swing(); yield break; } double turn = Busy ? 2.0 : 4.0; if (Busy && !thrown && SeesT && Far < 14f && t > mine * .3f) { thrown = true; yield return Throw(); yield break; } if (Far < (Busy ? 14f : Me.Room == 3 ? 12f : 10.5f) && SeesT && (int)Math.Floor(Beat / turn) % all == mine && Beat - began > (Busy ? .5 : 1.0) && Beat % turn < turn * .65) { yield return Throw(); yield break; }
                near = Mathf.Max(2.2f, near - Dt * .22f); var way = PitNav.Flat(Goal - middle); var ahead = way.sqrMagnitude > .1f ? way.normalized : Me.Front; var slot = Goal - ahead * near + Vector3.Cross(Vector3.up, ahead) * ((mine - (all - 1) * .5f) * RankWide); if (!Run.Floor.Nav.Walkable(slot, 1.2f)) slot = Goal;
                bool step = Beat % 1.0 < .55; if (step && PitNav.Flat(slot - Me.Pos).magnitude > .35f) Me.Walk(slot, 1.8f); else if (Far < 9f) Me.Face(Goal); yield return null;
            }
        }
        IEnumerator Throw() { yield return Claim(false, Near, .6f); if (!Turn) yield break; yield return Tell("tell_plane"); yield return Do("do_plane", 1f, T != null ? T.Chest : Me.Aim); Free(); yield return Loop("nod", Rnd(.8f, 1.2f)); }
        IEnumerator Swing() { yield return Claim(true, 2.2f, 1.2f); if (Turn && Far < 2.3f) yield return Strike("case"); Free(); yield return BackOff(2.6f, .8f); yield return Rest(Rnd(.4f, .8f)); }
        /// <summary>A colleague is gone. What a good point.</summary>
        void Agree() { if (Me.Dead || headless || Attacking || Me.Is(PitMood.Stunned)) return; Me.Rethink(Loop("nod", Rnd(.7f, 1.1f))); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (headless || amount < HeadBlow || !OnWeak(at)) return amount; headless = true; Me.LastBy = by; Me.Hp = Mathf.Min(Me.Hp, 6f); Me.Rethink(Panic(by)); return 0f; }
        /// <summary>The briefcase is held before the chest: from the front only the head is worth a throw.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool weak = shape >= 0 && Me.Model.Hits[shape].Kind == PitHitKind.Weak; return weak || headless || Aside(by) > 80f || Me.Is(PitMood.Stunned) ? 1f : .45f; }
        /// <summary>Without a head it runs about with its briefcase until it notices.</summary>
        IEnumerator Panic(int by)
        {
            Me.Act("headless", 1.2f, true); float yaw = Rnd(0f, 360f), turn = 0f; for (float t = 0f; t < 1.7f; t += Dt) { if ((turn -= Dt) < 0f) { turn = Rnd(.25f, .5f); yaw += Rnd(-120f, 120f); } var way = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (!Run.Floor.Nav.Walkable(Me.Pos + way * .6f)) yaw += 140f; Me.Go(way * Me.Speed * 1.9f); yield return null; }
            Run.Kill(Me, by, Vector3.up * 2f);
        }
        internal override void Began(string clip) { if (clip != "headless") return; Me.Rig.Hide("head"); if (Run.Quiet) return; var top = Me.Pos + Vector3.up * Me.Tall * .95f; Me.Say("_headless"); Fx.Hit(top, .8f, DeadShots.Acid); Fx.Burst(PitBit.Swirl, top, 3, 2.5f, .3f, .7f, Color.white, 2f, Vector3.up * 4f); Fx.Burst(PitBit.Star, top, 5, 4f, .16f, .6f, DeadShots.Gold, 6f, Vector3.up * 2f); }
        internal override void Died(int by) { foreach (var f in Run.Foes) { var y = f.Brain as YesMan; if (y != null && f != Me && Vector3.Distance(f.Pos, Me.Pos) < 14f) y.Agree(); } }
    }

    /// <summary>STAPLEGATOR: low, fast, all jaw. The question: how do I hit something that flat? The answer: jump when it snaps and land on its back: the stapler shuts, and it chews on its own staple.</summary>
    internal sealed class StapleGator : DeadBrain
    {
        const int WordStomp = 31; const float Shut = 2.8f, StompDamage = 34f; bool shut; float stompedAt = -9f; internal override float Shy { get { return 3f; } }
        internal override void Setup() { Contact = new PitBlow { Damage = 11f, Radius = .42f, High = .5f, Push = 3.5f, Sound = "staplegator_do_snap" }; On("do_snap", Contact, "none"); On("do_staple", DeadShots.Staple, "mouth"); Me.Heft = 1.1f; Me.TurnRate = 300f; Stagger = .5f; Guts = PitBit.Spark; GutsInk = new Color(.85f, .9f, 1f); GutsCount = 16; }
        protected override IEnumerator Life()
        {
            shut = false; Hold(PitMood.Open, false); yield return Scuttle(3.3f, 4f); if (T == null) { yield return .3f; yield break; }
            if (Far > 4.2f && SeesT && Chance(.6f)) { yield return Claim(false, 5f, 1.5f); if (Turn && SeesT) { Hold(PitMood.Open, true); yield return Tell("tell_staple"); yield return Do("do_staple", 1f, Ahead(12f, .5f)); Hold(PitMood.Open, false); } Free(); yield return Rest(Rnd(.5f, .9f)); yield break; }
            yield return Claim(true, 3.4f, 2.5f); if (!Turn) yield break; if (Far > 3.9f) yield return Scuttle(3.2f, 1.2f); Hold(PitMood.Open, true); yield return Tell("tell_snap"); var way = PitNav.Flat(Goal - Me.Pos); var to = Me.Pos + Vector3.ClampMagnitude(way + way.normalized * .9f, 4.2f); yield return Leap(to, .06f, .42f, true, "do_snap");
            Free(); Me.Act("pant", 1f, true); yield return Still(Rnd(.8f, 1.1f)); Me.Rest(); Hold(PitMood.Open, false); yield return Circle(3.6f, Rnd(.6f, 1.3f), .9f);
        }
        /// <summary>Not straight: it wriggles, so a gun has to follow.</summary>
        IEnumerator Scuttle(float near, float most) { float phase = Rnd(0f, 6f); for (float t = 0f; t < most && T != null && (Far > near || !SeesT); t += Dt) { float left; var way = Run.Floor.Nav.Way(Me.Pos, Goal, false, out left); var side = Vector3.Cross(Vector3.up, way) * Mathf.Sin(t * 5.5f + phase) * .75f; var v = (way + (left > near + 1f && Run.Floor.Nav.Walkable(Me.Pos + side * .8f) ? side : Vector3.zero)).normalized; Me.Go(v * Me.Speed); yield return null; } }
        /// <summary>Every machine watches its own feet: coming down on its back shuts it.</summary>
        internal override void Frame(float dt)
        {
            if (Me.Dead || Me.Age - stompedAt < 1.2f) return; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; float up = b.Feet.y - Me.Pos.y; if (up < .22f || up > 1.1f || b.Velocity.y > .4f || PitNav.Flat(b.Feet - Me.Pos).magnitude > Mathf.Max(.62f, Me.Radius)) continue; stompedAt = Me.Age; if (!Run.Quiet) { Fx.Hit(Me.Middle, .7f, DeadShots.Acid); Me.Say("_shutdown"); } if (b is PitSelf) SpeedModifierBus.RaiseVelocityImpulse(Vector3.up, 4f); Tell(WordStomp, b); return; }
        }
        internal override void Heard(int word, PitBody from) { if (word != WordStomp || Me.Dead || shut) return; int by = from == null ? -1 : from.Index; shut = true; Me.Rethink(Chew()); Me.Wound(StompDamage, Me.Middle, Vector3.zero, PitPain.Bash, by, 0f); }
        IEnumerator Chew() { shut = true; Hold(PitMood.Open, true); Me.Act("shutdown", 1f, true); for (float t = 0f; t < Shut; t += Dt) { if (t > .7f) Me.FaceNow(Me.Yaw + Mathf.Sin(t * 19f) * 90f * Dt); yield return null; } Me.Rest(); Hold(PitMood.Open, false); shut = false; yield return BackOff(4f, .8f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return shut ? 1.6f : Me.Is(PitMood.Open) ? 1f : pain == PitPain.Shock ? .75f : .5f; }
    }

    /// <summary>COPYCAT: copies itself. The question: which one is real? The answer: the one with the warm light in its belly; a copy is paper and goes at a touch. Hit the real one hard and it flashes and mixes itself among fresh copies.</summary>
    internal sealed class CopyCat : DeadBrain
    {
        const int Most = 3; bool Copy { get { return Me.Variant == 1; } } PitFoe source; float shuffleAt, glow; /// <summary>Stands in the office and is a copier, until the script wakes it.</summary>
        internal bool Sleeps; internal override bool Dozes { get { return Sleeps; } } bool slept; internal override float Shy { get { return 3f; } }
        /// <summary>A person looks for the light and is sometimes wrong.</summary>
        internal override bool Worth { get { return base.Worth && (!Copy || Mathf.Repeat(Me.Id * .37f + Mathf.Floor(Me.Age / 3f) * .29f, 1f) < .3f); } }
        internal override void Setup()
        {
            Contact = new PitBlow { Damage = Copy ? 4f : 12f, Radius = .4f, Push = Copy ? 1f : 3.5f, Pain = Copy ? PitPain.Cut : PitPain.Bash }; On("do_print", "strike", Peel); Stagger = Copy ? 0f : .7f; shuffleAt = .6f; if (Copy) { Me.Hp = Me.Most = 1f; Me.Heft = .3f; Linger = 0f; Guts = PitBit.Confetti; GutsInk = DeadShots.Paper; GutsCount = 10; } else { Guts = PitBit.Drop; GutsInk = new Color(.1f, .1f, .12f); }
        }
        int Copies { get { int n = 0; foreach (var f in Run.Foes) { var c = f.Brain as CopyCat; if (c != null && !f.Dead && c.Copy && c.source == Me) n++; } return n; } }
        protected override IEnumerator Enter() { if (Copy) { yield return Do("spawn", 1.6f); yield break; } yield return base.Enter(); }
        protected override IEnumerator Life()
        {
            if (Sleeps) { Hold(PitMood.Safe, true); if (!Doing("asleep")) Me.Act("asleep", 1f, true); slept = true; yield return .2f; if (Sleeps) yield break; } if (slept) { /* woken between two naps, too: else it stays safe for good */ slept = false; Hold(PitMood.Safe, false); yield return Do("taunt"); }
            if (Copy) { if (source == null || source.Dead) { yield return Still(Rnd(0f, .5f)); Run.Kill(Me, -1, Vector3.zero); yield break; } }
            else if (Copies < 2 && Far > 2.4f && Run.Alive < 13) { yield return Tell("tell_print", false); yield return Do("do_print"); yield return Still(.35f); }
            yield return Prowl(Rnd(1.2f, 2.6f)); yield return Claim(true, 4f, 2.6f); if (!Turn) yield break; if (Far > 4.2f) yield return Approach(3.8f, 1.8f, 1.3f); yield return Tell("tell_pounce"); var way = PitNav.Flat(Goal - Me.Pos); yield return Leap(Me.Pos + Vector3.ClampMagnitude(way + way.normalized * .6f, 5f), .7f, .5f, true, "do_pounce"); Free(); yield return Still(Rnd(.7f, 1.1f)); if (!Copy && Far < 3f && Chance(.4f)) yield return Do("taunt");
        }
        /// <summary>All cats walk the same ring round you, so nothing but the light tells them apart.</summary>
        IEnumerator Prowl(float seconds) { float slot = Me.Id * 137f, side = Me.Id % 2 == 0 ? 1f : -1f; for (float t = 0f; t < seconds && T != null; t += Dt) { var d = PitNav.Flat(Me.Pos - Goal); float far = d.magnitude, wish = 4f + Mathf.Sin(slot) * .7f; var way = Vector3.Cross(Vector3.up, d.normalized) * side + d.normalized * Mathf.Clamp(wish - far, -1.4f, 1.4f); var next = Me.Pos + way.normalized * .8f; if (far > 6f || !Run.Floor.Nav.Walkable(next)) { Me.Walk(Goal, .8f); if (far < 6f) side = -side; } else Me.Go(way.normalized * Me.Speed * .8f); if (far < 6f) Me.Face(Goal); yield return null; } }
        /// <summary>Two sheets peel off to both sides and stand up.</summary>
        void Peel() { if (!Run.Quiet) { Fx.Pop(PitBit.Disc, Me.Middle, .4f, 2.4f, .22f, DeadShots.Warm); Fx.Line(Me.Middle - Vector3.Cross(Vector3.up, Me.Front) * .6f, Me.Middle + Vector3.Cross(Vector3.up, Me.Front) * .6f, .25f, .3f, Color.white); } if (!Run.Host) return; for (int i = 0; i < 2 && Copies < Most + Run.Players - 1; i++) Sheet(Me.Pos + Quaternion.Euler(0, Me.Yaw + (i == 0 ? 90f : -90f), 0) * Vector3.forward * 1.1f); }
        void Sheet(Vector3 at) { if (!Run.Floor.Nav.Walkable(at)) at = Me.Pos; var f = Bring("copycat", at, Me.Yaw, 1); if (f != null) ((CopyCat)f.Brain).source = Me; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!Copy && !Me.Dead && Me.Share - amount / Me.Most < shuffleAt && amount < Me.Hp && shuffleAt > 0f) { shuffleAt -= .35f; Me.Rethink(Shuffle()); } return amount; }
        /// <summary>Found out: a flash, and it stands where one of its copies stood.</summary>
        IEnumerator Shuffle()
        {
            yield return Do("tell_print", 1.8f); PitFoe other = null; foreach (var f in Run.Foes) { var c = f.Brain as CopyCat; if (c != null && c.source == Me && !f.Dead && (other == null || Chance(.5f))) other = f; }
            if (other != null) { var at = other.Pos; float yaw = other.Yaw; other.Pos = Me.Pos; other.Yaw = Me.Yaw; Me.Pos = at; Me.FaceNow(yaw); Me.Act("do_print", 1.4f); yield return Still(.5f); } else { Me.Act("do_print", 1.4f); yield return Still(.5f); }
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return !Copy && pain == PitPain.Shock ? .7f : 1f; }
        internal override void Died(int by) { if (Copy) return; foreach (var f in Run.Foes) { var c = f.Brain as CopyCat; if (c != null && c.source == Me && !f.Dead) f.Rethink(null); } }
        internal override void Frame(float dt)
        {
            if (Copy) { Me.Rig.Tint = new Color(.86f, .93f, 1.12f); Me.Rig.Glow = .15f; return; } Me.Rig.Tint = new Color(1.12f, 1.02f, .86f); Me.Rig.Glow = 1.25f + .35f * Mathf.Sin(Me.Age * 4f); if (Run.Quiet || Me.Dead || (glow += dt) < .16f) return; glow = 0f; Fx.Flat(PitBit.Disc, Me.Pos, 1.5f, 1.8f, .3f, Fade(DeadShots.Warm, .22f));
        }
        internal override void Fell(Vector3 push) { if (Copy && !Run.Quiet) { Run.Sound.Play("copycat_copydie", Me.Middle, .8f); Fx.Burst(PitBit.Confetti, Me.Middle, 14, 3f, .16f, 1.1f, DeadShots.Paper, 2f); } }
    }

    /// <summary>GROUPIE: a shop dummy that wants to be near you. It moves only while nobody looks at it. The question: whom do I leave out of my sight? The answer: nobody; use the light. Records break it.</summary>
    internal sealed class Groupie : DeadBrain
    {
        const float SeenAngle = 50f, Grab = 1.35f, Wake = 1.6f; int pose; bool round, night; internal bool Awake; internal bool Seen; /// <summary>Really only a doll. You cannot know that.</summary>
        internal bool Doll; float stirred; internal bool Clap; /// <summary>Host: the light is out, nobody sees anything.</summary>
        internal bool Dark; /* nobody has ever seen one throw */ internal override bool Dozes { get { return Doll || Clap || !Dark && Watched; } } internal override bool Worth { get { return true; } } internal override float Shy { get { return 5f; } }
        internal override void Setup() { On("do_grab", new PitBlow { Damage = 11f, Reach = 1.7f, Arc = 75f, Push = 7f, Stoppable = false }); Stagger = 0f; Me.Heft = 9f; Me.TurnRate = 900f; Fireproof = true; GutsInk = Color.white; }
        /// <summary>Host: does any player have it in view? A wall between counts as not seen.</summary>
        bool Look()
        {
            if (Dark) return false;
            foreach (var b in Run.Bodies) { if (!b.Standing) continue; var top = Me.Pos + Vector3.up * Me.Tall * .85f; if ((b.Sees(Me.Middle, SeenAngle) || b.Sees(top, SeenAngle)) && (Run.Floor.Clear(b.Head, top) || Run.Floor.Clear(b.Head, Me.Middle))) return true; } return false;
        }
        protected override IEnumerator Enter() { Hold(PitMood.Safe, true); Me.Act("pose" + Me.Id % 3, 1f, true); yield break; }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Safe, true); if (Clap) { yield return Bow(); yield break; } if (Doll) { yield return .3f; yield break; } if (Dark) { Awake = true; if (!night) { night = true; round = !round; } yield return Around(); yield break; } night = false; Seen = Look(); if (!Awake) { Awake = Passed(); yield return null; yield break; }
            if (Seen || T == null) { stirred = 0f; yield return null; yield break; }
            // Nobody looks. A creak first, then it comes, one pose per stride.
            if ((stirred += Dt) < .18f) { yield return null; yield break; } if (Far < Grab) { yield return Reach(); yield break; }
            yield return Stride(.4f, 1f);
        }
        /// <summary>In the dark some come straight at you and some walk past you: when the light is back, one stands behind you.</summary>
        IEnumerator Around()
        {
            if (T == null) { yield return null; yield break; } if (Far < 4.4f && !Busy()) { snatches = true; yield return Snatch(); snatches = false; yield break; } var look = PitNav.Flat(T.Look).normalized; var side = Vector3.Cross(Vector3.up, look) * ((Me.Id & 1) == 0 ? .8f : -.8f); bool past = (Me.Id + (round ? 1 : 0)) % 3 != 0; Me.Act("pose" + (pose = 1 + (pose + 1 + Pick(3)) % 6), 1f, true);
            float dark = 0f; for (float t = 0f; Dark && T != null; t += Dt)
            {
                if ((dark += Dt) > .3f && Far < 1.9f && !Busy()) { snatches = true; yield return Snatch(); snatches = false; yield break; }
                if (t > .22f) { t = 0f; Me.Act("pose" + (pose = 1 + (pose + 1 + Pick(3)) % 6), 1f, true); } var at = past ? T.Feet - look * 1.4f + side : T.Feet + look * 1.6f + side; if (!Run.Floor.Nav.Walkable(at, 1f)) at = T.Feet + side * 1.8f; /* your back is to the wall: then beside you */
                if (PitNav.Flat(at - Me.Pos).magnitude > .35f) Me.Walk(at, 2.2f); Me.Face(T.Feet); yield return null;
            }
            Me.Vel = Vector3.zero;
        }
        bool snatches; /// <summary>One at a time reaches for you.</summary>
        bool Busy() { foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g != null && g != this && !f.Dead && g.snatches) return true; } return false; }
        /// <summary>Whoever let it come close before the light went out is held in the dark: the flicker and the reaching arm are the warning, a step back or a record is the answer.</summary>
        IEnumerator Snatch()
        {
            int c = Me.Model.Clip("tell_grab"); float want = .62f * Run.Level.Tell; Me.Act("tell_grab", c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T.Chest); for (float t = 0f; t < want; t += Dt) { if (Look()) { Me.Vel = Vector3.zero; yield break; } if (Far > Grab * .8f) Me.Walk(Goal, .9f); if (T != null) Me.Face(T.Feet); yield return null; } Me.Vel = Vector3.zero; if (Far > Grab + .5f) yield break;
            yield return Do("do_grab"); Me.Act("taunt", 1f, true); yield return Still(1.6f);
        }
        IEnumerator Stride(float seconds, float pace) { Me.Act("pose" + (pose = 1 + (pose + 1 + Pick(3)) % 6), 1f, true); for (float t = 0f; t < seconds; t += Dt) { if (Look()) { Me.Vel = Vector3.zero; yield break; } if (Far > Grab * .8f) Me.Walk(Goal, pace); if (T != null) Me.Face(T.Feet); yield return null; } Me.Vel = Vector3.zero; }
        /// <summary>It lets you by first: only what lies behind you comes.</summary>
        bool Passed() { if (Me.Variant == 1) return Me.Age > Wake; foreach (var b in Run.Bodies) if (b.Standing && Vector3.Dot(PitNav.Flat(b.Feet - Me.Pos), Way) > 1.5f) return true; return false; }
        internal Vector3 Way = Vector3.right;
        IEnumerator Reach()
        {
            int c = Me.Model.Clip("tell_grab"); float want = .5f * Run.Level.Tell; Me.Act("tell_grab", c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T.Chest); for (float t = 0f; t < want; t += Dt) { if (Look()) { Me.Vel = Vector3.zero; yield break; } if (Far > Grab * .8f) Me.Walk(Goal, .7f); if (T != null) Me.Face(T.Feet); yield return null; } Me.Vel = Vector3.zero; if (Look() || Far > Grab + .5f) yield break;
            yield return Do("do_grab"); Me.Act("taunt", 1f, true); yield return Still(2.4f); // one picture together, please
        }
        IEnumerator Bow() { Me.Set(PitMood.Safe, false); for (float t = 0f; t < 1.6f; ) { Me.Act("taunt", 1.6f); yield return .45f; t += .45f; } Run.Kill(Me, -1, Vector3.zero); }
        internal override void Began(string clip) { if (Run.Quiet) return; if (clip.StartsWith("pose", StringComparison.Ordinal)) Me.Say("_pose", .9f); if (clip == "taunt") { Fx.Pop(PitBit.Disc, Me.Middle + Me.Front * .4f, .2f, 3.2f, .12f, Color.white); Run.Sound.Play("groupie_pose", Me.Middle, .8f); } }
        /// <summary>China: a record or a microphone chips it, bullets only leave a hole in the dress.</summary>
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return PitHitKind.Body; } internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Cut || pain == PitPain.Bash ? 1f : .25f; }
        float cracked = -9f; int cracker = -1; /// <summary>One record, one doll: what jumps on to the next only scratches it.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (pain != PitPain.Cut) return amount; foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g != null && g != this && g.cracker == by && Run.Clock - g.cracked < .3f) return amount * .25f; } cracker = by; cracked = Run.Clock; return amount; }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; Fx.Burst(PitBit.Band, Me.Middle, 16, 4.5f, .16f, 1.2f, Color.white, 9f); Fx.Pop(PitBit.Star, Me.Middle, .3f, 2f, .2f, Color.white); }
        internal override void Stopped(PitBody by) { }
    }
}
#endif
