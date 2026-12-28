#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What DEAD ON TOUR throws.</summary>
    internal static class TourShots
    {
        internal static readonly Color Ear = new Color(.5f, 1f, .25f), Plum = new Color(.6f, .28f, .7f), Bone = new Color(1f, .95f, .82f), Pumpkin = new Color(1f, .55f, .15f);
        /// <summary>A coffin: it opens where it lands, and somebody was in it.</summary>
        internal static readonly PitShotKind Coffin = new PitShotKind("coffin") { Speed = 12.5f, Fall = 5f, Damage = 12f, Splash = 1.7f, SplashDamage = 9f, Radius = .3f, Push = 5f, Life = 6f, Spin = 200f, Ink = Pumpkin, Pain = PitPain.Bash, Stoppable = false, Sound = "coffin_land", Landed = Opens };
        internal static readonly PitShotKind Head = new PitShotKind("loosehead") { Homing = 70f, /* it looks where it wants to go */ Speed = 10f, Fall = 4f, Damage = 10f, Radius = .2f, Push = 2.5f, Life = 5f, Spin = 420f, Ink = Ear, Pain = PitPain.Bash, Sound = "thump", Landed = (run, shot, body) => { if (shot.By != null && shot.By.Brain is Deadhead d) d.Fell_(shot.At); } };
        internal static readonly PitShotKind Keg = new PitShotKind("barrel") { Speed = 13f, Fall = 9f, Damage = 14f, Splash = 2.6f, SplashDamage = 13f, Radius = .5f, Push = 6f, Life = 6f, Spin = 260f, Ink = new Color(1f, .3f, .15f), Pain = PitPain.Bash, Stoppable = false, Sound = "boom" };
        /// <summary>What a fan throws that cannot reach you: its own arm. It hums, it turns over slowly, and one can shoot it, duck under it or step aside.</summary>
        internal static readonly PitShotKind Arm = new PitShotKind("fanarm") { Prop = "gravehand", Speed = 11.5f, Fall = 5f, Damage = 5f, Splash = 1.5f, SplashDamage = 9f, Radius = .17f, Push = 2.5f, Life = 5f, Spin = 420f, Ink = new Color(.62f, 1f, .72f), Pain = PitPain.Bash, Sound = "thump" };
        /// <summary>DEAD RINGER tips you: three bells over the carpet at whoever keeps away.</summary>
        internal static readonly PitShotKind Bell = new PitShotKind("roombell") { Prop = "bell", Size = 1.7f, Speed = 12f, Fall = 6f, Damage = 6f, Splash = 1.4f, SplashDamage = 7f, Radius = .18f, Push = 3f, Life = 5f, Spin = 380f, Ink = new Color(1f, .85f, .3f), Pain = PitPain.Bash, Sound = "bell_ring" };
        /// <summary>Something that slaps the ground: a ring shows where, for as long as it flies (every machine).</summary>
        internal static void Slap(PitBrain who, PitFoe me, PitRun run, PitShotKind kind, string point, Vector3 aim, int count, float fan)
        {
            if (aim.y - run.OnFloor(aim).y > 2.3f) { who.Shoot(kind, point, aim, count, fan); return; } /* on a wall, on a roof: at the body itself, the ground is far below it */ var to = run.OnFloor(aim); who.Shoot(kind, point, to + Vector3.up * .1f, count, fan); if (run.Quiet) return; Vector3 from = me.Rig.Point(point); for (int i = 0; i < count; i++) { float a = count < 2 ? 0f : Mathf.Lerp(-fan * .5f, fan * .5f, i / (count - 1f)); var at = run.OnFloor(from + Quaternion.Euler(0f, a, 0f) * (to + Vector3.up * .4f - from)); run.Fx.Warn(at, kind.Splash, Mathf.Max(.3f, Vector3.Distance(from, at) / kind.Speed), new Color(1f, .5f, .2f, .8f)); }
        }
        /// <summary>MISTER BLISTER kicks what lies about: three pumpkins in a fan, the middle one for you.</summary>
        internal static readonly PitShotKind Kick = new PitShotKind("kickpumpkin") { Prop = "lamp_pumpkin", Speed = 13f, Fall = 8f, Damage = 12f, Splash = 1.6f, SplashDamage = 9f, Radius = .3f, Push = 4f, Life = 6f, Spin = 460f, Ink = Pumpkin, Pain = PitPain.Bash, Sound = "thump" };
        /// <summary>A big hand for the band: the stands throw theirs. A ring on the grass shows where each one lands.</summary>
        internal static readonly PitShotKind Hand = new PitShotKind("bighand") { Prop = "gravehand", Size = 2.4f, Speed = 16f, Fall = 9f, Damage = 14f, Splash = 1.6f, SplashDamage = 12f, Radius = .35f, Push = 4f, Life = 6f, Spin = 260f, Ink = new Color(.62f, 1f, .72f), Pain = PitPain.Bash, Stoppable = false, Sound = "thump" };
        static void Opens(PitRun run, PitShot shot, PitBody body)
        {
            if (!run.Quiet) { run.Fx.Dust(run.OnFloor(shot.At), 1f, new Color(.95f, .9f, .8f, .8f)); run.Fx.Burst(PitBit.Star, shot.At, 5, 3f, .16f, .5f, Pumpkin, 4f); } if (!run.Host || shot.By == null || shot.By.Brain is Pallbearer p && p.Me.Variant == 7) return; int fans = 0; foreach (var f in run.Foes) if (!f.Dead && f.Brain is Fan) fans++; if (fans >= 12) return; Vector3 at; if (!run.Floor.Nav.Spot(run.OnFloor(shot.At), .4f, 2.2f, shot.Id & 7, out at)) return; var way = shot.V; run.Spawn("fan", at, Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, 0, shot.By.Room, 1f, false);
        }
    }

    /// <summary>What everybody on this floor shares.</summary>
    internal abstract class TourBrain : PitBrain
    {
        internal bool Doing(string clip) { return Me.Rig.Action == clip; }
        protected void Loop(string clip) { if (!Doing(clip)) Me.Act(clip, 1f, true); }
        /// <summary>On every machine: hands fly from here to there (f7arm).</summary>
        internal void Hands_(Vector3 to, int n) { if (n == 9) { Lane_(to); return; } TourShots.Slap(this, Me, Run, TourShots.Arm, "hold", to, n, n > 1 ? 36f : 0f); if (!Run.Quiet) Run.Sound.Play("cleaver_swing", Me.Middle, 1f); }
        protected virtual void Lane_(Vector3 to) { if (Run.Quiet) return; var d = PitNav.Flat(to - Me.Pos); Fx.Lane(Run.OnFloor(Me.Pos), Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 1.3f, d.magnitude + 3f, 1.1f, new Color(1f, .3f, .2f, .8f)); }
        protected bool WeakShape(int shape) { return shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; }
        /// <summary>Did a hit land on this point of it? (A friend's machine only says where, not on what.)</summary>
        protected bool At(Vector3 hit, string point, float near) { Vector3 at; return Me.Rig.TryPoint(point, out at) && (hit - at).sqrMagnitude < near * near * Me.Scale * Me.Scale; }
        protected bool Before(PitBody by, float wide = .3f) { return by != null && Vector3.Dot(Me.Front, PitNav.Flat(by.Chest - Me.Pos).normalized) > wide; }
        protected int Alive(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        float squeeze; /// <summary>Inside a big body one sees nothing but black: it squeezes you out, away from its long axis.</summary>
        protected void Outside(Vector3 axis, float dt) { if ((squeeze -= dt) > 0f) return; squeeze = .07f; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || PitNav.Flat(b.Feet - Me.Pos).sqrMagnitude > 121f || !Within(b.Head, .16f) && !Within(b.Chest, .05f)) continue; var side = PitNav.Flat(b.Feet - Me.Pos); side -= axis * Vector3.Dot(side, axis); if (side.sqrMagnitude < .01f) side = Vector3.Cross(Vector3.up, axis); Shove(b, side.normalized * 1.5f); } }
        bool Within(Vector3 at, float near) { for (int i = 0; i < Me.Model.Hits.Length; i++) { var c = Me.ShapeCollider(i); if (c != null && c.enabled && (c.ClosestPoint(at) - at).sqrMagnitude < near * near) return true; } return false; }
        static void Shove(PitBody b, Vector3 v) { if (b is PitSelf) SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); else if (b is PitPuppet p) p.Push += v; }
        float beacon; /// <summary>A ring round what has to be hit now.</summary>
        protected void Beacon(Vector3 at, float size, float dt, Color? ink = null) { if (Run.Quiet || (beacon -= dt) > 0f) return; beacon = .3f; Fx.Pop(PitBit.Ring, at, size * .4f, size * 1.5f, .4f, ink ?? TourShots.Ear); }
        /// <summary>REACH: the nearest place from which it can see whoever hides, near..far meters from there.</summary>
        bool Overlook(float near, float far, out Vector3 best) { return Overlook(Run, Me, T, Goal, near, far, out best); }
        internal static bool Overlook(PitRun Run, PitFoe Me, PitBody T, Vector3 goal, float near, float far, out Vector3 best) { best = Me.Pos; if (T == null) return false; float least = 1e9f, high = Me.Middle.y - Me.Pos.y; for (int k = 0; k < 30; k++) { var q = goal + Quaternion.Euler(0f, k * 137.5f, 0f) * Vector3.forward * Mathf.Lerp(near, far, k % 5 / 4f); int n = Run.Floor.Nav.NearestHere(new Vector3(q.x, Me.Pos.y, q.z), 1.2f, false, Me.Room); if (n < 0) continue; q = Run.Floor.Nav.Place(n); float d = (q - Me.Pos).sqrMagnitude; if (d >= least || !Run.Floor.Clear(q + Vector3.up * high, T.Chest)) continue; least = d; best = q; } return least < 1e9f; }
        protected IEnumerator Seek(float near, float far, float most, float speed) { Vector3 to; if (SeesT || !Overlook(near, far, out to)) yield break; for (float t = 0f; t < most && !SeesT && PitNav.Flat(to - Me.Pos).magnitude > .4f; t += Dt) { Me.Walk(to, speed / Mathf.Max(.1f, Me.Speed)); yield return null; } }
        /// <summary>Down and open for so long.</summary>
        protected IEnumerator Lies(string clip, float seconds) { Hold(PitMood.Open, true); Loop(clip); yield return Still(seconds); Hold(PitMood.Open, false); }
    }

    /// <summary>DEAD RINGER, the bellhop. The question: how does one get past a coffin? The answer: through its window. Hit the glowing heart in the lid and the lodger pulls him in; then his legs kick in the air. His bell brings six fans.</summary>
    internal sealed class Bellhop : TourBrain
    {
        internal static Func<Vector3, int> Rang; float lid, ringAt, tipAt = 3f; bool In { get { return Doing("pulled") || Doing("stuck"); } } internal override bool Worth { get { return true; } }
        internal override void Setup() { Stagger = 0f; Me.Heft = 2f; ringAt = Rnd(4f, 7f); GutsInk = new Color(1f, .8f, .3f); On("do_bash", new PitBlow { Damage = 13f, Reach = 2f, Arc = 60f, Push = 5f }); On("do_bash", "strike", () => { if (PitNav.Flat(Me.Aim - Me.Pos).sqrMagnitude > 12f) TourShots.Slap(this, Me, Run, TourShots.Bell, "mouth", Me.Aim, Run.Level.Tell > 1.2f ? 1 : 3, 44f); }); On("do_ring", "shock", Ring); }
        void Ring()
        {
            var at = Me.Rig.Point("mouth"); if (!Run.Quiet) { Fx.Pop(PitBit.Ring, at, .4f, 5f, .5f, new Color(1f, .85f, .3f)); Fx.Pop(PitBit.Ring, at, .2f, 3f, .4f, Color.white); Run.Sound.Play("bell_ring", at, 1f); } if (!Run.Host) return; if (Rang != null) { Rang(Me.Pos); return; }
            int room = 8 - Alive("fan"); for (int i = 0; i < Mathf.Min(room, 4); i++) { Vector3 p; float yaw; if (Run.Floor.Mark(Me.Room, "foe" + (1 + (Me.Id + i * 3) % 8), out p, out yaw)) Bring("fan", p, yaw); }
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Me.Age > ringAt && Alive("fan") < 8) { ringAt = Me.Age + Rnd(14f, 19f); yield return Tell("tell_ring", false, true, "mouth"); yield return Do("do_ring"); Loop("guard"); yield return Rest(.8f); Me.Rest(); yield break; }
            if (Far > 4.6f && Far < 20f && Me.Age > tipAt && SeesT) { tipAt = Me.Age + Rnd(5.5f, 7.5f) * Run.Level.Tell; yield return Tell("tell_bash", true, true, "mouth"); if (T != null) yield return Do("do_bash", 1f, Ahead(TourShots.Bell.Speed, .85f)); yield return Rest(.4f); Me.Rest(); yield break; } /* REACH: whoever keeps away gets his bells */ yield return Approach(3.6f, 1.6f); if (Far > 4.6f) yield break; yield return Claim(true, 3.8f, 3f); if (!Turn) { Free(); yield break; } yield return Approach(1.8f, 2.4f, 1.25f); if (Far < 2.7f) yield return Strike("bash"); Free(); Loop("guard"); yield return Rest(Rnd(1.2f, 1.9f)); Me.Rest();
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return In ? 1.5f : WeakShape(shape) ? .6f : Before(by) ? .22f : .9f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!In && !Me.Is(PitMood.Stunned) && (At(at, "lid", .55f) || pain == PitPain.Bash && amount > 4f)) { lid += pain == PitPain.Bash ? 26f : amount; if (lid >= 42f) { lid = 0f; Me.Rethink(Pulled()); } } return amount; }
        IEnumerator Pulled() { yield return Do("pulled"); yield return Lies("stuck", 2.9f); yield return Do("out"); ringAt = Mathf.Max(ringAt, Me.Age + 3f); }
        internal override void Frame(float dt) { if (Me.Dead) return; if (Doing("stuck")) Beacon(Me.Middle, 1f, dt); else if (!In) Beacon(Me.Rig.Point("lid"), .35f, dt); }
    }

    /// <summary>SPLIT ENDS: two brides, one hairdo. The question: where do I stand when the hair comes? The answer: under it, or cut it: the glowing bow in the middle. Then both tumble over.</summary>
    internal sealed class SplitEnds : TourBrain
    {
        Vector3? post; float again = -99f; internal static bool SwungBy(PitFoe f) { return f.Rig.Action == "do_whip"; }
        internal override void Setup() { Stagger = 0f; GutsInk = Me.Variant == 0 ? new Color(1f, .5f, .8f) : new Color(.3f, .95f, .9f); Contact = new PitBlow { Damage = 12f, Push = 5f, Radius = .85f, Sound = "hit" }; ContactEvery = 1.4f; On("do_whip", "strike", () => { if (Hair() == null || Wide()) Swing(slap); if (!Run.Quiet) Run.Sound.Play("cleaver_swing_hard", Me.Middle, .9f); }); } readonly PitBlow slap = new PitBlow { Damage = 11f, Reach = 2.3f, Arc = 60f, Push = 3f, Low = .9f, Sound = "hit" };
        /// <summary>Brides in a hurry: whoever keeps far away is run after, skirts up, veil flying.</summary>
        float Run_(float left) { return left > 2.5f ? Run.Level.Tell > 1.2f ? 2f : 3.2f : 1.3f; }
        /// <summary>Is nobody between the two? (In a corner there is no room for one on each side.) Then the hair passes by, and they slap instead.</summary>
        bool Wide() { var o = Other(); if (o == null) return true; Vector3 a = PitNav.Flat(Me.Pos), d = PitNav.Flat(o.Me.Pos) - a; foreach (var b in Run.Bodies) { if (!b.Standing) continue; var p = PitNav.Flat(b.Feet) - a; float k = Mathf.Clamp01(Vector3.Dot(p, d) / Mathf.Max(.01f, d.sqrMagnitude)); if ((p - d * k).magnitude < .9f) return false; } return true; }
        /// <summary>HERE COME THE BRIDES: both of them run at you, veils flying, the second a moment after the first. A red lane shows where: out of it, and not into the other one.</summary>
        IEnumerator Rushes(float wait)
        {
            Free(); if (wait > 0f) yield return Rest(wait); if (T == null || !T.Standing) yield break; var to = Goal + PitNav.Flat(T.Velocity) * (.45f * Run.Level.Lead); var d = PitNav.Flat(to - Me.Pos); float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; Me.FaceNow(yaw); Run.Script?.Tell("f7arm", Me.Id, 9, to, "");
            yield return Tell("tell_whip", false, false); Me.Rest(); Me.FaceNow(yaw); yield return Charge(Run.Level.Tell > 1.2f ? 5f : 9.5f, 1.6f, Run.Level.Tell > 1.2f ? 12f : 45f, null, 3f); yield return Rest(.35f);
        } float runAt = 4f;
        IEnumerator Slaps() { yield return Approach(1.9f, 2.6f, 2.4f); yield return Whip(); } float handAt = 3f;
        /// <summary>REACH: whoever keeps away is offered her hand. The host says when, every machine throws it.</summary>
        IEnumerator Offers() { handAt = Me.Age + Rnd(2f, 2.8f) * Run.Level.Tell * Run.Level.Tell; yield return Tell("taunt", true, true, "hold"); for (int k = 0; k < (Run.Level.Tell > 1.2f ? 1 : 2) && T != null; k++) { Run.Script?.Tell("f7arm", Me.Id, 3, Ahead(TourShots.Arm.Speed, k == 0 ? .9f : .4f)); yield return Rest(.42f); } /* left hand, right hand */ Me.Rest(); }
        internal SplitEnds Other() { foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Room == Me.Room && f.Brain is SplitEnds s) return s; return null; }
        internal PitFoe Hair() { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Braid) return f; return null; }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } var o = Other(); if (o == null) { yield return Approach(2.1f, 5f, 1.15f); yield return Claim(true, 3f, 2f); if (Turn && Far < 3f) yield return Strike("whip"); Free(); yield return Circle(3.4f, Rnd(.9f, 1.6f)); yield break; }
            if (Far > 3.1f && Me.Age > handAt && SeesT) { yield return Offers(); yield break; } if (Me.Id > o.Me.Id) { if (post.HasValue) { if (PitNav.Flat(post.Value - Me.Pos).magnitude > .5f) Me.Walk(post.Value, Run_(PitNav.Flat(post.Value - Me.Pos).magnitude)); if (T != null) Me.Face(T.Feet); yield return null; } else yield return Rest(.2f); yield break; }
            // The elder one leads: they run at you, or one on each side of you, then both pull the hair across.
            if (Me.Age > runAt && Far > 2.4f && SeesT) { runAt = Me.Age + Rnd(4.5f, 6f) * Run.Level.Tell; o.post = null; o.Me.Target = Me.Target; o.Me.Rethink(o.Rushes(.4f)); yield return Rushes(0f); yield break; }
            if (Hair() == null && Me.Age > again) { again = Me.Age + 9f; Run.Spawn("braid", (Me.Middle + o.Me.Middle) * .5f, 0f, 0, Me.Room, 1f, false); } for (float t = 0f; t < 4.5f && T != null; t += Dt)
            {
                var side = Vector3.Cross(Vector3.up, PitNav.Flat(T.Look).normalized); if (side.sqrMagnitude < .1f) side = Vector3.right; side.Normalize(); if (Vector3.Dot(side, Me.Pos - o.Me.Pos) < 0f) side = -side; Vector3 a = Fit(Goal + side * 2.5f), b = Fit(Goal - side * 2.5f); o.post = b; float left = PitNav.Flat(a - Me.Pos).magnitude; if (left > .5f) Me.Walk(a, Run_(left)); Me.Face(Goal); if (left < .8f && PitNav.Flat(b - o.Me.Pos).magnitude < .8f && t > .5f) break; if (Far > 3.1f && Me.Age > handAt && SeesT) { yield return Offers(); yield break; } yield return null;
            }
            if (T == null || Hair() == null) { o.post = null; yield return Rest(.4f); yield break; } if (!Run.Tokens.Take(Me, Me.Target, true)) { yield return Rest(.5f); yield break; } o.Me.Target = Me.Target; if (Wide()) { o.post = null; o.Me.Rethink(o.Slaps()); yield return Slaps(); } else { o.Me.Rethink(o.Whip()); yield return Whip(); } o.post = null; Free(); yield return Circle(3.6f, Rnd(1.1f, 1.7f), .8f);
        }
        Vector3 Fit(Vector3 at) { int n = Run.Floor.Nav.Nearest(at, 2f); return n >= 0 ? Run.Floor.Nav.Place(n) : Me.Pos; }
        IEnumerator Whip() { yield return Tell("tell_whip", true, false); yield return Do("do_whip"); }
        internal void Cut() { again = Me.Age + 11f; Free(); Me.Rethink(Falls()); } IEnumerator Falls() { yield return Do("cutfall"); yield return Lies("sit", 3.2f); yield return Do("up"); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.7f : .8f; }
        internal override void Frame(float dt) { if (!Me.Dead && Doing("sit")) Beacon(Me.Middle, .9f, dt); }
    }
    /// <summary>The hair between the two brides: hangs from both, and is a weapon while they pull.</summary>
    internal sealed class Braid : TourBrain
    {
        PitFoe a, b; readonly HashSet<PitBody> had = new HashSet<PitBody>(); bool swung; internal override float Shy { get { return 0f; } } internal override bool Worth { get { return true; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Me.Flying = Me.Keel = true; Stagger = 0f; Linger = .5f; Me.TurnRate = 9999f; Guts = PitBit.Streak; GutsInk = new Color(1f, .75f, .3f); Me.Hp = Me.Most = 95f * Run.Level.Health; } protected override IEnumerator Enter() { yield break; }
        protected override IEnumerator Life() { if (a != null && !a.Dead) { if (SplitEnds.SwungBy(a)) Loop("swing"); else if (a.Rig.Action == "tell_whip") Loop("taut"); else if (Me.Rig.Action != null) Me.Rest(); } yield return null; }
        internal override void Drive(float dt) { } internal override float Factor(int shape, PitPain pain, PitBody by) { return WeakShape(shape) ? 1.2f : .5f; }
        /// <summary>Where the braid hangs on her: in the hair, or, pulled taut, in both hands before her chest.</summary>
        static string End(PitFoe f) { return (f.Rig.Action ?? f.Rig.Base) == "taut" ? "hold" : "hair"; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; a = b = null; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is SplitEnds) { if (a == null) a = f; else if (b == null) b = f; } if (a == null || b == null) { if (Run.Host) Run.Kill(Me, -1, Vector3.zero); return; } Vector3 p, q; if (!a.Rig.TryPoint(End(a), out p)) p = a.Middle; if (!b.Rig.TryPoint(End(b), out q)) q = b.Middle; var d = q - p; var flat = PitNav.Flat(d).normalized; float t = a.Rig.ActionTime, off = 0f, high = 0f; bool hot = SplitEnds.SwungBy(a) && t > .16f && t < .62f; if (SplitEnds.SwungBy(a)) { off = Mathf.Lerp(-1.5f, 1.5f, Mathf.InverseLerp(.16f, .62f, t)); high = -.2f; }
            Me.Pos = (p + q) * .5f + Vector3.Cross(Vector3.up, flat) * off + Vector3.up * high; Me.FaceNow(Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg - 90f); Me.Yaw = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg - 90f; Me.Scale = Mathf.Clamp(d.magnitude / 3.7f, .45f, 1.7f); Beacon(Me.Rig.Point("middle"), .4f, dt); if (!hot) { swung = false; had.Clear(); return; } if (!swung) { swung = true; had.Clear(); }
            var from = Me.Pos - flat * d.magnitude * .5f; float line = Me.Pos.y - .12f; foreach (var body in Run.Bodies)
            {
                if (!body.Owned || !body.Standing || had.Contains(body)) continue; var r = PitNav.Flat(body.Chest - from); float along = Vector3.Dot(r, flat), far = (r - flat * along).magnitude; if (along < -.2f || along > d.magnitude + .2f || far > .55f) continue; had.Add(body); if (body.Head.y < line) { Run.Dodged(body); continue; } Land(blow, body, Me.Pos);
            }
        } readonly PitBlow blow = new PitBlow { Damage = 13f, Push = 4f, Sound = "hit" };
        internal override void Died(int by) { if (by < 0 && (a == null || b == null)) return; foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Brain is SplitEnds s) s.Cut(); }
        internal override void Fell(Vector3 push) { if (!Run.Quiet) { Run.Sound.Play("braid_cut", Me.Pos, 1f); Me.Rig.Play("cut", 1f, true); Fx.Pop(PitBit.Star, Me.Pos, .3f, 1.8f, .25f, Color.white); } }
    }

    /// <summary>PALLBEARER, a sad pale bear with a coffin on his shoulder. The question: when is it my turn? The answer: while he loads; hit the glowing charge and it goes off backward. Variant 7 sits on a hearse and races the van.</summary>
    internal sealed class Pallbearer : TourBrain
    {
        float charge; PitRig car; internal static PitVan Van; internal override float Shy { get { return 5f; } }
        internal override void Setup() { Stagger = 0f; Me.Heft = 6f; GutsInk = new Color(.9f, .92f, 1f); On("do_shoot", TourShots.Coffin, "muzzle"); On("misfire", "burst", () => { var at = Me.Rig.Point("charge"); Run.Boom(at, 1.6f, TourShots.Ear, "boom"); }); if (Me.Variant != 7) return; Drives = Rooted = Fireproof = true; Me.Flying = true; Me.Hp = Me.Most *= .62f; var m = Run.Quiet ? null : Run.Prop("hornhearse"); if (m != null) car = new PitRig(m, Run.Stage, "Hearse of " + Me.Id); }
        internal override void Gone() { car?.Dispose(); car = null; }
        protected override IEnumerator Enter() { if (Me.Variant != 7) yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Me.Variant == 7) { Loop("ride"); yield return Still(Rnd(1.2f, 2f)); } else yield return Circle(8.5f, Rnd(1.1f, 2f), .8f); yield return Claim2(); if (!Turn) { Free(); yield break; } charge = 0f;
            yield return Tell("tell_shoot", false, true, "muzzle"); yield return Do("do_shoot", 1f, Van != null ? T.Chest : Ahead(TourShots.Coffin.Speed, .7f)); Free(); Hold(PitMood.Open, true); Me.Act("load", 1f, true); for (float t = 0f; t < 3.3f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Hold(PitMood.Open, false); Me.Rest();
        }
        IEnumerator Claim2() { Turn = false; for (float t = 0f; t < 5f && T != null; t += .4f) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } if (Me.Variant == 7) yield return Still(.4f); else yield return Circle(8.5f, .4f, .7f); } }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? WeakShape(shape) ? 1.4f : 1f : .6f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Doing("load") && At(at, "charge", .7f)) { charge += amount; if (charge > 60f) { charge = 0f; Me.Rethink(Misfire(by)); } } return amount; }
        IEnumerator Misfire(int by) { Me.Act("misfire"); yield return .25f; Me.Wound(Me.Most * .3f, Me.Middle, Vector3.zero, PitPain.Bash, by, 0f); yield return Still(1.1f); yield return Lies("sit", 2.6f); }
        internal override void Frame(float dt)
        {
            if (!Me.Dead && Doing("load")) Beacon(Me.Rig.Point("charge"), .7f, dt); if (car == null) return; var road = Me.Pos - Vector3.up * 1.72f; if (Me.Dead) { fled += dt; road += new Vector3(fled * fled * (Me.Id % 2 == 0 ? 6f : -6f), 0f, -fled * 9f); } car.Root.SetPositionAndRotation(road, Quaternion.Euler(0f, 0f, 0f) * Quaternion.Euler(0f, Me.Dead ? fled * 160f : 0f, 0f)); car.Light = Me.Rig.Light; car.Step(dt);
        } float fled;
        /// <summary>Host, on the road: beside or before the van, a little to and fro.</summary>
        internal float S = -26f, X, Ahead_ = 9f; internal override void Drive(float dt) { if (Van == null) return; S = Mathf.MoveTowards(S, Ahead_ + Mathf.Sin(Me.Age * .8f + Me.Id) * 1.6f, dt * 9f); /* coming up from behind it takes the free side */ if (S < 9f && Mathf.Abs(X - Van.X) < Van.Wide * .85f) X = Mathf.MoveTowards(X, Van.X + (X >= Van.X ? Van.Wide : -Van.Wide), dt * 5f); Me.Pos = Van.Place(Van.Dist + S, X, 1.72f); Me.Vel = Me.Want = Vector3.zero; if (T != null) Me.Face(T.Feet); }
        internal override void Fell(Vector3 push) { if (Me.Variant == 7) { Linger = Mathf.Max(Linger, 1.6f); Run.Boom(Me.Pos, 1.8f, TourShots.Pumpkin, "boom"); } }
    }

    /// <summary>DEADHEAD throws his head and then has to find it. The question: whose head is that? The answer: yours, if you catch it (a free hand that grips). Throw it far away: he runs after it, and as long as he is without it he is an easy one.</summary>
    internal sealed class Deadhead : TourBrain
    {
        internal const int WordCatch = 41; internal enum Where { On, Flies, Held, Tossed, Lies } internal Where Head; internal static int Caught; Vector3 at, v; int holder = -1, grip = -1; float since, fed; PitRig head; PitShot shot; bool asked;
        internal override void Setup() { Stagger = .6f; GutsInk = TourShots.Ear; var m = Run.Quiet ? null : Run.Prop("loosehead"); if (m != null) { head = new PitRig(m, Run.Stage, "Head of " + Me.Id); head.Root.gameObject.SetActive(false); } On("do_throw", "fire", () => { shot = Shoot(TourShots.Head, "handR", Me.Aim); Set(Where.Flies); asked = false; if (!Run.Quiet) Run.Sound.Play("deadhead_laugh", Me.Middle, 1f); }); On("fetch", "snap", () => Set(Where.On)); }
        internal override void Gone() { head?.Dispose(); head = null; }
        void Set(Where to) { Head = to; since = 0f; if (to == Where.On) { holder = grip = -1; } }
        /// <summary>It has landed (every machine).</summary>
        internal void Fell_(Vector3 where) { if (Head != Where.Flies) return; at = Run.OnFloor(where) + Vector3.up * .2f; Set(Where.Lies); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Head != Where.On) { yield return Look_(); yield break; } yield return Circle(6.5f, Rnd(.8f, 1.6f)); yield return Seek(4f, 9f, 9f, 3.4f); yield return Claim(false, 6.5f, 4f); if (!Turn && Me.Age - fed < 8f) { Free(); yield break; } /* nobody makes him wait forever */ if (!SeesT) { yield return Seek(3f, 8f, 6f, 3.4f); if (!SeesT) { Free(); yield return Approach(5f, 3f); yield break; } } fed = Me.Age;
            yield return Tell("tell_throw", true, true, "head"); yield return Do("do_throw", 1f, Ahead(TourShots.Head.Speed, .6f)); Free(); Loop("headless"); yield return Still(.8f);
        }
        /// <summary>He feels his way about, and once it lies somewhere he runs there.</summary>
        IEnumerator Look_()
        {
            float lost = 0f; while (Head != Where.On) { lost += Dt; if (Head == Where.Lies) { if (PitNav.Flat(at - Me.Pos).magnitude < 1f || lost > 14f) { Me.Face(at); yield return Do("fetch"); Run.Script?.Tell("f7head", Me.Id, (int)Where.On, Vector3.zero, ""); Set(Where.On); break; } Loop("chase"); Me.Walk(at, 1.5f); } else if (Head == Where.Flies) { Loop("headless"); if (since > 5f) Fell_(Me.Pos + Me.Front * 3f); } else { Loop("search"); var b = holder >= 0 && holder < Run.Bodies.Count ? Run.Bodies[holder] : null; if (b != null && PitNav.Flat(b.Feet - Me.Pos).magnitude > 2.6f) Me.Walk(b.Feet, .8f); if (since > 9f && Head == Where.Held) Run.Script?.Tell("f7head", Me.Id, (int)Where.Tossed, Vector3.up * 2f, holder.ToString()); } yield return null; } Me.Rest();
        }
        internal override void Heard(int word, PitBody from) { if (word != WordCatch || from == null || Head != Where.Flies && Head != Where.Lies) return; Run.Script?.Tell("f7head", Me.Id, (int)Where.Held, Vector3.zero, from.Index.ToString()); }
        /// <summary>Every machine: what the host says about the head.</summary>
        internal void Told(Where what, Vector3 way, string who)
        {
            int by; if (!int.TryParse(who, out by)) by = -1; if (what == Where.Held) { holder = by; Caught++; if (shot != null) Run.Shots.End(shot, false); Set(Where.Held); if (!Run.Quiet) { Run.Sound.Play("deadhead_laugh", Me.Middle, .8f); } } else if (what == Where.Tossed) { var b = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; at = b == null ? Me.Pos + Vector3.up : b.Chest + b.Look * .45f; v = way; Set(Where.Tossed); } else Set(what);
        }
        internal override void Frame(float dt)
        {
            since += dt; if (Me.Dead) { if (head != null) head.Root.gameObject.SetActive(false); return; } if (Head != Where.On) Beacon(Me.Rig.Point("neck"), .45f, dt); if (Head == Where.Flies) Catch(); else if (Head == Where.Held) Carry(); else if (Head == Where.Tossed) { v += Vector3.down * 9f * dt; var step = v * dt; RaycastHit hit; if (since > 4f) { at = Run.OnFloor(at) + Vector3.up * .2f; Set(Where.Lies); } else if (step.sqrMagnitude > 1e-7f && Physics.SphereCast(at, .16f, step.normalized, out hit, step.magnitude + .02f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { if (hit.normal.y > .6f && v.magnitude < 5f || hit.normal.y > .6f) { at = Run.OnFloor(at) + Vector3.up * .2f; Set(Where.Lies); if (!Run.Quiet) Run.Sound.Play("thump", at, .8f); var b = holder >= 0 && holder < Run.Bodies.Count ? Run.Bodies[holder] : null; if (b != null && b.Owned) Run.BlastFoes(at, 1.3f, 30f, 4f, b); } else v = Vector3.Reflect(v, hit.normal) * .5f; } else at += step; }
            if (head == null) return; bool on = Head == Where.Held || Head == Where.Tossed || Head == Where.Lies; if (head.Root.gameObject.activeSelf != on) head.Root.gameObject.SetActive(on); if (!on) return; string clip = Head == Where.Held ? "held" : Head == Where.Tossed ? "fly" : "laugh"; if (head.Action != clip) head.Play(clip, 1f, true); var turn = Quaternion.LookRotation(PitNav.Flat(Run.Eye - at).sqrMagnitude > .01f ? PitNav.Flat(Run.Eye - at) : Vector3.forward); if (Head == Where.Tossed) turn *= Quaternion.Euler(since * 500f, 0f, 0f); head.Root.SetPositionAndRotation(at, turn); head.Light = Me.Rig.Light; head.Step(dt);
        }
        /// <summary>A gripping hand in its way, on the machine of that hand.</summary>
        void Catch()
        {
            if (shot == null || shot.Gone || asked) return; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitSelf you) { for (int h = 0; h < 2; h++) { if (h == you.Main && you.Tools.Held != null) continue; var hand = you.Hands[h]; if (!hand.Tracked || Vector3.Distance(hand.At, shot.At) > (hand.Grip > .5f ? .5f : .2f)) continue; grip = h; PitSelf.Buzz(h, 1f, .15f); Ask(b); return; } }
                else if (b is PitPuppet p && p.Pilot != null && Vector3.Distance(b.Chest, shot.At) < 1.2f) { asked = true; if ((Me.Id * 7 + (int)(Run.Clock * 3f)) % 10 < p.Pilot.Skill * 7f) Ask(b); return; }
            }
        }
        void Ask(PitBody b) { asked = true; if (Run.Host) Heard(WordCatch, b); else Run.Net?.Word(Me, WordCatch); }
        void Carry()
        {
            var b = holder >= 0 && holder < Run.Bodies.Count ? Run.Bodies[holder] : null; if (b == null) return; var you = b as PitSelf; if (you == null || grip < 0) { at = b.Chest + b.Look * .45f + Vector3.up * .1f; if (b.Owned && b is PitPuppet && since > 1.2f) Toss(b, (PitNav.Flat(b.Chest - Me.Pos).normalized * 6f + Vector3.up * 3.5f)); return; }
            var hand = you.Hands[grip]; at = hand.At + hand.Forward * .12f; if (hand.Grip > .35f && since < 8f || since < .15f) return; var way = hand.V * 1.35f; if (way.magnitude < 2f) way = you.Look * 3f + Vector3.up * 1.5f; Toss(b, Vector3.ClampMagnitude(way, 13f));
        }
        void Toss(PitBody b, Vector3 way) { grip = -1; Set(Where.Tossed); v = way; at = b.Chest + b.Look * .45f; Run.Script?.Request("f7toss", Me.Id, way, b.Index.ToString(), b); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Head != Where.On ? 1.7f : .9f; }
    }

    /// <summary>GRAVE DANCER, two left feet and neither of them his. While he taps and claps, the whole crowd walks faster. The question: who drives them on? The answer: the one with the glowing shoes.</summary>
    internal sealed class GraveDancer : TourBrain
    {
        float shoes, slid = -9f; bool roof; internal override bool Roosts { get { return false; } } internal override float Shy { get { return 3f; } }
        internal override void Setup() { Stagger = 0f; Guts = PitBit.Star; GutsInk = TourShots.Bone; On("do_kick", new PitBlow { Damage = 9f, Reach = 1.7f, Arc = 50f, Push = 4f }); roof = Me.Variant == 1; if (roof) { Rooted = true; Me.Flying = true; } }
        protected override IEnumerator Life()
        {
            if (T == null) { Loop("tap"); yield return .4f; yield break; } if (roof) { if (Me.Age > 34f || Me.Age > 9f && Alive("fan") < 4) { Me.Rethink(Slips()); yield break; } /* the last ones come: nobody has to look for a dancer on a roof */ Loop("tap"); yield return Rest(Rnd(3f, 4.5f)); Loop("clap"); yield return Rest(2f); yield break; } if (Far < 3f) { yield return Claim(true, 2.6f, 1f); if (Turn && Far < 2.4f) yield return Strike("kick"); Free(); } else if (Far > 11f) yield return Approach(8f, 4f); yield return Circle(6f, Rnd(1.2f, 2f), .9f); Loop(Chance(.5f) ? "tap" : "clap"); yield return Rest(Rnd(2f, 3f)); Me.Rest();
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.6f : WeakShape(shape) ? .8f : .7f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Doing("slip") || Doing("floor") || Doing("up")) return amount; if (At(at, "shoeL", .42f) || At(at, "shoeR", .42f)) shoes += amount; if (shoes > 26f || roof && Me.Hp - amount < Me.Most * .5f) { shoes = 0f; Me.Rethink(Slips()); return amount; } if (!roof && Me.Age - slid > 3.4f) { slid = Me.Age; Me.Rethink(Slide()); } return amount;
        }
        IEnumerator Slide() { Free(); var side = Me.Rig.Root.right; float way = Chance(.5f) ? 1f : -1f; if (!Run.Floor.Nav.Walkable(Me.Pos + side * way * 1.5f)) way = -way; Me.Act("slide"); for (float t = 0f; t < .7f; t += Dt) { var next = side * way * 2.3f; if (Run.Floor.Nav.Walkable(Me.Pos + next.normalized * .5f)) Me.Go(next); if (T != null) Me.Face(T.Feet); yield return null; } }
        IEnumerator Slips()
        {
            Free(); if (roof) { roof = false; var from = Me.Pos; var to = from + PitNav.Flat(Goal - from).normalized * 2.2f; int n = Run.Floor.Nav.Nearest(new Vector3(to.x, PitStage.Home.y, to.z), 4f); to = n >= 0 ? Run.Floor.Nav.Place(n) : Run.OnFloor(to); Me.Act("slip"); Hold(PitMood.Air, true); for (float t = 0f; t < .55f; t += Dt) { float k = t / .55f; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (1.6f * k * (1f - k)); yield return null; } Me.Pos = to; Hold(PitMood.Air, false); Me.Flying = false; Rooted = false; yield return Still(.4f); } else yield return Do("slip"); yield return Lies("floor", 3f); yield return Do("up");
        }
        internal override void Frame(float dt) { if (Me.Dead) return; bool drives = Doing("tap") || Doing("clap"); if (drives) Fan.Driven = Run.Clock; if (Doing("floor")) Beacon(Me.Middle, .9f, dt); else if (drives && !Run.Quiet) Beacon(Me.Rig.Point("shoeL"), .4f, dt); }
    }

    // ---------------------------------------------------------------- what stands around and can be shot; nobody has to beat it

    internal abstract class RoadThing : TourBrain
    {
        internal override float Shy { get { return 6f; } } internal override bool Worth { get { return false; } } internal override bool Answers { get { return false; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Me.Flying = true; Stagger = 0f; Linger = .2f; Guts = PitBit.Star; GutsCount = 8; Made(); } protected virtual void Made() { } internal override void Drive(float dt) { }
        protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } protected PitBody Who(int by) { return by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; }
    }
    /// <summary>A parked hearse. Hit the horn and it honks for eight seconds: every fan goes there and dances round it.</summary>
    internal sealed class HornHearse : RoadThing
    {
        internal static int Honks; internal override bool Worth { get { return Me.Age > again && Alive("fan") > 9; } } float again = -9f, tick; protected override void Made() { Me.Hp = Me.Most = 9999f; GutsInk = TourShots.Pumpkin; } internal bool On_ { get { return Doing("honk"); } }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Me.Age < again || !At(at, "horn", 1.1f)) return 0f; again = Me.Age + 15f; Honks++; Fan.Lure(Me.Rig.Point("horn"), Run.Clock + 8f); Me.Rethink(Honk()); return 0f; }
        IEnumerator Honk() { Me.Act("honk", 1f, true); yield return Still(8f); Me.Rest(); }
        internal override void Frame(float dt) { if (Run.Quiet) return; if (On_) { if ((tick -= dt) < 0f) { tick = 1.2f; var at = Me.Rig.Point("horn"); Run.Sound.Play("hearse_horn", at, 1f); Fx.Pop(PitBit.Ring, at, .4f, 4.5f, .6f, gold); Fx.Burst(PitBit.Note, at, 3, 2.5f, .3f, .9f, gold, -1f); } } else if (Me.Age > again && Run.Alive > 2) Beacon(Me.Rig.Point("horn"), .5f, dt, gold); } static readonly Color gold = new Color(1f, .82f, .25f);
    }
    /// <summary>A red barrel: a hit lights it, half a second later it goes up.</summary>
    internal sealed class Keg : RoadThing
    {
        protected override void Made() { Me.Hp = Me.Most = 60f; GutsInk = TourShots.Keg.Ink; } int by_ = -1; bool lit; internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (by >= 0) by_ = by; if (!lit) { lit = true; Me.Rethink(Fuse()); } return 0f; }
        IEnumerator Fuse() { Me.Act("armed", 1f, true); yield return Still(.55f); var at = Me.Pos + Vector3.up * .6f; Run.Kill(Me, by_, Vector3.zero); Run.BlastFoes(at, 3.8f, 190f, 7f, Who(by_)); }
        internal override void Fell(Vector3 push) { if (!Doing("armed")) return; /* cleared away with its room */ var at = Me.Pos + Vector3.up * .6f; Run.Boom(at, 3.4f, new Color(1f, .5f, .2f), "boom"); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, at) < 2.5f) b.Hurt(12f, at, PitPain.Fire, (b.Chest - at).normalized * 5f); }
    }
    /// <summary>A piano on a rope over the street. One good hit on the rope, one last chord.</summary>
    internal sealed class HangingPiano : RoadThing
    {
        const float Under = 1.26f; /* so far below its middle it ends in pieces */ float v; bool down; protected override void Made() { Me.Hp = Me.Most = 26f; Linger = 3f; GutsInk = TourShots.Bone; } protected override IEnumerator Life() { Loop("idle"); yield return 5f; } internal override float Factor(int shape, PitPain pain, PitBody by) { return .6f; }
        internal override void Fell(Vector3 push) { Me.Rig.Play("fall", 1f, true); if (!Run.Quiet) Run.Sound.Play("whistle_fall", Me.Pos, 1f); }
        internal override void Frame(float dt)
        {
            if (!Me.Dead) { Beacon(Me.Rig.Point("rope"), .6f, dt, new Color(1f, .82f, .25f)); return; } if (down) return; v += 13f * dt; Me.Pos += Vector3.down * v * dt; var floor = Run.OnFloor(new Vector3(Me.Pos.x, Me.Pos.y, Me.Pos.z)); if (Me.Pos.y - v * dt > floor.y + Under && Me.DeadFor < 2.5f) return; down = true; Me.Pos.y = floor.y + Under; Me.Rig.Play("smash", 1f, true); Run.Boom(floor + Vector3.up * .5f, 3.6f, TourShots.Bone, "piano_smash"); if (!Run.Quiet) Fx.Burst(PitBit.Note, floor + Vector3.up, 22, 6f, .4f, 1.4f, Color.white, 1f); if (Run.Host) Run.BlastFoes(floor + Vector3.up * .6f, 5.4f, 420f, 9f, Who(Me.LastBy)); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && PitNav.Flat(b.Feet - floor).magnitude < 2.4f) b.Hurt(16f, floor, PitPain.Bash, (b.Feet - floor).normalized * 5f + Vector3.up);
        }
    }
    /// <summary>A bell that has to be rung: anything that hits it does.</summary>
    internal sealed class TollBell : RoadThing
    {
        internal int Rings; internal override bool Worth { get { return Rings == 0; } } float at_ = -9f; protected override void Made() { Me.Hp = Me.Most = 9999f; GutsInk = new Color(1f, .82f, .25f); } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Me.Age - at_ < 1f) return 0f; at_ = Me.Age; Rings++; Me.Act("ring"); Run.Script?.Tell("sound", 100, 0, Me.Pos, "bell_ring"); return 0f; } internal override void Frame(float dt) { Beacon(Me.Middle, .8f, dt, new Color(1f, .82f, .25f)); }
    }

    /// <summary>The three small bones of an ear. They play the third bar: left, middle, right, and once more. The one that glows is next; a wrong one only rattles.</summary>
    internal sealed class EarBones : RoadThing
    {
        internal static int Next; /* every machine (word f7bone): how many were hit; 9: it is over */ internal int Played; internal Action<int> Hit; float last = -9f; protected override void Made() { Me.Hp = Me.Most = 9999f; GutsInk = TourShots.Bone; } int Now { get { return Next >= 6 ? -1 : Next % 3; } } /* they look at the player: their left is his right, and he reads from the left */ Vector3 Bone(int i) { return Me.Rig.Point("bone" + (3 - i)); }
        internal override bool Worth { get { return Now >= 0; } }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Now < 0 || Me.Age - last < .22f) return 0f; int best = 0; for (int i = 1; i < 3; i++) if ((Bone(i) - at).sqrMagnitude < (Bone(best) - at).sqrMagnitude) best = i; last = Me.Age; if (best != Now && Next >= 3) { Me.Act("hit" + (3 - best)); return 0f; } best = Now; /* the first time round every hit helps */
            Me.Act("hit" + (3 - best)); Run.Script?.Tell("sound", 100, 0, Bone(best), "bone_note" + (best + 1)); Played++; Hit?.Invoke(Played); return 0f;
        }
        internal override void Frame(float dt) { if (Run.Quiet) return; if (Now >= 0) Beacon(Bone(Now), 1.1f, dt, new Color(1f, .82f, .25f)); }
    }
}
#endif
