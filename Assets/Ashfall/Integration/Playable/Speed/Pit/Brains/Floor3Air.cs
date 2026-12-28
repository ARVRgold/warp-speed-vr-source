#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>SPIN DOCTOR: winds the fallen up again. The question: whom do I hit first? The answer: the doctor; while it winds it hangs low, wide open, and any good knock stops it.</summary>
    internal sealed class SpinDoctor : DeadBrain
    {
        struct Grave { public string Kind; public Vector3 At; public float Yaw, Died; public int Variant, Id; }
        const int Most = 5; const float Remember = 14f, Wind = 2.3f; readonly List<Grave> graves = new List<Grave>(); readonly HashSet<int> seen = new HashSet<int>(); int wound; internal override float Shy { get { return 4f; } }
        internal override void Setup() { On("do_needle", DeadShots.Needle, "mouth", 2, 9f); Me.Flying = true; Stagger = .3f; ReelSeconds = 1.5f; Guts = PitBit.Spark; }
        protected override IEnumerator Life()
        {
            for (int i = graves.Count - 1; i >= 0; i--) if (Run.Clock - graves[i].Died > Remember) graves.RemoveAt(i);
            if (graves.Count > 0 && wound < Most && Run.Alive < 14)
            {
                var g = graves[0]; yield return FlyTo(() => g.At + Vector3.up * 1f, .5f, 3.5f, 1.35f, false); if (Vector3.Distance(Me.Pos, g.At + Vector3.up) > 1.4f) { graves.Remove(g); yield break; }
                Hold(PitMood.Open, true); Me.Act("rewind", 1f, true, g.At); for (float t = 0f; t < Wind * Run.Level.Tell; t += Dt) { Me.Go(Vector3.ClampMagnitude((g.At + Vector3.up * 1f - Me.Pos) * 2f, 1f)); yield return null; }
                Me.Rest(); Hold(PitMood.Open, false); graves.Remove(g); wound++; Run.Spawn(g.Kind, g.At, g.Yaw, g.Variant, Me.Room, .6f); yield return FlyTo(() => g.At + Vector3.up * 2.4f, .5f, 1.2f); yield break;
            }
            yield return Hover(5f, 2f, Rnd(1.1f, 2f)); if (graves.Count > 0) yield break; yield return Claim(false, 5f, .5f); if (Turn && SeesT) { yield return Tell("tell_needle"); yield return Do("do_needle", 1f, Ahead(9.5f, .6f)); } Free();
        }
        internal override void Frame(float dt)
        {
            if (Run.Host) foreach (var f in Run.Foes) if (f.Dead && f != Me && seen.Add(f.Id) && Curable(f) && Vector3.Distance(f.Pos, Me.Pos) < 18f) graves.Add(new Grave { Kind = f.Kind, At = Run.OnFloor(f.Pos), Yaw = f.Yaw, Died = Run.Clock, Variant = f.Variant, Id = f.Id });
            if (Run.Quiet || !Doing("rewind")) return; var low = Run.Fx; if ((spin += dt) < .06f) return; spin = 0f; float a = Me.Age * 9f; var on = Me.Aim + new Vector3(Mathf.Cos(a), .1f, Mathf.Sin(a)) * .55f; low.Line(Me.Middle, on, .09f, .1f, DeadShots.Acid); low.Pop(PitBit.Swirl, Me.Aim + Vector3.up * .3f, 1.3f, .5f, .22f, Fade(DeadShots.Acid, .8f));
        }
        float spin; bool Curable(PitFoe f) { if (f.Most > 260f || f.Flying || f.Kind == "groupie" || f.Kind == "levels" || f.Kind == "spindoctor") return false; if (f.Kind == "copycat" && f.Variant == 1) return false; foreach (var o in Run.Foes) { var d = o.Brain as SpinDoctor; if (d != null && o != Me && !o.Dead && o.Id < Me.Id) return false; } return true; }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; var way = Me.Front; for (int i = 0; i < 6; i++) Fx.Pop(PitBit.Disc, Me.Middle + way * i * .3f, .4f, .1f, .2f + i * .1f, DeadShots.Violet); }
    }

    /// <summary>TALKING HEAD: a news face on cables. The question: high or low? The answer: it draws the line it will send; jump the low one, duck the high one, and then it cannot stop talking: that is when you hit the screen.</summary>
    internal sealed class TalkingHead : DeadBrain
    {
        const float Speed = 7.4f; DeadArcs arcs; int calls; float cable = 5f; internal override bool Roosts { get { return true; } } internal override float Shy { get { return 5f; } }
        internal override void Setup()
        {
            arcs = new DeadArcs(Me); Rooted = true; Me.Flying = true; Me.TurnRate = 160f; Stagger = 0f; Guts = PitBit.Spark; On("do_beamlow", "strike", () => Send(true)); On("do_beamhigh", "strike", () => Send(false)); RaycastHit hit; if (Physics.Raycast(Me.Pos + Vector3.up * Me.Tall, Vector3.up, out hit, 14f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) cable = hit.distance; if (!Run.Quiet) { lines = Hang; Run.Fx.Extra += lines; }
        }
        Action<PitFx> lines; void Hang(PitFx fx) { if (Me.Dead) return; var side = Quaternion.Euler(0, Me.Yaw, 0) * Vector3.right * .28f; var top = Me.Pos + Vector3.up * Me.Tall; var ink = new Color(.06f, .06f, .08f, 1f); var w = Quaternion.Euler(0, Me.Yaw, 0) * Vector3.right * .018f; for (int i = -1; i < 2; i += 2) { var a = top + side * i; var b = a + Vector3.up * cable; fx.Quad(a - w, b - w, b + w, a + w, PitBit.Band, ink); } }
        internal override void Gone() { arcs.Gone(); if (lines != null) Run.Fx.Extra -= lines; }
        float Deck { get { float y; var b = Me.Target >= 0 && Me.Target < Run.Bodies.Count ? Run.Bodies[Me.Target] : null; return b == null ? Run.OnFloor(Me.Pos).y : Run.Floor.Nav.Floor(b.Feet, out y) ? y : Run.OnFloor(b.Feet).y; } }
        void Send(bool low) { var at = Me.Pos; at.y = Deck; arcs.Add(at, Me.Yaw, 40f, Speed, 15f, 12f, low, low ? DeadShots.Acid : DeadShots.Violet); }
        protected override IEnumerator Life()
        {
            yield return Rest(Rnd(.5f, 1.1f)); yield return Claim(false, 5f, 1.5f); if (!Turn || !SeesT || Far > 14f) { Free(); yield break; }
            bool low = (calls++ + Me.Id) % 2 == 0; if (Chance(.25f)) low = !low; yield return Line(low); if (Me.Share < .55f) yield return Line(!low); Free(); Hold(PitMood.Open, true); yield return Loop("talk", Rnd(2.6f, 3.2f)); Hold(PitMood.Open, false);
        }
        IEnumerator Line(bool low) { string s = low ? "beamlow" : "beamhigh"; yield return Tell("tell_" + s, false); yield return Do("do_" + s, 1f, T != null ? T.Chest : Me.Aim); }
        internal override void Frame(float dt)
        {
            arcs.Step(dt); if (Me.Dead) return; Roll = Mathf.Sin(Me.Age * 1.3f + Me.Id) * 3.5f; Lean = 6f + Mathf.Sin(Me.Age * .9f + Me.Id * 2f) * 3f; if (Run.Quiet) return; bool low = Doing("tell_beamlow"); if (!low && !Doing("tell_beamhigh")) return;
            // The line it is about to send, drawn in the air before its mouth.
            var way = Me.Front; var side = Vector3.Cross(Vector3.up, way); var mid = Me.Pos + way * .9f; mid.y = Deck + (low ? .15f : 1.36f); float k = Mathf.Clamp01(Me.Rig.ActionTime / .6f); Fx.Line(mid - side * 1.5f * k, mid + side * 1.5f * k, .1f, .05f, low ? DeadShots.Acid : DeadShots.Violet); Fx.Line(Me.Rig.Point("mouth"), mid, .05f, .05f, Color.white);
        }
        internal override float Due(PitBody b, out bool low) { return arcs.Due(b, out low); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.25f : .4f; }
    }

    /// <summary>TAPEWORM: lives on the ceiling, pulls you up by a strip of tape or lets itself fall on you. The question: what is that above me? The answer: look up; hit it hard (electricity does it at once) and it comes down tangled in its own tape.</summary>
    internal sealed class TapeWorm : DeadBrain
    {
        const float Reach = 10f; bool up = true; float roof, shaken; internal override bool Roosts { get { return true; } } internal override float Shy { get { return 4f; } }
        internal override void Setup() { On("do_web", DeadShots.Tape, "mouth"); Contact = new PitBlow { Damage = 7f, Radius = .75f, Push = 4f }; On("do_drop", Contact, "none"); On("do_bite", new PitBlow { Damage = 6f, Reach = 1.6f, Arc = 60f, Push = 3f }); Stagger = 0f; Guts = PitBit.Streak; GutsInk = new Color(.45f, .3f, .6f); Me.Flying = true; Me.Heft = 1.2f; roof = Roof(Me.Pos); if (!Run.Quiet) { lines = Strips; Run.Fx.Extra += lines; } }
        float Roof(Vector3 at) { RaycastHit hit; var from = Run.OnFloor(at) + Vector3.up * .3f; return (Physics.Raycast(from, Vector3.up, out hit, 12f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.point.y : Me.Pos.y + Me.Tall) - Me.Tall; }
        protected override IEnumerator Enter() { up = true; Hold(PitMood.Air, true); Me.Pos.y = roof; Me.Act("ceil_idle", 1f, true); yield return Still(.5f); }
        protected override IEnumerator Life()
        {
            if (!up) { yield return Climb(); yield break; } Hold(PitMood.Air, true); Me.Pos.y = roof; if (T == null) { yield return .3f; yield break; }
            Me.Act("ceil_move", 1f, true); float want = Rnd(2.6f, 4.6f); bool above = Chance(.5f); for (float t = 0f; t < 2f && T != null; t += Dt) { if (above ? Far < .7f : Far < want && SeesT) break; Creep(Goal, Far > 5f ? 1.6f : 1f); Me.Face(T.Feet); yield return null; } Me.Act("ceil_idle", 1f, true);
            yield return Claim2(!above ? false : true); if (!Turn) yield break;
            if (above && Far < 1.6f) { yield return Drop(); yield break; } if (Far > Reach || !SeesT || T.Grip != null) { Free(); yield return Rest(.6f); yield break; } /* one tape at a time */
            yield return Tell("tell_web"); yield return Do("do_web", 1f, Ahead(12f, 1f)); Me.Act("ceil_idle", 1f, true); for (float t = 0f; t < 2.6f && Far > 1.3f; t += Dt) { if (T != null) { Me.Face(T.Feet); if (Grips) Creep(Goal, .35f); } yield return null; } if (Far < 2.2f) yield return Drop(); else Free();
        }
        IEnumerator Claim2(bool melee) { Turn = false; for (float t = 0f; t < 3f; t += Dt) { if (Run.Tokens.Take(Me, Me.Target, melee)) { Turn = true; yield break; } if (T != null) Me.Face(T.Feet); yield return null; } }
        void Creep(Vector3 to, float pace) { var d = PitNav.Flat(to - Me.Pos); var p = Me.Pos + Vector3.ClampMagnitude(d, Me.Speed * pace * Dt); p = Run.Floor.Inside(p, Me.Room, Me.Radius, Me.Tall); p.y = roof; if (Run.Floor.Clear(Me.Middle, p + Vector3.up * Me.Tall * .55f)) Me.Pos = p; Me.Vel = d.normalized * Me.Speed * pace; }
        IEnumerator Drop() { yield return Tell("tell_drop", false); yield return Down(true); if (Far < 1.7f) yield return Strike("bite", true, 1.1f); Free(); yield return Tangled(2.4f); }
        IEnumerator Down(bool strike) { float y = Ground; Me.Act(strike ? "do_drop" : "stun", 1f, true); Hold(PitMood.Hot, strike); float v = 2f; while (Me.Pos.y > y + .03f) { v += 26f * Dt; Me.Pos.y = Mathf.Max(y, Me.Pos.y - v * Dt); yield return null; } Me.Pos.y = y; yield return Still(.06f); Hold(PitMood.Hot, false); Hold(PitMood.Air, false); Me.Flying = false; up = false; Me.Rest(); if (strike) yield break; yield return Tangled(2.8f); if (Far < 1.9f) yield return Strike("bite"); }
        /// <summary>Wrapped up in itself, legs in the air.</summary>
        IEnumerator Tangled(float seconds) { Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(seconds); Me.Rest(); Hold(PitMood.Open, false); }
        IEnumerator Climb() { Hold(PitMood.Air, true); Me.Flying = true; roof = Roof(Me.Pos); Me.Act("ceil_move", 1.5f, true); while (Me.Pos.y < roof - .03f) { Me.Pos.y = Mathf.MoveTowards(Me.Pos.y, roof, 5.5f * Dt); yield return null; } up = true; Me.Act("ceil_idle", 1f, true); yield return Still(Rnd(.9f, 1.7f)); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Shock ? 1.15f : Me.Is(PitMood.Open) ? 1.3f : 1f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (up && amount < Me.Hp) { shaken += amount * (pain == PitPain.Shock ? 1.25f : 1f); if (shaken > Me.Most * .55f) { shaken = 0f; up = false; Me.Rethink(Down(false)); } } return amount; }
        internal override void Heard(int word, PitBody from) { if (word == PitRun.WordGripBroken && up && !Me.Dead) { up = false; Me.Rethink(Down(false)); } }
        internal override void Began(string clip) { if (clip == "tell_drop" && !Run.Quiet) Fx.Warn(Run.OnFloor(Me.Pos), 1f, .8f, new Color(1f, .25f, .15f)); }
        Action<PitFx> lines; internal override void Gone() { if (lines != null) Run.Fx.Extra -= lines; }
        void Strips(PitFx fx) { foreach (var b in Run.Bodies) { if (b.Grip == null || b.Grip.By != Me) continue; var a = Me.Rig.Point("mouth"); var c = b.Chest; var side = Vector3.Cross(Run.Gaze * Vector3.forward, c - a).normalized * .05f; fx.Quad(a - side, c - side, c + side, a + side, PitBit.Band, new Color(.3f, .2f, .4f, 1f)); } }
        internal override void Frame(float dt) { if (Me.Dead) up = false; else { Me.Lit = 1.1f; Me.Rig.Glow = 1.8f; /* the brightest thing up there: look up */ } }
    }

    /// <summary>LOAN SHARK: swims in the carpet. The question: how do I get it out of the floor? The answer: get on the furniture; it jumps after you and lies there like a fish on a table. What it bites off you it keeps as interest.</summary>
    internal sealed class LoanShark : DeadBrain
    {
        const int WordInterest = 32; const float Swim = 6.2f; float sea; bool wild; int paid; internal override float Shy { get { return 5f; } }
        internal override void Setup()
        {
            Contact = new PitBlow { Damage = 18f, Radius = 1.1f, Push = 7f, Stoppable = false, Then = b => Tell(WordInterest, b) }; On("do_breach", new PitBlow { Damage = 23f, Radius = 1.35f, Point = "mouth", Reach = 1.5f, Arc = 180f, Push = 6f, Lift = .8f, Stoppable = false, Then = b => Tell(WordInterest, b) }); On("do_chomp", new PitBlow { Damage = 18f, Reach = 2.1f, Arc = 60f, Push = 6f, Then = b => Tell(WordInterest, b) }); Stagger = 0f; Me.TurnRate = 240f; Guts = PitBit.Confetti; GutsInk = DeadShots.Gold; sea = Run.OnFloor(Me.Pos).y;
        }
        internal override bool Worth { get { return base.Worth; } }
        protected override IEnumerator Enter() { Under(); yield return Still(.4f); }
        void Under() { Hold(PitMood.Hidden, true); Hold(PitMood.Air, true); Hold(PitMood.Open, false); Me.Pos.y = sea; Me.Act("fin", 1f, true); }
        /// <summary>It swims under tables and chairs, only walls stop it.</summary>
        void Glide(Vector3 to, float speed) { var d = PitNav.Flat(to - Me.Pos); if (d.magnitude < .05f) return; var h = Hall; var p = Me.Pos + d.normalized * Mathf.Min(speed * Dt, d.magnitude); p.x = Mathf.Clamp(p.x, h.min.x + 1.2f, h.max.x - 1.2f); p.z = Mathf.Clamp(p.z, h.min.z + 1.2f, h.max.z - 1.2f); p.y = sea; Me.Pos = p; Me.Vel = d.normalized * speed; Me.Face(Me.Pos + d); }
        protected override IEnumerator Life()
        {
            if (!Me.Is(PitMood.Hidden)) { Under(); yield return Still(.2f); } if (T == null) { yield return .3f; yield break; }
            float side = Chance(.5f) ? 1f : -1f, stalk = Rnd(1.3f, 2.3f) * (Me.Share < .5f ? .75f : 1f); for (float t = 0f; t < stalk && T != null; t += Dt) { var d = PitNav.Flat(Me.Pos - Goal); if (d.sqrMagnitude < .1f) d = Vector3.forward; Glide(Goal + Quaternion.Euler(0, side * 42f, 0) * d.normalized * 4f, Swim); yield return null; } if (T == null) yield break;
            if (T.Feet.y > sea + .45f) { yield return Table(); yield break; } if (Far < 3.4f && Chance(.35f)) { yield return Chomp(); yield break; }
            // From below: it has to be under you, and the carpet shows it.
            for (float t = 0f; t < 1.6f && Far > .5f; t += Dt) { Glide(Ahead(9f, .5f), Swim * 1.35f); yield return null; } Me.Vel = Vector3.zero; yield return Tell("tell_breach", false, false); var way = Me.Front; Hold(PitMood.Hidden, false); Me.Act("do_breach", 1f, true, Me.Pos); var from = Me.Pos; for (float t = 0f; t < .7f; t += Dt) { float k = t / .7f; Me.Pos = Within(from + way * 2.6f * k) + Vector3.up * (1.5f * 4f * k * (1f - k)); yield return null; }
            Me.Pos = Within(from + way * 2.6f); yield return Flop(1.35f); yield return Dive();
        }
        Vector3 Within(Vector3 p) { var h = Hall; p.x = Mathf.Clamp(p.x, h.min.x + 1.2f, h.max.x - 1.2f); p.z = Mathf.Clamp(p.z, h.min.z + 1.2f, h.max.z - 1.2f); p.y = sea; return p; }
        IEnumerator Chomp() { for (float t = 0f; t < 1.2f && Far > 1.9f; t += Dt) { Glide(Goal, Swim); yield return null; } Hold(PitMood.Hidden, false); Me.Act("rise", 1f, true); yield return Strike("chomp"); yield return Flop(.7f); yield return Dive(); }
        /// <summary>You sit on a table? Then the table is where it jumps.</summary>
        IEnumerator Table()
        {
            var way = PitNav.Flat(Goal - Me.Pos).normalized; for (float t = 0f; t < 1.5f && Mathf.Abs(Far - 3.4f) > .4f; t += Dt) { Glide(Goal - way * 3.4f, Swim * 1.2f); yield return null; } yield return Tell("tell_breach", false); var to = T != null ? T.Feet : Goal; way = PitNav.Flat(to - Me.Pos).normalized; var from = Me.Pos; Hold(PitMood.Hidden, false); Hold(PitMood.Hot, true); Me.Act("do_breach", 1f, true, to); for (float t = 0f; t < .75f; t += Dt) { float k = t / .75f; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (1.7f * 4f * k * (1f - k)); Me.Face(to + way); yield return null; }
            Me.Pos = to; Hold(PitMood.Hot, false); yield return Flop(4.2f); yield return Dive();
        }
        IEnumerator Flop(float seconds) { Hold(PitMood.Open, true); Me.Act("beached", 1f, true); yield return Still(seconds); Hold(PitMood.Open, false); }
        IEnumerator Dive() { Me.Act("fin", 1f, true); while (Me.Pos.y > sea + .02f) { Me.Pos.y = Mathf.MoveTowards(Me.Pos.y, sea, 6f * Dt); yield return null; } Under(); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.35f : .7f; }
        internal override void Heard(int word, PitBody from) { if (word != WordInterest || Me.Dead) return; paid++; Me.Hp = Mathf.Min(Me.Most, Me.Hp + Me.Most * .06f); }
        internal override void Touched(PitBody b) { if (!Run.Quiet) Coins(b.Chest); } void Coins(Vector3 at) { Fx.Burst(PitBit.Disc, at, 9, 4f, .12f, .8f, DeadShots.Gold, 9f, Vector3.up * 2f); }
        internal override void Began(string clip) { if (Run.Quiet) return; if (clip == "tell_breach") Fx.Warn(Me.Pos, 1.4f, .8f, new Color(1f, .25f, .15f)); if (clip == "do_breach" || clip == "beached") Fx.Dust(Me.Pos, 1.4f, Fade(DeadShots.Violet, .7f)); }
        internal override void Frame(float dt) { if (Run.Quiet || !Me.Is(PitMood.Hidden) || (wake += dt) < .07f) return; wake = 0f; Fx.Flat(PitBit.Ring, Me.Pos, .5f, 1.9f, .5f, Fade(DeadShots.Violet, .6f)); } float wake;
    }
}
#endif
