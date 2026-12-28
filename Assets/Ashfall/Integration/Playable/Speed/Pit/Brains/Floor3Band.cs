#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>BOY BANNED: four of them, one dance, everything on the beat. The question: why do they get up again? The answer: a band is down only when all four are down within six seconds; so wear them all out first, then finish them together. Listen to the count, it tells you who points next.</summary>
    internal sealed class BoyBanned : DeadBrain
    {
        const float Lie = 6f, Space = 1.9f; const int Encores = 3; static readonly Color[] inks = { new Color(1f, .35f, .7f), new Color(.35f, .8f, 1f), new Color(1f, .85f, .3f), new Color(.6f, 1f, .45f) };
        bool down, danced; int encores; float lies, debut; internal bool Up { get { return !down && !Me.Dead; } } internal override float Shy { get { return 3.5f; } }
        internal override void Setup() { On("do_point", DeadShots.Point, "hand"); On("do_kick", new PitBlow { Damage = 8f, Reach = 2f, Arc = 100f, Push = 5f }); Stagger = .6f; Guts = PitBit.Star; GutsInk = inks[Slot]; GutsCount = 16; }
        int Slot { get { return Mathf.Clamp(Me.Variant > 0 ? Me.Variant - 1 : Me.Id % 4, 0, 3); } }
        static BoyBanned Of(PitFoe f) { return f.Dead ? null : f.Brain as BoyBanned; }
        /// <summary>My place among those who still dance, and where the middle of the band is.</summary>
        void Count(out int mine, out int all, out Vector3 middle) { mine = all = 0; middle = Vector3.zero; foreach (var f in Run.Foes) { var b = Of(f); if (b == null || b.down) continue; if (f.Id < Me.Id) mine++; all++; middle += f.Pos; } if (all > 0) middle /= all; else { all = 1; middle = Me.Pos; } }
        protected override IEnumerator Life()
        {
            if (!danced) { danced = true; debut = Me.Age + 3.75f; } if (!down) Hold(PitMood.Safe, Me.Age < debut); /* the first dance belongs to them */ int mine, all; Vector3 middle; Count(out mine, out all, out middle); double phrase = Math.Floor(Beat / 8) * 8; int at = (int)(Beat - phrase); string dance = "dance" + (1 + (int)(phrase / 8) % 3); bool shown = false;
            // Every phrase has eight beats: four to move the formation, then one after another points; whoever has you near kicks instead.
            while (Beat < phrase + 7.6 && Beat >= phrase && T != null)
            {
                if (Me.Is(PitMood.Safe) && Me.Age >= debut) Hold(PitMood.Safe, false); double due = phrase + 4 + mine; if (all == 1) due = phrase + 3 + 2 * Math.Floor((Beat - phrase) / 2 + .5); float left = Until(due);
                if (Far < 2.2f && left < 1.4f && left > .5f || Far < 1.7f && left > .5f && left < 2f) { yield return StrikeOn("kick", due); yield return Still(.25f); shown = false; }
                else if (left < 1f && left > .45f && Far < 13f && SeesT) { yield return StrikeOn("point", due, true, true, "fire"); yield return Still(.2f); shown = false; }
                Count(out mine, out all, out middle); if (!shown || !Me.Rig.Busy) { shown = true; Me.Act(dance, BeatRate, true); } Formation(mine, all, middle); if (T != null) Me.Face(T.Feet); yield return null;
            }
            yield return null;
        }
        float BeatRate { get { return .46875f / Mathf.Max(.2f, BeatSeconds); } }
        /// <summary>A diamond that comes closer and turns a quarter every phrase.</summary>
        void Formation(int mine, int all, Vector3 middle)
        {
            var way = PitNav.Flat(Goal - middle); float gap = way.magnitude; way = gap > .1f ? way / gap : Me.Front; var center = Goal - way * Mathf.Clamp(gap - .8f, 3.6f, 6f); float a = (mine * 360f / all) + (float)Math.Floor(Beat / 8) * 90f; var spot = center + Quaternion.Euler(0, a, 0) * Vector3.forward * (all > 1 ? Space * (all > 2 ? 1f : .7f) : 0f);
            if (!Run.Floor.Nav.Walkable(spot, 1.2f)) spot = Goal; if (Beat % 1.0 < .6 && PitNav.Flat(spot - Me.Pos).magnitude > .3f) Me.Walk(spot, 1.5f);
        }
        internal override bool LastStand(int by)
        {
            if (down || encores >= Encores) return false; bool others = false; foreach (var f in Run.Foes) { var b = Of(f); if (b != null && b != this && !b.down) others = true; } if (others) { Me.Hp = 1f; down = true; lies = 0f; Hold(PitMood.Safe, true); Me.Rethink(Lying()); return true; }
            foreach (var f in Run.Foes.ToArray()) { var b = Of(f); if (b != null && b != this) { b.down = false; b.encores = Encores; Run.Kill(f, by, Vector3.up * 2f); } } return false;
        }
        IEnumerator Lying()
        {
            Hold(PitMood.Safe, true); Me.Act("collapse", 1f, true, Me.Pos); for (lies = 0f; lies < Lie; lies += Dt) yield return null; yield return Do("reboot"); down = false; encores++; Me.Hp = Me.Most * (encores == 1 ? .4f : .3f); Hold(PitMood.Safe, false);
        }
        /// <summary>The ring round one who lies there: when it closes he gets up.</summary>
        internal override void Frame(float dt)
        {
            Me.Rig.Tint = Color.Lerp(Color.white, inks[Slot], .28f); if (Run.Quiet) return; bool lying = Doing("collapse"); if (!lying) { laid = 0f; return; } laid += dt; if ((ring += dt) < .05f) return; ring = 0f; float k = Mathf.Clamp01(laid / Lie); Fx.Flat(PitBit.Ring, Me.Pos, Mathf.Lerp(3.4f, .5f, k), Mathf.Lerp(3.4f, .5f, k), .07f, Color.Lerp(inks[Slot], DeadShots.Red, k * k));
        }
        float ring, laid;
    }

    /// <summary>MR TICK: a metronome with a blade. The question: when do I hit? The answer: count. He appears, ticks three times and strikes on four, always; step aside or stop the blade on four, and his chest stands open for four beats.</summary>
    internal sealed class MrTick : DeadBrain
    {
        int round; float glow; int ticked = -1; internal override float Shy { get { return 3.4f; } } internal override bool Worth { get { return base.Worth && (Me.Is(PitMood.Open) || !Doing("tell_strike") && !Doing("tell_sweep")); } }
        internal override void Setup() { bool hard = Run.Level.Melee > 1; On("do_strike", new PitBlow { Damage = hard ? 17f : 12f, Reach = 2.7f, Arc = 50f, Push = 7f }); On("do_sweep", new PitBlow { Damage = hard ? 12f : 8f, Reach = 3.1f, Arc = 170f, High = .5f, Push = 5f, Stoppable = false }); Stagger = 0f; Me.TurnRate = 540f; Guts = PitBit.Spark; GutsInk = DeadShots.Gold; GutsCount = 24; }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); yield return Do("vanish", 1.4f); Hold(PitMood.Hidden, true); double start = Next(4, .35f); yield return Till(start, .3f); Vector3 at; if (T != null && SpotRound(T, 2.5f, Rnd(-75f, 75f) + (Me.Share < .5f && Chance(.4f) ? 180f : 0f), out at)) { Me.Pos = at; var d = PitNav.Flat(Goal - at); if (d.sqrMagnitude > .1f) Me.FaceNow(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg); }
            Hold(PitMood.Hidden, false); Me.Act("appear", 1.4f); yield return Till(start, 0f); bool sweep = ++round % 3 == 0; yield return StrikeOn(sweep ? "sweep" : "strike", start + 4, !sweep, true, "strike", 1.7f, Hurry); if (Me.Share < .5f && !sweep) { yield return StrikeOn("sweep", start + 6, false, true, "strike", 2f, Hurry); start += 2; }
            Hold(PitMood.Open, true); Me.Act("wind", 1f, true); yield return Till(start + (Me.Share < .5f ? 8 : 9), 0f, false); Hold(PitMood.Open, false);
        }
        float Hurry { get { return Run.Level.Melee > 1 ? 2.7f : 1.6f; } } /* who only walks away does not get away */
        /// <summary>Stopped on four: the spring runs backward.</summary>
        internal override void Stopped(PitBody by) { if (!Me.Dead) Me.Rethink(Jam()); }
        IEnumerator Jam() { Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(2.4f); Hold(PitMood.Open, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.3f : .35f; }
        /// <summary>The count: a tick on every beat of the wind-up, louder each time.</summary>
        internal override void Frame(float dt)
        {
            if (Run.Quiet || Me.Dead) return; bool counts = Doing("tell_strike") || Doing("tell_sweep"); if (!counts) { ticked = -1; return; } int beat = (int)Math.Floor(Beat); if (beat == ticked) return; ticked = beat; Run.Sound.Play(beat % 2 == 0 ? "mrtick_tick" : "mrtick_tock", Me.Middle, 1f); Fx.Flat(PitBit.Ring, Me.Pos, .6f, 5.6f, .3f, Fade(DeadShots.Gold, .7f)); Fx.Pop(PitBit.Star, Me.Middle, .2f, .9f, .15f, DeadShots.Gold);
        }
        internal override void Began(string clip) { if (!Run.Quiet && (clip == "vanish" || clip == "appear")) { Fx.Burst(PitBit.Swirl, Me.Middle, 6, 2.5f, .5f, .5f, DeadShots.Violet, 0f); Me.Say("_" + clip, .9f); } }
    }

    /// <summary>SUBWOOFER: a dog with a bass speaker for a chest. The question: what do I do about the big bark? The answer: it has to breathe in first; hit the open cone hard and it swallows its own bark, or get behind something.</summary>
    internal sealed class Subwoofer : DeadBrain
    {
        const float Choke = 60f, Wide = 48f, Far0 = 9.5f; DeadArcs arcs; float choked; bool inhales; internal override float Shy { get { return 3.5f; } }
        internal override void Setup() { arcs = new DeadArcs(Me); On("do_bark", "strike", Bark); On("do_bite", new PitBlow { Damage = 10f, Reach = 1.9f, Arc = 55f, Push = 5f }); Contact = new PitBlow { Damage = 12f, Radius = .5f, Push = 6f }; Stagger = 0f; Me.TurnRate = 300f; Guts = PitBit.Ring; GutsInk = DeadShots.Violet; }
        internal override void Gone() { arcs.Gone(); }
        void Bark() { var at = Me.Pos; arcs.Add(at, Me.Yaw, Wide, 13f, Far0, 12f, false, DeadShots.Violet, 10f, PitPain.Noise, true); if (!Run.Quiet) { Run.Shake(Me.Pos, .6f); Fx.Pop(PitBit.Ring, Me.Middle + Me.Front * .5f, .4f, 3f, .25f, DeadShots.Violet); } }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); yield return Approach(5.5f, 5f, 1.1f); if (T == null) { yield return .3f; yield break; } bool close = Far < 2.6f && Chance(.6f); yield return Claim(close, 5f, 2.5f); if (!Turn) yield break;
            if (close || Far < 1.8f) { yield return Approach(1.7f, 1f, 1.4f); yield return Strike("bite"); Free(); yield return Circle(4.5f, Rnd(.6f, 1.2f), 1f); yield break; }
            // Breathes in: everything loose flies toward it, the cone is bare.
            choked = 0f; inhales = true; Hold(PitMood.Open, true); Me.Act("inhale", 1f, true); for (float t = 0f; t < 1.1f * Run.Level.Tell; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } yield return Tell("tell_bark", false); inhales = false; yield return Do("do_bark"); Hold(PitMood.Open, false); Free(); yield return Rest(Rnd(.5f, .9f)); if (Chance(.5f)) yield return Pounce();
        }
        IEnumerator Pounce() { if (Far > 2.5f && Far < 7f && SeesT) { yield return Tell("tell_bite"); var way = PitNav.Flat(Goal - Me.Pos); yield return Leap(Me.Pos + Vector3.ClampMagnitude(way, 5f), .6f, .55f, true); yield return Do("do_bite"); } yield return Rest(.6f); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (inhales && Me.Is(PitMood.Open) && amount < Me.Hp) { choked += amount; if (choked >= Choke) { inhales = false; Me.Rethink(Hiccup()); } } return amount; }
        IEnumerator Hiccup() { Hold(PitMood.Open, true); Me.Act("hurt", .6f); yield return Still(.4f); for (int i = 0; i < 3; i++) { Me.Act("taunt", 1.8f); yield return Still(.7f); } Hold(PitMood.Open, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.2f : Aside(by) > 120f ? 1f : .6f; }
        internal override void Frame(float dt) { arcs.Step(dt); if (Run.Quiet || !Doing("inhale") && !Doing("tell_bark")) return; if ((suck += dt) < .05f) return; suck = 0f; var mouth = Me.Middle + Me.Front * .4f; var from = mouth + Quaternion.Euler(Fx.R(-20, 20), Me.Yaw + Fx.R(-50, 50), 0) * Vector3.forward * Fx.R(2f, 4.5f); Fx.Line(from, Vector3.Lerp(from, mouth, .5f), .07f, .16f, Fade(DeadShots.Violet, .8f)); }
        float suck;
    }

    /// <summary>THE BOUNCER: a gorilla behind a shield, on the list or not. The question: how do I get past the shield? The answer: he turns like a truck; run round him, or two of you stand on both sides; the back is soft, and enough hits on the hinge drop the shield.</summary>
    internal sealed class Bouncer : DeadBrain
    {
        const float Hinge = 170f; float hinge, behind; internal override float Shy { get { return 4.5f; } }
        internal override void Setup()
        {
            On("do_slam", new PitBlow { Damage = 11f, Reach = 3.2f, Arc = 60f, Push = 9f, Stoppable = false }); On("do_slam", "strike", () => Run.Hazards.Ring(Me.Pos + Me.Front * 1.2f, 7.5f, 7f, 5f, 4f, DeadShots.Gold)); On("do_rope", "strike", Rope); Contact = new PitBlow { Damage = 12f, Radius = 1.2f, Push = 10f, Stoppable = false }; On("do_shieldrush", Contact, "none"); Stagger = 0f; Me.TurnRate = 52f; Guts = PitBit.Spark; GutsInk = DeadShots.Gold; GutsCount = 26;
        }
        void Rope() { if (!Run.Quiet) Fx.Line(Me.Rig.Point("hand"), Me.Aim, .09f, .3f, DeadShots.Red); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(b.Feet - Me.Pos); if (d.magnitude > 9f || Vector3.Angle(d, Me.Front) > 13f || !Run.Floor.Clear(Me.Middle, b.Chest)) continue; Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 55f, Pull = 3.2f, Near = 2f, Damage = 2f, Every = 1f, Most = 2.4f }); } }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); if (T == null) { yield return .3f; yield break; } float off = Vector3.Angle(Me.Front, PitNav.Flat(Goal - Me.Pos)); if (off > 100f) { yield return Turnabout(); yield break; }
            bool eager = Run.Level.Melee > 1; if (Far > 4.5f && Far < (eager ? 22f : 10f) && SeesT && off < 25f && Chance(eager ? Far > 8.6f ? .8f : .5f : .35f)) { yield return Claim(true, 5f, 1f); if (Turn) { yield return Tell("tell_shieldrush", false, true); yield return Charge(eager ? 7.4f + Mathf.Clamp(Far - 6f, 0f, 8f) * .5f : 7.4f, 2.2f, eager ? 26f : 14f, "do_shieldrush", 3f); Free(); if (Crashed) { yield return Fallen(2.4f); yield break; } yield return Still(.9f); } yield break; }
            if (Far > 3.4f && Far < 8.6f && SeesT && off < 20f && Chance(.65f)) { yield return Strike("rope", false); yield return Still(1.2f); /* time to tear yourself loose: then there is no slam */ if (Far < 3.4f && Grips) yield return Strike("slam", false); yield return Still(.7f); yield break; }
            if (Far < 3f && off < 45f) { yield return Claim(true, 3f, .6f); if (Turn) { yield return Strike("slam", false, 1f, false); Free(); yield return Still(1.1f); } yield break; }
            Me.Act("guard", 1f, true); for (float t = 0f; t < 1.2f && T != null && Far > 2.6f; t += Dt) { if (Vector3.Angle(Me.Front, PitNav.Flat(Goal - Me.Pos)) < 50f) Me.Walk(Goal, eager && Far > 6f ? 1.5f : .8f); Me.Face(Goal); yield return null; } Me.Rest(); yield return null;
        }
        /// <summary>Somebody is behind him. He looks over the wrong shoulder first.</summary>
        IEnumerator Turnabout() { Me.Act("turn", 1f, true); yield return Still(.35f); float want = 0f; for (float t = 0f; t < 1.6f && T != null; t += Dt) { want = Vector3.Angle(Me.Front, PitNav.Flat(Goal - Me.Pos)); if (want < 60f) break; Me.Face(Goal); yield return null; } Me.Rest(); if (Far < 3f && Chance(.35f)) yield return Strike("slam", false); }
        IEnumerator Fallen(float seconds) { Hold(PitMood.Open, true); hinge = 0f; Me.Act("stun", 1f, true); if (!Run.Quiet) Me.Say("_hinge"); yield return Still(seconds); Me.Rest(); Hold(PitMood.Open, false); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!Me.Is(PitMood.Open) && amount < Me.Hp && (OnWeak(at) || pain == PitPain.Bash)) { hinge += OnWeak(at) ? amount : amount * 1.5f; /* four good swings of the mic against the door and he drops it */ if (hinge > Hinge) Me.Rethink(Fallen(5f)); } return amount; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Me.Is(PitMood.Open)) return pain == PitPain.Shot ? .85f : 1.35f; float a = Aside(by); bool weak = shape >= 0 && Me.Model.Hits[shape].Kind == PitHitKind.Weak; return a > 115f ? 1.4f : a > 65f ? 1f : weak ? 1f : pain == PitPain.Shock ? .6f : pain == PitPain.Bash ? .4f : .25f; } /* a door of steel: it conducts, and it dents */
        internal override void Frame(float dt) { KeepIn(); }
        internal override void Began(string clip) { if (Run.Quiet) return; if (clip == "tell_shieldrush") Fx.Lane(Run.OnFloor(Me.Pos), Me.Yaw, 2.2f, Mathf.Clamp(Far + 3f, 8f, 20f), .75f, new Color(1f, .25f, .15f)); if (clip == "turn") Me.Say("_turn", .9f); }
    }

    /// <summary>THE LEVELS: five bars of light that are also the cover. The question: which one is up, and when? The answer: they rise one after another, two beats apart; the port of a bar is open only while it stands, so hit the wave where it is.</summary>
    internal sealed class Levels : DeadBrain
    {
        const int Wave = 12; int Index { get { return Mathf.Max(0, Me.Variant - 1); } } static readonly Color[] inks = { new Color(.4f, 1f, .3f), new Color(.8f, 1f, .25f), new Color(1f, .9f, .25f), new Color(1f, .6f, .2f), new Color(1f, .3f, .35f) };
        internal override float Shy { get { return 6f; } } internal override bool Worth { get { return Me.Is(PitMood.Open); } }
        internal override void Setup() { Rooted = true; Fireproof = true; Stagger = 0f; Me.Heft = 12f; Me.TurnRate = 200f; On("do_shoot", DeadShots.Level, "port"); On("rise", new PitBlow { Damage = 4f, Reach = 1.5f, Arc = 180f, Push = 6f, Lift = 1f, Stoppable = false }, "strike"); GutsInk = inks[Index % 5]; Guts = PitBit.Band; }
        int Left { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == Me.Kind) n++; return n; } }
        protected override IEnumerator Enter() { Down(); yield return null; } void Down() { Hold(PitMood.Safe, true); Hold(PitMood.Open, false); Me.Act("down", 1f, true); }
        protected override IEnumerator Life()
        {
            bool last = Left <= 1; int wave = last ? 6 : Wave; Down(); double mine = Math.Floor(Beat / wave) * wave + (last ? 0 : Index * 2); while (Until(mine) < .15f) mine += wave; yield return Till(mine);
            yield return Do("rise", last ? 1.6f : 1f); Hold(PitMood.Safe, false); Hold(PitMood.Open, true); Me.Act("up", 1f, true); if (T != null && SeesT) { yield return StrikeOn("shoot", mine + (last ? 2 : 3), true, true, "fire"); Me.Act("up", 1f, true); } yield return Till(mine + (last ? 4 : 5) + .5); Hold(PitMood.Open, false); yield return Do("sink", last ? 1.6f : 1f);
        }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return Me.Is(PitMood.Open) ? base.Skin(shape, kind == PitHitKind.Armor ? PitHitKind.Body : kind) : PitHitKind.Armor; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1f : 0f; }
        internal override void Frame(float dt) { Me.Rig.Tint = Color.Lerp(Color.white, inks[Index % 5], .55f); Me.Rig.Glow = Me.Is(PitMood.Open) ? 1.6f : .7f; }
    }
}
#endif
