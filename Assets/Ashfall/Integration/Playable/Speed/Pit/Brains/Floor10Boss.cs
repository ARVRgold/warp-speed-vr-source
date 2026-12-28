#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains { static partial void Floor10(Dictionary<string, Func<PitBrain>> table); }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// VACUUM TUBE, a robot that cleans up, with a crown of five radio valves. The question: how do you stop something thirteen meters wide? The answer: let it run into the wall, and break its valves while they glow,
    /// for only then the caps are down. In the end it is tired, and one can ride it.
    /// </summary>
    internal sealed class VacuumTube : SkyBoss
    {
        internal const float Wide = 5.6f, Round = 14.2f; const int All = 5; internal int Bits; readonly float[] sum = new float[All + 1]; internal bool Asleep, Tamed, Riding; internal override bool Dozes { get { return Asleep || Tamed; } } internal Vector3 Home; readonly PitBlow ram = new PitBlow { Damage = 13f, Push = 9f, Radius = 4.6f, High = 2.6f, Stoppable = false, Sound = "thump" };
        Vector3 go; float tick, dust, pull; int turn; internal override float Shy { get { return 9f; } } internal override bool Thing { get { return Tamed; } } internal override bool Worth { get { return !Tamed && base.Worth; } } internal override string[] Brood { get { return new[] { "dustbunny" }; } }
        internal int Broken { get { int n = 0; for (int i = 1; i <= All; i++) if ((Bits & 1 << i) != 0) n++; return n; } } bool Bare { get { return Doing("tellbolt") || Doing("bolt") || Doing("over") || Doing("crash") || Doing("stuck"); /* against the wall its tubes glow, too: that is what the wall is for */ } }
        internal override void Setup()
        {
            Drives = Fireproof = true; Stagger = 0f; Me.Heft = 60f; Me.TurnRate = 95f; Guts = PitBit.Fluff; GutsInk = HomeShots.Dusty; GutsCount = 60; Linger = .8f; ContactEvery = 1.2f; Home = Me.Pos; var spin = new PitBlow { Damage = 10f, Reach = 11f, Arc = 180f, High = 1f, Push = 7f, Stoppable = false }; On("spin", spin); On("spin", "strike", () => { if (Run.Quiet) return; Fx.Flat(PitBit.Ring, Me.Pos + Vector3.up * .1f, 5f, 24f, .4f, HomeShots.Gold); Run.Sound.Play("klepto_do_snatch", Me.Pos, 1f); });
            On("spit", "fire", () => { int n = Me.ShotCount % 3; Shoot(HomeShots.Fur, "mouth", Me.Aim + Quaternion.Euler(0f, n * 120f + Me.Yaw, 0f) * Vector3.forward * (n == 0 ? 0f : 2.6f)); }); On("bolt", "fire", Lightning); On("crash", "hit", () => { if (Run.Quiet) return; Run.Shake(Me.Pos, 1.6f); Run.Sound.Play("thump", Me.Pos, 1f); Fx.Dust(Me.Pos + Me.Front * 5f, 3f, new Color(.7f, .66f, .74f, .8f)); Fx.Sparks(Me.Rig.Point("mouth"), -Me.Front, 26, HomeShots.Gold, 9f); });
        }
        internal override void Began(string clip) { Contact = clip == "charge" ? ram : null; if (clip == "spin" || clip == "charge" || clip == "spit" || clip == "bolt") Me.Say("_do"); if (clip == "tellcharge" && !Run.Quiet) Fx.Lane(Run.OnFloor(Me.Pos + Vector3.up), Me.Yaw, Wide * 2f, 34f, 1.5f, new Color(1f, .25f, .15f)); }
        internal override void News(int state) { int fresh = state & 0x3e & ~Bits; Bits = state & 0x3e; if ((state & 64) != 0 && !Tamed) Tamed = true; Riding = (state & 128) != 0; for (int i = 1; i <= All; i++) if ((fresh & 1 << i) != 0) { Vector3 at = Me.Rig.Point("valve" + i); Me.Rig.Hide("valve" + i); if (Run.Quiet) continue; Run.Boom(at, 1.5f, HomeShots.Gold, "shirtgun_burst"); Fx.Sparks(at, Vector3.up, 30, HomeShots.Volt, 10f); } }
        protected override int State { get { return Bits | (Tamed ? 64 : 0) | (Riding ? 128 : 0); } } internal void Ride(bool on) { Riding = on; Share(State); }
        /// <summary>Tamed it no longer shoves anybody, so nobody would be kept out of it: while nobody rides, no eyes get into its body.</summary>
        internal override bool Bulk(int i, out Vector3 at, out float r) { at = Me.Pos; r = 6.9f; return i == 0 && Tamed && !Riding; }

        // ---- it rolls: straight ahead, never into the wall further than its bumper
        internal override void Drive(float dt)
        {
            if (Me.Dead) return; var step = go * dt; step.y = 0f; var to = Me.Pos + step; var off = PitNav.Flat(to - Home); if (off.magnitude > Round) { to = Home + off.normalized * Round; if (Contact != null) Me.Bumped = true; } to.y = Home.y; Me.Pos = to;
        }
        IEnumerator Roll_(Func<Vector3> to, float near, float most, float speed) { for (float t = 0f; t < most; t += Dt) { var d = PitNav.Flat(to() - Me.Pos); if (d.magnitude < near) break; go = Vector3.MoveTowards(go, d.normalized * speed * Mathf.Clamp01(Vector3.Dot(d.normalized, Me.Front) + .2f), 14f * Dt); Me.Face(Me.Pos + d); if (!Doing("move")) Me.Rig.SetBase("move"); yield return null; } go = Vector3.zero; }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            go = Vector3.zero; if (Asleep || Tamed || T == null) { yield return .2f; yield break; } turn++; bool eager = Eager && (Broken >= 1 || Me.Share < .85f); var way = PitNav.Flat(T.Feet - Me.Pos); if (way.magnitude > 15f) yield return Roll_(() => T == null ? Me.Pos : T.Feet, 12f, 1.6f, 5f); if (T == null) yield break;
            int what = turn % 5; if (what == 4 && way.magnitude > 13f) what = 0; if (what == 0 || what == 3 && !eager) { yield return Charge_(); if (eager && T != null && !Crashed) yield return Charge_(); } else if (what == 1) { yield return Spin_(); } else if (what == 2) { yield return Bolt_(); } else if (what == 3) { yield return Suck_(); } else { yield return Spin_(); yield return Bolt_(); }
            yield return Rest(Easy9 ? 1.8f : eager ? .5f : .8f);
        }
        bool Easy9 { get { return Run.Level.Melee == 1; } }
        IEnumerator Charge_()
        {
            for (float t = 0f; t < 1.4f && T != null && Vector3.Angle(Me.Front, PitNav.Flat(T.Feet - Me.Pos)) > 7f; t += Dt) { Me.Face(T.Feet); yield return null; } if (T == null) yield break; float yaw = Me.Yaw; float want = Mathf.Max(1.1f, 1.5f * Run.Level.Tell); int c = Me.Model.Clip("tellcharge"); Me.Say("_tell"); Me.Act("tellcharge", Me.Model.Clips[c].Seconds / want, true, T.Chest); Hold(PitMood.Hot, true); for (float t = 0f; t < want; t += Dt) { Me.FaceNow(yaw); if (t > want - .34f && t - Dt <= want - .34f) Run.Glint(Me, "mouth", false); yield return null; } Hold(PitMood.Hot, false);
            Me.Act("charge", 1f, true); Hold(PitMood.Hot, true); Me.Bumped = false; Crashed = false; float v = 3f; for (float t = 0f; t < 3.4f; t += Dt) { v = Mathf.MoveTowards(v, 11.5f, 16f * Dt); Me.FaceNow(yaw); go = Me.Front * v; yield return null; if (Me.Bumped) { Crashed = true; break; } } go = Vector3.zero; Me.Bumped = false; Hold(PitMood.Hot, false);
            if (!Crashed) { Me.Rest(); yield break; } Hold(PitMood.Open, true); yield return Do("crash"); Me.Act("stuck", 1f, true); yield return Still(3.4f); Hold(PitMood.Open, false); yield return Do("free");
            for (float t = 0f; t < 1.2f; t += Dt) { go = PitNav.Flat(Home - Me.Pos).normalized * 3.6f; yield return null; } go = Vector3.zero;
        }
        IEnumerator Spin_() { yield return Wind("tellspin", 1.1f, false, true, "crown"); /* half as fast as drawn: three jumps with room to land in between */ yield return Do("spin", .5f); }
        IEnumerator Suck_() { yield return Wind("tellsuck", .9f, false, true, "mouth"); Me.TurnRate = 40f; Me.Act("suck", 1f, true); for (float t = 0f; t < 2.6f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Me.TurnRate = 95f; if (T == null) { Me.Rest(); yield break; } yield return Wind("tellspit", .8f, false, true, "mouth"); yield return Do("spit", .8f, Ahead(HomeShots.Fur.Speed, .6f)); }
        IEnumerator Bolt_()
        {
            float want = Mathf.Max(1.2f, 1.9f * Run.Level.Tell); Me.Say("_tell"); Me.Act("tellbolt", 1.1f / want, true, T.Chest); Hold(PitMood.Open, true); for (float t = 0f; t < want; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Run.Glint(Me, "crown", false); yield return Do("bolt", 1f, T != null ? T.Feet + PitNav.Flat(T.Velocity) * (.4f * Run.Level.Lead) : Me.Aim); Me.Act("over", 1f, true); yield return Still(2.8f); Hold(PitMood.Open, false); Me.Rest();
        }
        /// <summary>Three places, one where somebody goes; the marks lie there for nine tenths of a second.</summary>
        void Lightning()
        {
            var crown = Me.Rig.Point("crown"); int n = Broken >= 3 || !Eager ? 2 : 3; for (int i = 0; i < n; i++) { var at = Me.Aim + (i == 0 ? Vector3.zero : Quaternion.Euler(0f, i * 150f + Me.Yaw, 0f) * Vector3.forward * 4.4f); var to = at; if (at.y > Home.y + 2.6f) Run.Hazards.Burst(at + Vector3.up, 2.4f, .95f, 11f, 5f, PitPain.Shock, HomeShots.Volt, "jelly_zap"); else Run.Hazards.Blast(at, 2.3f, .95f + i * .12f, 11f, 5f, HomeShots.Volt, PitPain.Shock, true, p => Strike_(crown, p), "jelly_zap"); if (!Run.Quiet) Fx.Line(crown, crown + Vector3.up * 4f + Fx.Sphere(), .3f, .3f, HomeShots.Volt); }
        }
        void Strike_(Vector3 crown, Vector3 at) { if (Run.Quiet) return; var top = at + Vector3.up * 14f; var prior = top; for (int i = 1; i <= 8; i++) { var p = Vector3.Lerp(top, at, i / 8f) + (i == 8 ? Vector3.zero : Fx.Sphere() * .7f); Fx.Line(prior, p, .3f, .3f, HomeShots.Volt); Fx.Line(prior, p, .12f, .34f, Color.white); prior = p; } }
        protected override PitHitKind Hide(int shape, PitHitKind kind) { base.Hide(shape, kind); if (shape >= 0 && shape < All) return Bare && (Bits & 1 << shape + 1) == 0 ? PitHitKind.Weak : PitHitKind.Body; if (shape >= All && shape < 2 * All) return PitHitKind.Body; return kind; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Doing("over") ? 1.1f : Bare ? 1f : Doing("stuck") ? .9f : .6f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Tamed) return 0f; if (amount <= 0f) return amount; if (!Bare) { /* a tube one can see counts half at any time */ int q = Closest(at, "valve", All, Bits, 1.3f); if (q > 0) { sum[q] += amount * .5f; if (sum[q] >= Me.Most * .075f) { Share(State | 1 << q); return amount + Me.Most * .055f; } } return amount; } int k = ShapeAt(at, 1.2f) + 1; if (k < 1 || k > All || (Bits & 1 << k) != 0) k = by >= 0 && Fake(Run.Bodies[by]) ? Closest(at, "valve", All, Bits, 9f) : Closest(at, "valve", All, Bits, 1.3f); if (k == 0) return amount; sum[k] += amount; if (sum[k] < Me.Most * .075f) return amount; Share(State | 1 << k); return amount + Me.Most * .055f;
        }
        internal override bool LastStand(int by) { if (Tamed) return true; Tamed = true; Me.Hp = 1f; go = Vector3.zero; Hold(PitMood.Safe, true); Hold(PitMood.Open, false); Share(State); Me.Rethink(Tame()); return true; }
        IEnumerator Tame() { Me.Act("over", 1f, true); yield return Still(2.4f); Me.Act("purr", 1f, true); while (true) yield return null; }
        internal void Rolls(Vector3 v, float yaw) { go = v; Me.FaceNow(yaw); }
        internal override float Due(PitBody b, out bool low)
        {
            low = true; if (!Doing("spin") || PitNav.Flat(b.Feet - Me.Pos).magnitude > 11.8f) return 99f; float t = Me.Rig.ActionTime, best = 99f; foreach (float at in new[] { .35f, .8f, 1.25f }) if (at > t) best = Mathf.Min(best, (at - t) / .5f); return best;
        }
        internal override void Frame(float dt)
        {
            Repeat(dt); if (Me.Dead) return; if (Doing("suck")) { var mouth = Me.Rig.Point("mouth"); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(mouth - b.Feet); float far = d.magnitude; if (far > 21f || Vector3.Angle(Me.Front, -d) > 38f || b.Feet.y > Home.y + 2.4f) continue; Shove(b, d.normalized * ((b is PitSelf ? 13f : 7f) * Mathf.Lerp(1f, .45f, far / 21f)) * dt); if (far < 2.6f && (pull -= dt) <= 0f) { pull = .8f; b.Hurt(9f * Me.Might, mouth, PitPain.Bash, -d.normalized * 10f); } } if (Run.Host) foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "dustbunny" && PitNav.Flat(f.Pos - mouth).magnitude < 2.4f) Run.Kill(f, -1, Vector3.up); }
            if (Run.Quiet) return; if (Doing("suck") && (tick -= dt) < 0f) { tick = .03f; var m = Me.Rig.Point("mouth"); var from = m + Quaternion.Euler(0f, Fx.R(-34f, 34f), 0f) * Me.Front * Fx.R(6f, 18f) + Vector3.up * Fx.R(-.6f, 1.4f); Fx.Line(from, Vector3.Lerp(from, m, .35f), .07f, .3f, new Color(.9f, .92f, 1f, .7f)); }
            if (Bare) for (int i = 1; i <= All; i++) if ((Bits & 1 << i) == 0 && ((int)(Me.Age * 6f) + i) % All == 0) { Beacon(Me.Rig.Point("valve" + i), .8f, dt); } if ((Doing("charge") || Riding) && (dust -= dt) < 0f) { dust = .07f; Fx.Dust(Me.Pos - Me.Front * 4.5f + Vector3.Cross(Vector3.up, Me.Front) * Fx.R(-4f, 4f), .9f, new Color(.75f, .72f, .8f, .5f)); }
        }
    }

    /// <summary>
    /// Lanes of dark light over the whole table. First a few of them are only marked, then it falls dark on them, and then on the gaps between: step out, step back.
    /// Every machine runs its own from the same clip.
    /// </summary>
    internal sealed class DarkFan
    {
        internal const float Long = 82f, Wide = 5.6f; sealed class Lane { public float Yaw, Age, At, Shown; public bool Done; } readonly List<Lane> lanes = new List<Lane>(); Vector3 from; PitFoe me; internal bool On { get { return lanes.Count > 0; } }
        internal void Start(PitFoe who, Vector3 foot, float yaw, float first, float second, int side)
        {
            me = who; from = foot; for (int i = -side; i <= side; i++) Add(yaw + i * 17f, first); if (second > 0f) for (int i = -side; i < side; i++) Add(yaw + (i + .5f) * 17f, first + second);
        }
        void Add(float yaw, float at) { lanes.Add(new Lane { Yaw = yaw, At = at }); }
        static Vector3 Way(Lane l) { return Quaternion.Euler(0f, l.Yaw, 0f) * Vector3.forward; }
        internal void Step(PitRun run, float dt, float damage)
        {
            for (int i = lanes.Count - 1; i >= 0; i--)
            {
                var l = lanes[i]; l.Age += dt; if (l.Shown <= 0f && l.Age > l.At - 1.15f) { l.Shown = 1f; if (!run.Quiet) run.Fx.Lane(run.OnFloor(from + Vector3.up * .5f), l.Yaw, Wide, Long, Mathf.Max(.2f, l.At - l.Age), new Color(.55f, .3f, 1f)); }
                if (!l.Done && l.Age >= l.At) { l.Done = true; var w = Way(l); if (!run.Quiet) { run.Sound.Play("lamp_out", from + w * Mathf.Clamp(Vector3.Dot(run.Eye - from, w), 4f, 60f), .8f); } }
                if (l.Done && l.Age < l.At + .22f) foreach (var b in run.Bodies) { if (!b.Owned || !b.Standing || b.SafeFor > 0f || !Under(l, b, 0f)) continue; var side = Vector3.Cross(Vector3.up, Way(l)); b.Hurt(damage * me.Might, from + Vector3.up * 9f, PitPain.Noise, side * (Vector3.Dot(b.Feet - from, side) >= 0f ? 3f : -3f)); } if (l.Age > l.At + .5f) lanes.RemoveAt(i);
            }
        }
        bool Under(Lane l, PitBody b, float more) { var d = PitNav.Flat(b.Feet - from); var w = Way(l); float along = Vector3.Dot(d, w); return along > 0f && along < Long && (d - w * along).magnitude < Wide * .5f + more; }
        /// <summary>For the test players: where to go out of the lane that falls next.</summary>
        internal Vector3? Aside(PitBody b, float skill) { Lane next = null; foreach (var l in lanes) if (!l.Done && l.Shown > 0f && l.At - l.Age < 1.15f - (1f - skill) * .7f && Under(l, b, .5f) && (next == null || l.At < next.At)) next = l; if (next == null) return null; var side = Vector3.Cross(Vector3.up, Way(next)); float off = Vector3.Dot(PitNav.Flat(b.Feet - from), side); return b.Feet + side * ((off >= 0f ? 1f : -1f) * (Wide * .5f + 1.3f - Mathf.Abs(off))); }
        internal void Draw(PitFx fx, PitRun run, Vector3 face)
        {
            foreach (var l in lanes) { if (!l.Done) continue; float k = Mathf.Clamp01((l.Age - l.At) / .5f), a = (1f - k) * .8f; var w = Way(l); var s = Vector3.Cross(Vector3.up, w) * (Wide * .5f * (1f - .3f * k)); Vector3 foot = from + Vector3.up * .06f, far = foot + w * Long; var ink = new Color(.16f, .05f, .34f, a); fx.Fill(foot - s, foot + s, far + s, far - s, ink); for (int e = -1; e <= 1; e += 2) { var o = s * e; fx.Quad(foot + o, foot + o + Vector3.up * 5f, far + o + Vector3.up * 5f, far + o, PitBit.Band, new Color(.5f, .25f, 1f, a * .7f)); } fx.Quad(face - s * .2f, face + s * .2f, foot + w * 20f + s, foot + w * 20f - s, PitBit.Streak, new Color(.4f, .2f, .9f, a * .6f)); }
        }
        internal void Clear() { lanes.Clear(); }
    }

    /// <summary>What both bodies of the switch share: forms, rings and dark lanes, which reach every corner of the table.</summary>
    internal abstract class SwitchBrain : SkyBoss
    {
        internal readonly DarkFan Fan = new DarkFan(); Action<PitFx> draw; internal bool Asleep = true; internal override bool Dozes { get { return Asleep; } } internal float Floor_ = float.NaN; protected int turn; internal bool Easy9 { get { return Run.Level.Melee == 1; } } internal override float Shy { get { return 24f; } }
        /// <summary>The foot of the wall below its middle.</summary>
        internal Vector3 Foot { get { var p = Me.Pos + Me_Front * 3f; return new Vector3(p.x, float.IsNaN(Floor_) ? Run.OnFloor(p + Vector3.up).y : Floor_, p.z); } } protected Vector3 Me_Front { get { return Quaternion.Euler(0f, home, 0f) * Vector3.forward; } } protected float home;
        protected void Both() { home = Me.Yaw; Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 90f; Guts = PitBit.Confetti; GutsInk = HomeShots.Mint; GutsCount = 40; if (!Run.Quiet) { draw = fx => { if (Fan.On) Fan.Draw(fx, Run, Me.Rig.Point("face")); More(fx); }; Fx.Extra += draw; } }
        protected virtual void More(PitFx fx) { } internal override void Gone() { if (draw != null) Run.Fx.Extra -= draw; } internal override void Drive(float dt) { }
        protected void Rings(int n, float speed) { Run.Hazards.Ring(Foot, speed, 78f, 10f, 4f, HomeShots.Mint, PitPain.Noise); if (!Run.Quiet) { Fx.Pop(PitBit.Ring, Foot + Vector3.up * .4f, 1f, 9f, .5f, HomeShots.Mint); Run.Sound.Play("subwoofer_do_bark", Foot, 1f); } }
        /// <summary>Lanes toward the one it looks at: the first ones on both sides of him or on him, then the others.</summary>
        protected void Lanes(bool twice) { var d = PitNav.Flat(Me.Aim - Foot); Fan.Start(Me, Foot, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg + (Me.ShotCount % 2 == 0 ? 0f : 4f), 1.25f, twice ? 1.15f : 0f, Easy9 ? 1 : 2); }
        /// <summary>From Began, so on every machine: a ring that starts a little later.</summary>
        protected void RingIn(float seconds, float speed) { ringIn = seconds; ringSpeed = speed; } float ringIn = -1f, ringSpeed;
        protected void Papers(string point, int n) { Shoot(HomeShots.Form, point, Me.Aim, n, 26f); if (!Run.Quiet) Run.Sound.Play("paper_hit", Me.Rig.Point(point), 1f); }
        protected IEnumerator Lies(string clip, float seconds) { Hold(PitMood.Open, true); Me.Act(clip, 1f, true); yield return Still(seconds); Hold(PitMood.Open, false); }
        protected IEnumerator Beam(bool twice) { yield return Wind("tellbeam", .9f, false, true, "face"); Me.Act("beam", 1f, true, T != null ? T.Feet : Me.Aim); yield return Still(twice ? 2.7f : 1.6f); yield return Do("beamoff"); }
        /// <summary>Nothing reaches it while it looks at you in its friendly way; what counts is the face, and the face is bare only now and then.</summary>
        protected float Hurts(int shape) { return Me.Is(PitMood.Open) && Weak9(shape) ? 1f : Me.Is(PitMood.Open) ? .8f : .4f; } bool Weak9(int shape) { return shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; }
        internal override void Frame(float dt) { Repeat(dt); Fan.Step(Run, dt, 10f); if (Me.Dead) return; if (ringIn > 0f && (ringIn -= dt) <= 0f && !Me.Is(PitMood.Safe)) Rings(1, ringSpeed); if (!Run.Quiet && Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("face"), Me.Kind == "offopen" ? 3.2f : 2f, dt); Look(dt); } protected virtual void Look(float dt) { }
        /// <summary>For the test players and the arrows: what is worth shooting at.</summary>
        internal override bool Worth { get { return !Me.Is(PitMood.Safe | PitMood.Hidden); } }
    }

    /// <summary>THE OFF SWITCH, body one: a friendly box on the wall, nine meters up. It is so sorry. It asks you to sign something. Then it makes everything a little darker, for your comfort.</summary>
    internal sealed class OffSwitch : SwitchBrain
    {
        /// <summary>Host: how much it has turned down so far; the floor's script reads it.</summary>
        internal int Dims; internal bool Unfolds; bool parts; protected override int State { get { return Dims; } } internal override void News(int state) { Dims = state; }
        internal override void Setup() { Both(); Me.TurnRate = 0f; On("form", "fire", () => Papers("mouth", Eager ? 3 : 1)); On("ring", "shock", () => Rings(1, 11f)); }
        internal override void Began(string clip) { if (clip == "beam") Lanes(Eager); if (clip == "unfold") parts = true; if (clip == "form" || clip == "ring") Me.Say("_do"); } internal override void Fell(Vector3 push) { if (parts) Me.Scale = .001f; }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (Asleep) { yield return .2f; yield break; } if (T == null) { yield return .3f; yield break; } if (Me.Share < (Dims == 0 ? .68f : .34f) && Dims < 2) { yield return Do("dim"); Share(Dims + 1); yield return Rest(.8f); yield break; }
            int what = turn++ % 4; if (what == 0) { yield return Wind("tellform", .8f, true, true, "mouth"); yield return Do("form", 1f, Ahead(HomeShots.Form.Speed, .5f)); if (Eager && Dims > 0) { yield return Wind("tellform", .55f, true, true, "mouth"); yield return Do("form", 1f, Ahead(HomeShots.Form.Speed, .5f)); } } else if (what == 1 || what == 3 && Dims > 0) yield return Beam(Eager); else { yield return Wind("tellring", .8f, false, true, "lamp"); yield return Do("ring"); if (Eager) { yield return Still(.35f); yield return Wind("tellring", .7f, false, true, "lamp"); yield return Do("ring"); } }
            // It has to think about that. Its eyes go round, and its face is bare.
            yield return Lies("think", Easy9 ? 4.2f : 3.2f); Me.Rest(); yield return Still(.5f);
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Hurts(shape); } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return Asleep || Unfolds ? 0f : amount; }
        internal override bool LastStand(int by) { if (Unfolds) return true; Unfolds = true; Me.Hp = 1f; Hold(PitMood.Safe, true); Hold(PitMood.Open, false); Me.Rethink(Open_()); return true; } IEnumerator Open_() { Me.Act("happy", 1f, true); yield return Still(1.2f); Me.Act("unfold", 1f, true); yield return 60f; }
        /// <summary>Host: it says something, with the face for it.</summary>
        internal void Says(string clip) { if (!Me.Dead && !Unfolds && Asleep) Me.Act(clip, 1f, true); }
    }

    /// <summary>
    /// THE OFF SWITCH, unfolded: twenty meters of terms and conditions. Act one: it goes on turning down, hides behind a ring that never stops loading; break the ring and it hangs its head.
    /// Act two: it mutes. Four beats in sixteen nobody hears a thing, it least of all; that is when it listens to nothing. Act three: it can only ask, are you sure?
    /// </summary>
    internal sealed class OffOpen : SwitchBrain
    {
        internal const float Two = .56f; /* of its health: from here on it mutes */ internal int Act_ = 1, Dims = 2, Plugs; internal bool Done9; float shield; /// <summary>Host: which act; the floor says when the third begins.</summary>
        internal void Act9(int act) { Act_ = act; Fan.Clear(); Share(State); if (!Me.Dead) { Hold(PitMood.Open | PitMood.Hot, false); Me.Rest(); Me.Rethink(null); } }
        protected override int State { get { return Act_ | Dims << 3 | Plugs << 7; } } internal override void News(int state) { Act_ = state & 7; Dims = state >> 3 & 15; int plugs = state >> 7; for (int i = 1; i <= 5; i++) if ((plugs & 1 << i) != 0) Me.Rig.Hide("glow" + i, false); Plugs = plugs; }
        internal override void Setup()
        {
            Both(); Me.TurnRate = 34f; for (int i = 1; i <= 5; i++) Me.Rig.Hide("glow" + i); foreach (string s in new[] { "L", "R" }) { string hand = "hand" + s; On("poke" + s, new PitBlow { Damage = 13f, Point = hand, Radius = 2.4f, Push = 8f, Stoppable = false }); On("poke" + s, "strike", () => Poked(hand)); On("pokeup" + s, new PitBlow { Damage = 13f, Point = hand, Radius = 3f, Push = 8f, Stoppable = false }); On("pokeup" + s, "strike", () => Poked(hand)); }
            On("sweep", new PitBlow { Damage = 12f, Reach = 27f, Arc = 80f, High = 1.1f, Push = 8f, Stoppable = false }); On("clap", new PitBlow { Damage = 13f, Point = "handL", Radius = 5f, Push = 9f, Stoppable = false }); On("clap", "shock", () => { var at = Run.OnFloor(Me.Pos + Me.Front * 23f + Vector3.up * 2f); Run.Hazards.Ring(at, 10f, 62f, 10f, 5f, HomeShots.Violet, PitPain.Noise); if (!Run.Quiet) { Run.Shake(at, 1.6f); Fx.Pop(PitBit.Ring, at + Vector3.up * 9f, 2f, 16f, .5f, HomeShots.Violet); Run.Sound.Play("headliner_boom", at, 1f); } });
            On("form", "fire", () => Papers("mouth", 1)); for (int i = 1; i <= 5; i++) { int k = i; On("plugged" + i, "clack", () => { Me.Rig.Hide("glow" + k, false); if (!Run.Quiet) { Fx.Pop(PitBit.Star, Me.Rig.Point("socket" + k), 1f, 6f, .4f, HomeShots.Gold); Fx.Sparks(Me.Rig.Point("socket" + k), Me_Front, 40, HomeShots.Gold, 12f); } }); }
        }
        int asks; internal override void Began(string clip) { if (clip == "beam") Lanes(Act_ == 3 ? Run.Level.Melee >= 3 : Eager); if (clip == "mute") RingIn(Hole9 + .1f, Easy9 ? 8f : 11f); /* it hears again, and everybody is to know */ if (clip == "sure" && ++asks % 3 == 0) RingIn(.7f, 10f); if (clip.StartsWith("tellpoke", StringComparison.Ordinal) && !Run.Quiet) Fx.Warn(Tip(clip.EndsWith("L", StringComparison.Ordinal) ? -3f : 3f), 2.6f, 1.05f, new Color(1f, .25f, .15f)); if (clip == "sweep" || clip == "clap" || clip == "form") Me.Say("_do"); if (clip == "shield" && Doing("shield")) { var from = Me.Rig.Point("ring"); var s = Run.Shots.Fire(HomeShots.Ring, from, (Me.Aim - from).normalized * HomeShots.Ring.Speed, Me, Me.Target); s.Power = Me.Might; if (!Run.Quiet) Run.Sound.Play("jelly_zap", from, .8f); } }
        Vector3 Tip(float side) { return Run.OnFloor(Me.Pos + Me.Front * 24f + Vector3.Cross(Vector3.up, Me.Front) * side + Vector3.up * 2f); }
        /// <summary>The arrow of its hand flies on when nobody stands under the tip.</summary>
        void Poked(string hand) { var from = Me.Rig.Point(hand); if (!Run.Quiet) { Fx.Hit(from, 3f, Color.white); Run.Sound.Play("thump", from, 1f); } var d = Me.Aim - from; if (d.magnitude < 4f) return; for (int i = 0; i < (Run.Level.Melee >= 3 || Eager && Act_ < 3 ? 2 : 1); i++) { var s = Run.Shots.Fire(HomeShots.Arrow, from, Quaternion.Euler(0f, i * 7f, 0f) * d.normalized * HomeShots.Arrow.Speed, Me, Me.Target); s.Power = Me.Might; } }
        /// <summary>It stands with its back to the wall and can only turn a little.</summary>
        void Turn9(Vector3 at) { var d = PitNav.Flat(at - Me.Pos); float off = Mathf.Clamp(Mathf.DeltaAngle(home, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg), -15f, 15f); float yaw = home + off; Me.Face(Me.Pos + Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * 10f); }
        IEnumerator Tell9(string clip, float seconds, string glint) { float want = Mathf.Max(.6f, seconds * Run.Level.Tell) + (Watched ? 0f : .25f); int c = Me.Model.Clip(clip); Me.Say("_tell"); bool shown = false; float yaw = Me.Yaw; for (float t = 0f; t < .3f && T != null; t += Dt) { Turn9(T.Feet); yield return null; } yaw = Me.Yaw; Me.Act(clip, Mathf.Clamp(Me.Model.Clips[c].Seconds / want, .2f, 3f), true, T != null ? T.Chest : Me.Aim); Hold(PitMood.Hot, true); for (float t = 0f; t < want; t += Dt) { Me.FaceNow(yaw); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, glint, false); } yield return null; } Hold(PitMood.Hot, false); }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        IEnumerator Beam9() { yield return Tell9("tellbeam", .9f, "face"); Me.Act("beam", 1f, true, T != null ? T.Feet : Me.Aim); yield return Still(Eager ? 2.5f : 1.5f); yield return Do("beamoff"); }

        protected override IEnumerator Life()
        {
            if (Asleep || Done9) { yield return .2f; yield break; } if (T == null) { yield return .3f; yield break; } if (Act_ == 3) { yield return Asks(); yield break; } if (Act_ == 2) { yield return Mutes(); yield break; }
            if (Dims < 5 && Me.Share < 1f - (Dims - 1) * .1f) { yield return Do("happy", 1.4f); Share(State + (1 << 3)); yield return .5f; yield break; } int what = turn++ % 6; if (what == 5) { yield return Shield9(); yield break; } yield return Blow(what); yield return Rest9(Easy9 ? 1.8f : 1f);
        }
        IEnumerator Rest9(float seconds) { for (float t = 0f; t < seconds; t += Dt) { if (T != null) Turn9(T.Feet); yield return null; } }
        /// <summary>One of its five, the one that reaches whoever it looks at.</summary>
        IEnumerator Blow(int what)
        {
            if (T == null) yield break; var d = PitNav.Flat(T.Feet - Me.Pos); bool left = Vector3.Dot(d, Vector3.Cross(Vector3.up, Me_Front)) < 0f; string s = left ? "L" : "R"; bool high = T.Feet.y > Foot.y + 5f; if (what == 1 && d.magnitude > 25f) what = 3; if (what == 4 && d.magnitude > 58f) what = 2;
            switch (what)
            {
                case 0: yield return Tell9((high ? "tellpokeup" : "tellpoke") + s, .95f, "hand" + s); yield return Do((high ? "pokeup" : "poke") + s, 1f, Ahead(HomeShots.Arrow.Speed, .5f)); break;
                case 1: yield return Tell9("tellsweep", 1.1f, "handL"); yield return Do("sweep"); break;
                case 2: yield return Beam9(); break;
                case 3: yield return Tell9("tellform", .8f, "mouth"); yield return Do("form", .8f, Ahead(HomeShots.Form.Speed, .5f)); break;
                default: yield return Tell9("tellclap", 1f, "face"); yield return Do("clap"); break;
            }
        }
        /// <summary>The ring that loads and loads. Whoever breaks it sees the face behind it, for four seconds.</summary>
        IEnumerator Shield9() { shield = Me.Most * (Easy9 ? .025f : .04f); Me.Act("shield", 1f, true); float t = 0f; for (; t < 10f && shield > 0f; t += Dt) { if (T != null) Turn9(T.Feet); if (t % 3.2f < Dt && t > 1f && T != null) { var from = Me.Rig.Point("ring"); Launch(from); } yield return null; } bool broke = shield <= 0f; shield = 0f; yield return Do("shieldoff"); if (broke || Easy9) { yield return Lies("open", Easy9 ? 5f : 4f); Me.Rest(); } }
        /// <summary>The clip again while it plays: every machine sends off a ring (Began).</summary>
        void Launch(Vector3 from) { Me.Act("shield", 1f, true, T.Chest); }
        // ---- act two: the music says when
        /// <summary>Seconds to the next click, and since the last one.</summary>
        internal static bool Clock9(PitRun run, out float to, out float since)
        {
            to = 99f; since = 99f; var score = run.Score; if (score != null && !run.Quiet && score.At["click"].Count > 0) { var list = score.At["click"]; float t = score.InLoop, all = score.LoopSeconds; for (int i = 0; i < list.Count; i++) { float d = list[i].F() - t; if (d < 0f) { since = Mathf.Min(since, -d); d += all; } else since = Mathf.Min(since, all - d); to = Mathf.Min(to, d); } return true; }
            float k = Mathf.Repeat(run.Clock, 7.1642f); to = Mathf.Repeat(5.3731f - k, 7.1642f); since = Mathf.Repeat(k - 5.3731f, 7.1642f); return true;
        }
        const float Hole9 = 1.79f; IEnumerator Mutes()
        {
            float to, since; Clock9(Run, out to, out since); if (since < Hole9 - .2f) { yield return Deaf(Hole9 - since); yield break; }
            if (to > 3.3f) { yield return Blow(turn++ % 5); Clock9(Run, out to, out since); if (since < Hole9 - .2f) yield break; if (to > 2.6f && !Easy9) { yield return Tell9("tellform", .6f, "mouth"); yield return Do("form", 1f, T == null ? Me.Aim : Ahead(HomeShots.Form.Speed, .5f)); } }
            // The green lamp on its head, one beat before; then the switch, exactly on the click.
            while (Clock9(Run, out to, out since) && to > .95f && since > Hole9) { if (T != null) Turn9(T.Feet); yield return null; } if (since < Hole9 - .2f) yield break; Me.Act("warn", Mathf.Clamp(1f / Mathf.Max(.3f, to - .4f), .5f, 3f), true); while (Clock9(Run, out to, out since) && to > .41f && since > Hole9) yield return null; Me.Act("click", 1f, true); yield return Still(.42f); yield return Deaf(Hole9 - .1f);
        }
        /// <summary>It listens to nothing, not even to steps right in front of it.</summary>
        IEnumerator Deaf(float seconds) { Me.Act("mute", 1f, true); Hold(PitMood.Open, true); yield return Still(seconds); Hold(PitMood.Open, false); Me.Rest(); }
        // ---- act three
        IEnumerator Asks() { Me.Act("sure", 1f, true); yield return Rest9(Easy9 ? 3.6f : Run.Level.Melee >= 3 ? 2f : 2.4f); int what = turn++ % 5; if (what == 1) what = 0; if (what == 4) what = 3; yield return Blow(what); }
        /// <summary>Host: whoever fell in act three finds the cables that were in still in.</summary>
        internal void Kept(int n) { for (int k = 1; k <= n; k++) Plugs |= 1 << k; Share(State); }
        /// <summary>Host: a cable is in.</summary>
        internal void Plugged(int k) { Plugs |= 1 << k; Fan.Clear(); Me.Rethink(Winces(k)); Share(State); } IEnumerator Winces(int k) { yield return Do("plugged" + k); yield return Do("sorry", 1.2f); }
        internal void Full() { Done9 = true; Hold(PitMood.Safe, true); Me.Rethink(Loops("full")); } internal void Chord() { Me.Rethink(Chords()); } IEnumerator Chords() { Me.Act("chord", 1f, true); yield return Still(4f); yield return Loops("hum"); } IEnumerator Loops(string clip) { Me.Act(clip, 1f, true); while (true) yield return null; } internal void Folds() { Me.Rethink(Loops("fold")); }

        protected override PitHitKind Hide(int shape, PitHitKind kind) { base.Hide(shape, kind); if (Act_ == 3 || Done9) return PitHitKind.Armor; return shape == 2 ? PitHitKind.Body : kind; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Doing("shield") ? (shape == 2 ? 1f : .25f) : Act_ == 2 ? (Me.Is(PitMood.Open) ? 1.35f : .35f) : Hurts(shape); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Asleep || Act_ == 3 || Done9) return 0f; if (shield > 0f && amount > 0f) { shield -= amount; if (!Run.Quiet) Fx.Sparks(at, Me_Front, 6, HomeShots.Mint, 6f); return amount * .4f; } return amount; }
        internal override bool LastStand(int by) { Me.Hp = 1f; Hold(PitMood.Safe, true); Hold(PitMood.Open, false); if (!Done9) { Done9 = true; Me.Rethink(Loops("sorry")); } return true; }
        internal override float Due(PitBody b, out bool low) { low = true; if (PitNav.Flat(b.Feet - Me.Pos).magnitude > 28f) return 99f; if (Doing("sweep")) { float t = Me.Rig.ActionTime; return t < .5f ? .5f - t : 99f; } return 99f; }
    }
}
#endif
