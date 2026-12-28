#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>GHOSTWRITER: works through walls and signs nothing. The question: how do I hit what is not there? The answer: it has to be solid to write; go for it while the circle grows round you, and the sentence is never finished.</summary>
    internal sealed class GhostWriter : DeadBrain
    {
        const float Circle0 = 1.75f, Spoil = .24f; float spoiled; bool writes; internal override float Shy { get { return 3.5f; } }
        internal override void Setup() { On("do_write", "strike", () => Run.Hazards.Blast(Run.OnFloor(Me.Aim) + Vector3.up * .1f, Circle0, .45f, 17f, 6f, DeadShots.Violet, PitPain.Ink, false, null, "ghostwriter_circle")); Contact = new PitBlow { Damage = 13f, Radius = .55f, Push = 5f }; On("do_stab", Contact, "none"); Me.Flying = true; Stagger = 0f; Guts = PitBit.Drop; GutsInk = new Color(.2f, .15f, .4f); }
        protected override IEnumerator Enter() { Ghost(true); yield return Still(.3f); }
        void Ghost(bool on) { Hold(PitMood.Hidden, on); Hold(PitMood.Air, on); if (on) Me.Act("fade", 1f, true); }
        protected override IEnumerator Life()
        {
            Ghost(true); if (T == null) { yield return .3f; yield break; } float side = Rnd(0f, 360f), far = Rnd(3f, 4.6f); Vector3 at; bool ok = SpotRound(T, far, Rnd(-110f, 110f), out at); if (!ok) at = Goal + Quaternion.Euler(0, side, 0) * Vector3.forward * 2f;
            for (float t = 0f; t < 3.5f; t += Dt) { var d = at + Vector3.up * .25f - Me.Pos; if (d.magnitude < .25f) break; Me.Pos += Vector3.ClampMagnitude(d.normalized * 4.6f * Dt, d.magnitude); Me.Vel = d.normalized * 4.6f; if (T != null) Me.Face(T.Feet); yield return null; } Me.Vel = Vector3.zero;
            yield return Claim3(); if (!Turn) yield break; Ghost(false); yield return Do("solid", 1.6f); if (Far > 2.2f && Chance(.35f)) { yield return Stab(); yield break; }
            spoiled = 0f; writes = true; Hold(PitMood.Open, true); yield return Tell("tell_write", false, false); int c = Me.Model.Clip("tell_write"); var aim = T != null ? T.Feet : Goal; if (T != null && Chance(.5f)) { var ahead = aim + Vector3.ClampMagnitude(PitNav.Flat(T.Velocity), 5f) * (1.2f * Run.Level.Lead); if (Run.Floor.Nav.Walkable(ahead, .6f)) aim = ahead; } /* half of them stand where you are going */ Me.Act("tell_write", c < 0 ? 1f : Me.Model.Clips[c].Seconds / (1.05f * Run.Level.Tell), true, aim); for (float t = 0f; t < 1.05f * Run.Level.Tell; t += Dt) yield return null; writes = false; yield return Do("do_write", 1f, aim); Free(); yield return Rest(Rnd(.5f, .9f)); Hold(PitMood.Open, false);
        }
        IEnumerator Claim3() { Turn = false; for (float t = 0f; t < 1.5f; t += Dt) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } yield return null; } }
        /// <summary>Dives nib first, and the nib sticks in the floor.</summary>
        IEnumerator Stab() { yield return Tell("tell_stab"); var to = Ahead(8f, .5f); var from = Me.Pos; var way = PitNav.Flat(to - from); var end = from + Vector3.ClampMagnitude(way + way.normalized * .6f, 5f); end.y = Run.OnFloor(end + Vector3.up).y; if (!Run.Floor.Nav.Walkable(end, 1f)) end = from; Me.Act("do_stab", 1f, true, to); Hold(PitMood.Hot, true); Hold(PitMood.Air, true); for (float t = 0f; t < .45f; t += Dt) { float k = t / .45f; Me.Pos = Vector3.Lerp(from, end, k) + Vector3.up * .5f * Mathf.Sin(k * Mathf.PI); yield return null; } Me.Pos = end; Hold(PitMood.Hot, false); Hold(PitMood.Air, false); Free(); Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(1.7f); Me.Rest(); Hold(PitMood.Open, false); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (writes && amount < Me.Hp && (spoiled += amount) > Me.Most * Spoil) { writes = false; Me.Rethink(Blot()); } return amount; }
        IEnumerator Blot() { Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(1.5f); Me.Rest(); Hold(PitMood.Open, false); }
        /// <summary>The circle it writes: drawn stroke by stroke with letters in it.</summary>
        internal override void Frame(float dt)
        {
            Me.Rig.Tint = Me.Is(PitMood.Hidden) ? new Color(.35f, .3f, .6f) : Color.white; Me.Rig.Glow = Me.Is(PitMood.Hidden) ? 1.8f : 1f; if (Run.Quiet || !Doing("tell_write") || (pen += dt) < .035f) return; pen = 0f; angle += 47f; var on = Run.OnFloor(Me.Aim) + Vector3.up * .05f; var a = on + Quaternion.Euler(0, angle, 0) * Vector3.forward * Circle0; var b = on + Quaternion.Euler(0, angle + 47f, 0) * Vector3.forward * Circle0; Fx.Line(a, b, .13f, .35f, DeadShots.Violet, PitBit.Band); Fx.Line(Me.Rig.Point("nib"), a, .03f, .06f, Color.white); Fx.Flat(PitBit.Swirl, on, .4f, .7f, .3f, Fade(DeadShots.Violet, .7f));
        }
        float pen, angle; internal override void Began(string clip) { if (Run.Quiet) return; if (clip == "tell_write") { Me.Say("_write", .9f); Fx.Warn(Run.OnFloor(Me.Aim), Circle0, 1.5f, DeadShots.Violet); } if (clip == "fade" || clip == "solid") Me.Say("_" + clip, .8f); }
        internal override void Stopped(PitBody by) { }
    }

    /// <summary>What CEASE and DESIST share: they are one firm. Both live: each has its own objection. One gone: the other loses its nerve, but it hurries.</summary>
    internal abstract class Lawyer : DeadBrain
    {
        const float Knee = .52f; bool speaks; protected abstract string Other { get; } PitFoe other; float linked = 9f; Action<PitFx> beam; bool alone; readonly Dictionary<PitBody, float> burned = new Dictionary<PitBody, float>(); internal override float Shy { get { return 4f; } }
        protected PitFoe Partner { get { if (other == null || other.Dead) { other = null; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == Other) other = f; } return other; } }
        protected abstract bool Objects(PitPain pain);
        internal override void Setup()
        {
            On("do_gavel", new PitBlow { Damage = 10f, Reach = 3f, Arc = 60f, Push = 8f, Stoppable = false }); On("do_gavel", "strike", () => Run.Hazards.Ring(Me.Pos + Me.Front * 1.6f, 7f, 8f, 6f, 4f, DeadShots.Red)); On("do_papers", DeadShots.Papers, "mouth", 5, 64f); Contact = new PitBlow { Damage = 10f, Radius = 1.1f, Push = 8f, Stoppable = false }; On("do_stamp", Contact, "none"); Stagger = 0f; Me.TurnRate = 200f; Guts = PitBit.Confetti; GutsInk = DeadShots.Paper; GutsCount = 40; if (!Run.Quiet) { beam = Beam; Run.Fx.Extra += beam; }
        }
        internal override void Gone() { if (beam != null) Run.Fx.Extra -= beam; }
        protected override IEnumerator Life()
        {
            linked += 2f; speaks = false; bool lone = Partner == null; if (!lone && ((Lawyer)Partner.Brain).speaks) { if (Far > 5f && SeesT && Run.Level.Ranged > 1 && Chance(.4f)) { yield return Claim(false, 6f, .6f); if (Turn && SeesT) yield return Strike("papers", true); Free(); } /* somebody who keeps away hears from both */ yield return Circle(4.6f, Rnd(.6f, 1.1f), .7f); yield break; } speaks = true; if (lone && !alone) { alone = true; Hold(PitMood.Fast, true); yield return Do("taunt"); } if (T == null) { yield return .3f; yield break; }
            if (!lone && linked > 16f && Ready && ((Lawyer)Partner.Brain).Ready) { linked = 0f; ((Lawyer)Partner.Brain).Join(); yield return Link(); yield break; }
            float roll = Rnd(0f, 1f); if (Far > 5f && roll < .55f) { yield return Claim(false, 6f, 1f); if (Turn && SeesT) yield return Strike("papers", true); Free(); yield return Rest(Rnd(.8f, 1.4f) * Mathf.Max(.9f, Run.Level.Tell)); yield break; }
            if (Far > 3.2f && roll < .8f) { yield return Claim(true, 5f, 1.5f); if (Turn) yield return Stamp(); Free(); yield return Still(1.3f); yield break; }
            yield return Approach(2.7f, 2.4f, 1f); yield return Claim(true, 3.4f, 1.4f); if (!Turn) yield break; if (Far < 3.4f) { yield return Strike("gavel", false); yield return Still(1.3f); } Free(); yield return Circle(4f, Rnd(1f, 1.8f), .8f);
        }
        bool Ready { get { return !Me.Dead && T != null && !Attacking && !Me.Is(PitMood.Air); } } void Join() { linked = 0f; Me.Rethink(Link()); }
        IEnumerator Stamp() { yield return Tell("tell_stamp", false); var to = Ahead(9f, .55f); to.y = Goal.y; var d = to - Me.Pos; yield return Leap(Me.Pos + Vector3.ClampMagnitude(d, 7.5f), 1.7f, .68f, false, "do_stamp"); Me.Act("guard", 1f); yield return null; }
        /// <summary>They reach for each other and walk round you with a line of light at knee height between them.</summary>
        IEnumerator Link()
        {
            yield return Tell("tell_link", false); Me.Act("do_link", 1f, true); float side = string.CompareOrdinal(Me.Kind, Other) < 0 ? 1f : -1f; for (float t = 0f; t < 5f && Partner != null && T != null; t += Dt) { var across = PitNav.Flat(Me.Pos - Partner.Pos); if (across.sqrMagnitude < .1f) across = Vector3.right * side; var way = Quaternion.Euler(0, 26f, 0) * across.normalized; var spot = Goal + way * 3.6f; Me.Walk(spot, 1.5f); Me.Face(Partner.Pos); if (!Doing("do_link")) Me.Act("do_link", 1f, true); yield return null; }
            Me.Rest(); yield return Still(.5f);
        }
        bool Linked { get { return !Me.Dead && Doing("do_link") && Partner != null && Partner.Rig.Action == "do_link" && string.CompareOrdinal(Me.Kind, Other) < 0; } }
        static float Off(Vector3 p, Vector3 a, Vector3 b) { p.y = a.y = b.y = 0f; var d = b - a; float k = Mathf.Clamp01(Vector3.Dot(p - a, d) / Mathf.Max(.01f, d.sqrMagnitude)); return Vector3.Distance(p, a + d * k); }
        internal override void Frame(float dt)
        {
            KeepIn(); if (!Linked) return; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; float last; if (burned.TryGetValue(b, out last) && Me.Age - last < 1.2f) continue; if (Off(b.Feet, Me.Pos, Partner.Pos) > .3f) continue; burned[b] = Me.Age; if (b.Feet.y - Me.Pos.y > Knee * .6f) { Run.Dodged(b); continue; } b.Hurt(7f, Me.Middle, PitPain.Shock, Vector3.up * 2f); }
        }
        internal override float Due(PitBody b, out bool low)
        {
            low = true; if (!Linked) return 99f; float off = Off(b.Feet, Me.Pos, Partner.Pos); float last; if (burned.TryGetValue(b, out last) && Me.Age - last < 1.2f) return 99f; return off < .75f ? Mathf.Max(0f, off - .3f) / 3f : 99f;
        }
        void Beam(PitFx fx) { if (!Linked) return; var a = Me.Pos + Vector3.up * Knee; var b = Partner.Pos + Vector3.up * Knee; var up = Vector3.up * (.05f + .02f * Mathf.Sin(Me.Age * 40f)); fx.Quad(a - up * 2.4f, a + up * 2.4f, b + up * 2.4f, b - up * 2.4f, PitBit.Band, Fade(DeadShots.Red, .8f)); fx.Quad(a - up, a + up, b + up, b - up, PitBit.Band, Color.white); a.y = b.y = Me.Pos.y + .03f; var w = Vector3.Cross(Vector3.up, b - a).normalized * .22f; fx.Quad(a - w, a + w, b + w, b - w, PitBit.Streak, Fade(DeadShots.Red, .55f)); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (!Objects(pain)) return 1f; bool lone = Partner == null; if (!lone && !Run.Quiet && Me.Age - denied > .5f) { denied = Me.Age; Me.Say("_deny"); Fx.Pop(PitBit.Disc, Me.Middle + Me.Front * 1.3f + Vector3.up * .5f, 1.3f, .9f, .35f, Fade(DeadShots.Red, .85f)); } return lone ? .6f : 0f; } float denied;
        internal override void Began(string clip) { if (Run.Quiet) return; if (clip == "tell_link") Me.Say("_link", .9f); if (clip == "do_stamp") Fx.Warn(Run.OnFloor(Me.Aim), 1.7f, .68f, new Color(1f, .25f, .15f)); if (clip == "guard") { Run.Shake(Me.Pos, .5f); Fx.Dust(Me.Pos, 1.5f, new Color(.9f, .88f, .95f, .7f)); Fx.Flat(PitBit.Disc, Me.Pos, 1.8f, 1.8f, 1.6f, Fade(DeadShots.Red, .5f)); } }
    }

    /// <summary>CEASE: objects to everything that is fired. The question for the pair: who gets what? The answer: the blade for CEASE, the gun for DESIST; and jump the line between them.</summary>
    internal sealed class Cease : Lawyer { protected override string Other { get { return "desist"; } } protected override bool Objects(PitPain p) { return p == PitPain.Shot || p == PitPain.Shock || p == PitPain.Fire || p == PitPain.Noise; } }
    /// <summary>DESIST: objects to everything that touches him.</summary>
    internal sealed class Desist : Lawyer { protected override string Other { get { return "cease"; } } protected override bool Objects(PitPain p) { return p == PitPain.Bash || p == PitPain.Cut; } }
}
#endif
