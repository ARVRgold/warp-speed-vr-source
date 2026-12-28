#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>BOTTOM BOUNCER: an old brass diving suit that lets nobody past. The question: how do I get at him? The answer: his front is brass, the hose on his back is not; swim round him, or shoot it when he has just missed with his harpoon. Then he whizzes round the room.</summary>
    internal sealed class BottomBouncer : SeaBrain
    {
        float hose; Vector3 whiz; int bumped; Action<PitFx> cable; internal override float Shy { get { return 5f; } } internal override bool Worth { get { return Me.Is(PitMood.Open) || T == null || Away(T) > 80f || Me.Share < .3f; } }
        internal override void Setup()
        {
            Me.TurnRate = 62f; Me.Heft = 6f; Stagger = 0f; Guts = PitBit.Ring; GutsInk = SeaShots.Brass; GutsCount = 20; On("swing", new PitBlow { Damage = 18f, Reach = 2.7f, Arc = 78f, Push = 5f, High = 3f, Sound = "thump" }); On("harpoon", SeaShots.Harpoon, "muzzle"); if (!Run.Quiet) { cable = Draw; Fx.Extra += cable; }
        }
        internal override void Gone() { if (cable != null) Run.Fx.Extra -= cable; }
        float Away(PitBody b) { return Vector3.Angle(Me.Front, PitNav.Flat(b.Feet - Me.Pos)); }
        bool Reach3 { get { var t = T; return t != null && Mathf.Abs(t.Chest.y - Me.Middle.y) < 2.4f; } }
        protected override IEnumerator Life()
        {
            if (!stands) { stands = true; ground = Run.OnFloor(Me.Pos); } if (T == null) { yield return .3f; yield break; } bool shoots = Chance(.6f) || !Reach3; yield return Approach(shoots ? 9f : 2.3f, Rnd(2.2f, 3.6f)); if (T == null) yield break;
            if (Far < 3f && Reach3) { yield return Claim(true, 2.6f, 1.2f); if (Turn) { yield return Swing_(); Free(); Hold(PitMood.Open, true); yield return Still(1f); Hold(PitMood.Open, false); } else Free(); yield break; }
            yield return Claim(false, 7f, 2f); if (!Turn || !SeesT || Far > 15f) { Free(); yield return Rest(.4f); yield break; }
            // The harpoon: he aims with a line of light, that is the warning.
            yield return Wind("aim", 1.15f, true, true, "muzzle"); yield return Do("harpoon", 1f, Ahead(SeaShots.Harpoon.Speed, .5f)); bool got = false; for (float t = 0f; t < 1.3f && !got; t += Dt) { foreach (var b in Run.Bodies) if (Hooked(b)) got = true; yield return null; }
            Free(); if (got) { Me.Act("reel", 1f, true); for (float t = 0f; t < 2.4f; t += Dt) { bool on = false; foreach (var b in Run.Bodies) if (Hooked(b)) { on = true; Me.Face(b.Feet); } if (!on || Far < 2.4f) break; yield return null; } Me.Rest(); if (Far < 3.4f && Reach3) yield return Swing_(); }
            Hold(PitMood.Open, true); yield return Still(1.5f); Hold(PitMood.Open, false); // his cable is still out: the moment to get behind him
        }
        /// <summary>A friend's machine knows best who hangs on the hook there; the host only sees its own, so for friends distance counts.</summary>
        bool Hooked(PitBody b) { return b.Standing && b.Grip != null && b.Grip.By == Me; }
        IEnumerator Swing_() { if (T == null) yield break; float want = Mathf.Max(.75f, .9f * Run.Level.Tell) + (Watched ? 0f : .3f); Me.Say("_tell"); Me.Act("swing", .55f / want, true, T.Chest); bool shown = false; Hold(PitMood.Hot, true); for (float t = 0f; t < want + .1f; t += Dt) { if (t < want - .3f && T != null) Me.Face(T.Feet); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, null, true); } yield return null; } Hold(PitMood.Hot, false); yield return Still(.35f); Me.Rest(); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Me.Is(PitMood.Stunned) || Doing("stagger")) return 1.5f; if (shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak) return 1.25f; if (by == null) return .5f; return Away(by) < 75f ? .45f : 1f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && !Drives && !Me.Is(PitMood.Stunned) && OnWeak(at)) { hose += amount * (pain == PitPain.Cut ? 2f : 1f); if (hose > Me.Most * .3f) { hose = 0f; whiz = (Me.Front + Vector3.up * .5f + Quaternion.Euler(0, Rnd(-60f, 60f), 0) * Me.Front).normalized; last = by; whizFrom = stands ? ground.y : Me.Pos.y; Me.Rethink(Whizz()); } } return amount; } int last = -1; float whizFrom;
        /// <summary>The hose is off: round the room like a balloon, over everybody's head, then flat on his back.</summary>
        IEnumerator Whizz()
        {
            Free(); Say_("hose_whizz"); Drives = true; bumped = 0; Me.Act("whizz", 1f, true); for (float t = 0f; t < 2.8f; t += Dt) yield return null; Drives = false; var to = Landing(Me.Pos); for (float t = 0f; t < 1.4f && (Me.Pos - to).magnitude > .2f; t += Dt) { Hold(PitMood.Air, true); Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.MoveTowards(Me.Pos, to, 11f * Dt); yield return null; }
            Me.Pos = to; Hold(PitMood.Air, false); Run.Script?.Tell("sound", 100, 0, Me.Pos, "thump"); Hold(PitMood.Stunned, true); Me.Act("stagger", 1f, true); Me.Wound(Me.Most * .34f, Me.Middle, Vector3.zero, PitPain.Bash, last, 0f); yield return Still(2.8f); Hold(PitMood.Stunned, false); Me.Rest();
        }
        /// <summary>His ground: where he was called to, and whatever one can walk to from there. On a boiler or a balcony he would stand like on an island: he finds no way down, and nobody down here gets behind him (Dec 26, 2026: a player could not reach his hose for a minute).</summary>
        Vector3 ground; bool stands; float off, ask;
        bool Mine(Vector3 at) { if (Mathf.Abs(at.y - ground.y) > .9f || Run.Floor.RoomAt(at + Vector3.up * .3f) != Me.Room) return false; if (PitNav.Flat(at - ground).magnitude < 1f) return true; float far; return Run.Floor.Nav.Way(at, ground, true, out far) != Vector3.zero; }
        /// <summary>The place of his own ground nearest to this one.</summary>
        Vector3 Landing(Vector3 near) { if (!stands) return Run.OnFloor(near); var nav = Run.Floor.Nav; for (float r = 0f; r < 16f; r += .8f) for (int i = 0; i < (r == 0f ? 1 : 10); i++) { var p = new Vector3(near.x, ground.y, near.z) + Quaternion.Euler(0f, i * 36f + r * 30f, 0f) * Vector3.forward * r; int n = nav.NearestHere(p, .8f, true, Me.Room); if (n < 0) continue; var at = nav.Place(n); if (Mine(at)) return at; } return ground; }
        /// <summary>Host: off his ground for three seconds, by whatever way he got there: he jumps down again, and says so: a red ring where he will land, then a wave to jump over.</summary>
        void Watch(float dt) { if (!Run.Host || !stands || Drives || Me.Is(PitMood.Air | PitMood.Stunned)) return; if ((ask -= dt) > 0f) return; ask = .5f; off = Mine(Me.Pos) ? 0f : off + .5f; if (off < 3f) return; off = 0f; Debug.Log("DEEP diver jumps down from " + (Me.Pos - PitStage.Home).ToString("0.0")); Me.Rethink(Leap()); }
        IEnumerator Leap()
        {
            Free(); var to = Landing(T == null ? Me.Pos : T.Feet + PitNav.Flat(Me.Pos - T.Feet).normalized * 3.2f); Run.Script?.Tell("stomp", 120, 0, to); Me.Act("swing", .5f, true, to); for (float t = 0f; t < .7f; t += Dt) { Me.Face(to); Me.Vel = Me.Want = Vector3.zero; yield return null; }
            var from = Me.Pos; float high = Mathf.Max(from.y, to.y) + 1.1f; for (float t = 0f; t < 1f; t += Dt / .5f) { Hold(PitMood.Air, true); Me.Vel = Me.Want = Vector3.zero; var p = Vector3.Lerp(from, to, t); p.y = Mathf.Lerp(Mathf.Lerp(from.y, high, t), Mathf.Lerp(high, to.y, t), t); Me.Pos = p; yield return null; }
            Me.Pos = to; Hold(PitMood.Air, false); Run.Script?.Tell("stomp", 0, 1, to); Hold(PitMood.Open, true); Me.Rest(); yield return Still(1.6f); Hold(PitMood.Open, false);
        }
        void Say_(string sound) { Run.Script?.Tell("sound", 100, 0, Me.Middle, sound); }
        internal override void Drive(float dt)
        {
            var step = whiz * 8.5f * dt; RaycastHit hit; var mid = Me.Pos + Vector3.up * 1.1f; if (Physics.SphereCast(mid, .6f, whiz, out hit, step.magnitude + .1f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { whiz = Vector3.Reflect(whiz, hit.normal); whiz.y = Mathf.Clamp(whiz.y, -.5f, .6f); whiz.Normalize(); bumped++; } else Me.Pos += step; whiz = Quaternion.Euler(0, 95f * dt, 0) * whiz; Me.Pos.y = Mathf.Min(Me.Pos.y, whizFrom + 3f); /* not up onto a balcony nobody can reach */ Me.Pos = Run.Floor.Inside(Me.Pos, Me.Room, .65f, 2.4f); Me.FaceNow(Me.Yaw + 420f * dt);
            foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Room == Me.Room && f.Targetable && f.SinceHurt > .5f && f.Gap(mid, mid) < .7f) { var by = last >= 0 && last < Run.Bodies.Count ? Run.Bodies[last] : null; Run.Strike(f, -1, 45f, f.Middle, whiz, by, 5f); }
        }
        internal override void Frame(float dt)
        {
            if (!Drives) KeepIn(); if (Me.Dead) return; Watch(dt); bool off = Doing("whizz"); Roll = off ? Mathf.Sin(Me.Age * 9f) * 40f : Mathf.Lerp(Roll, 0f, dt * 6f); Lean = off ? Mathf.Cos(Me.Age * 7f) * 45f : Mathf.Lerp(Lean, 0f, dt * 6f); if (Run.Quiet) return;
            var hose = Me.Rig.Point("hose"); if (off) { if ((puff -= dt) < 0f) { puff = .03f; Fx.Burst(PitBit.Ring, hose, 2, 4f, .12f, .9f, SeaShots.Foam, -1.5f, -Me.Front); } } else Beacon(hose, .3f, dt);
        }
        float puff; void Draw(PitFx fx)
        {
            if (Me.Dead) return; var from = Me.Rig.Point("muzzle"); if (Doing("aim")) { var t = T; if (t == null) return; float k = Mathf.Repeat(Me.Age * 9f, 1f); fx.Cord(from, t.Chest + Vector3.down * .25f, .02f, new Color(1f, .25f, .15f, .45f + .4f * k), Run.Eye); return; }
            foreach (var s in Run.Shots.Live) if (s.By == Me && s.Kind == SeaShots.Harpoon) { Cable(fx, from, s.At); return; } foreach (var b in Run.Bodies) if (b.Grip != null && b.Grip.By == Me) Cable(fx, from, b.Chest + Vector3.down * .3f);
        }
        /// <summary>Ends at arm's length: a cable right before the eyes would be as thick as a tree.</summary>
        void Cable(PitFx fx, Vector3 a, Vector3 b) { var back = a - b; float far = back.magnitude; if (far < 1.2f) return; if ((b - Run.Eye).magnitude < 1f) b += back / far * .9f; fx.Cord(a, b, .03f, new Color(.16f, .12f, .1f, 1f), Run.Eye); }
    }

    /// <summary>HAMMERHEAD: comes in a straight line, from any side. The question: where will it be? The answer: not where I am going; aside, and the hammer sticks in the wall for three seconds: that is the moment for its neck.</summary>
    internal sealed class Hammerhead : SeaBrain
    {
        internal static Action<PitFoe, Vector3> Crash; /// <summary>Host: what the hammer struck (gates in THE DROP).</summary>
        internal Vector3? Ram; internal bool Rides; Vector3 dir; readonly PitBlow butt = new PitBlow { Damage = 19f, Push = 5f, Pain = PitPain.Bash, Sound = "thump" }; internal override float Shy { get { return 6.5f; } }
        internal override void Setup() { Afloat(170f); Tough(1.45f); Stagger = .5f; ReelSeconds = 1.2f; Me.Heft = 4f; GutsInk = new Color(1f, .35f, .2f); }
        internal override bool Worth { get { return true; } }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } float side = Chance(.5f) ? 1f : -1f, a = Bearing(T), far = Few ? 6.5f : Rnd(7f, 9.5f), up = Rnd(-.6f, 2f), want = Rnd(1.4f, 2.8f);
            // Round him in a wide ring.
            for (float t = 0f; t < want && T != null; t += Dt) { a += side * 26f * Dt; var d = Round(T, a, far, up) - Me.Pos; Me.Go(Vector3.ClampMagnitude(d * 1.4f, Me.Speed)); if (Me.Bumped) { Me.Bumped = false; side = -side; } Me.Face(Me.Vel.sqrMagnitude > 1f ? Me.Pos + Me.Vel : T.Feet); yield return null; }
            Turn = false; for (float t = 0f; t < 2.5f && !Turn && T != null; t += Dt) { Turn = Run.Tokens.Take(Me, Me.Target, true); a += side * 26f * Dt; Me.Go(Vector3.ClampMagnitude((Round(T, a, far, up) - Me.Pos) * 1.4f, Me.Speed)); yield return null; } if (!Turn || !SeesT) { Free(); yield return .2f; yield break; }
            yield return Dash(null, 9.5f); Free();
        }
        /// <summary>Tell, then a straight line past the target until something solid stops it.</summary>
        internal IEnumerator Dash(Vector3? at, float speed)
        {
            float want = Mathf.Max(.75f, .95f * Run.Level.Tell) + (Watched || at.HasValue ? 0f : .4f); Me.Say("_tell"); Me.Act("tell", .8f / want, true, at ?? (T != null ? T.Chest : Me.Aim)); Hold(PitMood.Hot, true); bool shown = false; for (float t = 0f; t < want; t += Dt) { Me.Go(-Me.Front * .5f); Me.Face(at ?? (T != null ? T.Chest : Me.Aim)); if (!shown && t > want - .36f) { shown = true; Run.Glint(Me, "head", false); } yield return null; }
            var goal = at ?? (T == null ? Me.Pos + Me.Front * 6f : T.Chest + T.Velocity * (.3f * Run.Level.Lead)); dir = (goal - Me.Pos).normalized; float most = Vector3.Distance(goal, Me.Pos) + (at.HasValue ? 3f : 7.5f); swept = 0; Me.Act("charge", 1f, true, goal); Drives = true; hit = false; ran = 0f; pace = speed; while (!hit && ran < most) yield return null; Drives = false; Me.Vel = dir * 3f; Hold(PitMood.Hot, false);
            if (hit) { Crash?.Invoke(Me, Me.Rig.Point("head")); Hold(PitMood.Open, true); Me.Act("stuck", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "bouncer_do_slam"); yield return Still(3f); Hold(PitMood.Open, false); yield return Do("free"); } else { Me.Rest(); for (float t = 0f; t < .9f; t += Dt) { Me.Go(dir * 2.4f); yield return null; } }
        }
        bool hit; float ran, pace; internal override void Began(string clip) { if (clip == "charge") { swept = 0; Me.Say("_do"); } }
        internal override void Drive(float dt)
        {
            float v = pace * Mathf.Min(1f, .4f + ran * .25f); var step = dir * v * dt; ran += step.magnitude; RaycastHit wall; if (Physics.SphereCast(Me.Pos, .35f, dir, out wall, step.magnitude + 1.25f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { Me.Pos += dir * Mathf.Max(0f, wall.distance - 1.2f); hit = true; return; } Me.Pos += step; if (Run.Water.On && Me.Pos.y > Run.Water.Top - .6f) { Me.Pos.y = Run.Water.Top - .6f; dir.y = Mathf.Min(dir.y, 0f); dir.Normalize(); } var inside = Run.Floor.Inside(Me.Pos, Me.Room, .5f, .5f); if ((inside - Me.Pos).sqrMagnitude > .01f) { Me.Pos = inside; hit = true; } Me.Face(Me.Pos + dir);
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.6f : 1f; }
        internal override void Frame(float dt) { if (Me.Dead) return; if (!Drives && !Rides) Lost(dt, 9f); bool rush = Doing("charge"); if (!Doing("stuck") && !Doing("free")) Tilt(dt, 60f, rush ? 14f : 5f); if (rush) { Sweep(Me.Pos - Me.Front * .4f, Me.Rig.Point("head"), .42f, butt); Trail(dt, .03f); } else if (Doing("tell") && !Run.Quiet) Trail(dt, .05f); }
    }

    /// <summary>SCHOOL OF ROCK: forty small fish that are one big one. The question: what are they now? The answer: a fist comes straight, a mouth holds on; between two shapes they are only fish. Buckshot and wide swings take many at once, the golden one in the middle leads them.</summary>
    internal sealed class SchoolOfRock : SeaBrain
    {
        float shotAt = -1f; int volley; internal override float Shy { get { return 4.2f; } }
        internal override void Setup()
        {
            Afloat(220f); Tough(1.75f); Stagger = .38f; ReelSeconds = 1.3f; Me.Heft = 5f; Guts = PitBit.Drop; GutsInk = new Color(.8f, .92f, 1f); GutsCount = 26;
            On("bite", "strike", () => { swept = 0; foreach (var b in Run.Bodies) { Vector3 on; var at = Me.Rig.Point("mouth"); if (!b.Owned || !b.Standing || b.Miss(at, Me.Pos, out on) > .95f + PitBody.Thick) continue; b.Hurt(9f, Me.Pos, PitPain.Bash, Vector3.zero); Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 55f, Pull = 2.4f, Near = .2f, Damage = 2.5f, Every = .7f, Most = 1.9f }); } });
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } float a = Bearing(T), side = Chance(.5f) ? 1f : -1f, want = Rnd(1.1f, 2.2f); for (float t = 0f; t < want && T != null; t += Dt) { a += side * 34f * Dt; Me.Go(Vector3.ClampMagnitude((Round(T, a, 5.2f, .6f + .6f * Mathf.Sin(Me.Age)) - Me.Pos) * 1.6f, Me.Speed * 1.15f)); Me.Face(T.Feet); yield return null; }
            Turn = false; for (float t = 0f; t < 2.5f && !Turn && T != null; t += .25f) { Turn = Run.Tokens.Take(Me, Me.Target, true); if (!Turn) yield return Hover(5f, 1f, .25f, .7f); } if (!Turn || T == null) { Free(); yield break; }
            if (Chance(.6f)) { yield return Shape("fist", 3.1f); swept = 0; Me.Act("punch", 1f, true, T == null ? Me.Aim : T.Chest); var d = T == null ? Me.Front : (T.Chest - Me.Pos).normalized; for (float t = 0f; t < .75f; t += Dt) { Me.Go(d * (t < .5f ? 7.5f : 1f)); yield return null; } }
            else { yield return Shape("jaws", 2.6f); Me.Act("bite", 1f, true, T == null ? Me.Aim : T.Chest); var d = T == null ? Me.Front : (T.Chest - Me.Pos).normalized; for (float t = 0f; t < .7f; t += Dt) { Me.Go(d * (t < .45f ? 5.5f : 0f)); yield return null; } bool got = false; foreach (var b in Run.Bodies) got |= b.Grip != null && b.Grip.By == Me; if (got) { Me.Act("carry", 1f, true); var away = PitNav.Flat(d).normalized; for (float t = 0f; t < 1.5f; t += Dt) { Me.Go(away * 1.6f); yield return null; } foreach (var b in Run.Bodies) if (b.Grip != null && b.Grip.By == Me) Run.LetGo(b, false); } }
            Free(); Hold(PitMood.Open, true); yield return Do("scatter"); yield return Do("gather"); Hold(PitMood.Open, false); if (Chance(.2f)) yield return Do("shades");
        }
        IEnumerator Shape(string clip, float near) { float want = Mathf.Max(.7f, .85f * Run.Level.Tell) + (Watched ? 0f : .35f); Me.Say("_tell"); Me.Act(clip, .7f / want, true, T == null ? Me.Aim : T.Chest); Hold(PitMood.Hot, true); bool shown = false; for (float t = 0f; t < want && T != null; t += Dt) { var d = T.Chest - Me.Pos; Me.Go(d.normalized * Mathf.Clamp((d.magnitude - near) * 1.5f, -1.5f, 3f)); Me.Face(T.Feet); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, "mouth", clip == "fist"); } yield return null; } Hold(PitMood.Hot, false); }
        /// <summary>Several pellets in the same instant are buckshot; a blade or a club sweeps through many of them.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { float k = Me.Is(PitMood.Open) ? .8f : 1f; if (pain == PitPain.Shot) { bool many = Run.Clock - shotAt < .02f && volley == shape + 1000; shotAt = Run.Clock; volley = shape + 1000; return many ? k * 1.8f : k; } return pain == PitPain.Cut || pain == PitPain.Bash ? k * 1.6f : k; }
        readonly PitBlow fist = new PitBlow { Damage = 17f, Push = 5f, Pain = PitPain.Bash, Sound = "thump" };
        internal override void Began(string clip) { if (clip == "punch" || clip == "bite") { swept = 0; Me.Say("_do"); } }
        internal override void Frame(float dt) { if (Me.Dead) return; Lost(dt); Tilt(dt, 30f); Trail(dt, .1f); if (Doing("punch") && Me.Rig.ActionTime > .1f && Me.Rig.ActionTime < .62f) Sweep(Me.Pos, Me.Rig.Point("mouth"), .75f, fist); if (!Run.Quiet) Beacon(Me.Rig.Point("gold"), .16f, dt); }
        internal override void Fell(Vector3 push) { if (!Run.Quiet) { Fx.Burst(PitBit.Drop, Me.Pos, 34, 6f, .16f, 1.2f, new Color(.8f, .92f, 1f), 0f); Run.Sound.Play("swim_bubbles", Me.Pos, 1f); } }
    }
}
#endif
