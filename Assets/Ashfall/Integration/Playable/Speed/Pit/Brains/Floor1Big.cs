#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>SIR CUDDLES: a teddy knight who only wants a hug. The question: how do I get out of this embrace? The answer: punch the button seam. Each time he opens, a smaller, quicker and more desperate bear steps out.</summary>
    internal sealed class SirCuddles : Floor1Brain
    {
        static readonly float[] Size = { 1f, .72f, .5f }, Pace = { 1f, 1.55f, 2.3f }, Hurts = { 1f, .72f, .45f }; bool split, holding; int slayer = -1; float push; readonly PitBlow hug = new PitBlow { Damage = 4f, Reach = 2.3f, Arc = 42f, Push = 0f, Stoppable = false, Sound = "grab" }, slam = new PitBlow { Damage = 22f, Reach = 2.75f, Arc = 38f, Push = 8f };
        int V { get { return Mathf.Clamp(Me.Variant, 0, 2); } } internal override float Shy { get { return 3.6f; } }
        internal override void Setup()
        {
            Me.Scale = Size[V]; float k = Hurts[V]; hug.Damage *= k; slam.Damage *= k; hug.Then = Catch; On("do_hug", hug); On("do_slam", slam); Contact = new PitBlow { Damage = 20f * k, Radius = .95f * Me.Scale, Push = 8f, High = 1.7f * Me.Scale, Stoppable = false }; ContactEvery = 1.4f; Me.Heft = 7f * Me.Scale; Stagger = 0f; Me.TurnRate = 200f / Me.Scale; Guts = PitBit.Fluff; GutsInk = new Color(1f, .96f, .88f); GutsCount = 34;
        }
        void Catch(PitBody b) { float k = Hurts[V]; Run.Grab(b, new PitGrip { By = Me, Point = "grab", Strength = 30f + 62f * k, Pull = 3.6f, Near = .75f * Me.Scale + .3f, Damage = 6.5f * k, Every = .85f, Most = 5.5f }); }
        bool Holds { get { var t = T; return t != null && t.Grip != null && t.Grip.By == Me; } }
        protected override IEnumerator Life()
        {
            if (split) { yield return Split(slayer); yield break; } /* whatever cut him short: the next bear still has to come out */ holding = false; Hold(PitMood.Open, false); float s = Me.Scale, near = 1.9f * s + .3f; if (Far > 3.4f * s + 1f && SeesT && Chance(Far > 6f ? 1f : .8f)) { yield return Claim(true, 6f, 1.5f); if (Turn) { yield return Tumble(); yield break; } }
            yield return Approach(near, 5f, Pace[V] * (Far > 5f ? 1.45f : 1f)); yield return Claim(true, 3.2f * s + 1f, 2.5f); if (!Turn) yield break; if (Far > near + .5f) yield return Approach(near, 1.5f, Pace[V] * 1.3f);
            if (Chance(.55f))
            {
                yield return Tell("tell_hug", false); yield return Do("do_hug"); if (Holds) { holding = true; Me.Act("squeeze", 1f, true); for (float t = 0f; t < 5.5f && Holds; t += Dt) yield return null; holding = false; Me.Rest(); yield return Still(.8f); }
                else { Free(); Me.Act("squeeze", .7f, true); yield return Still(1.2f); Me.Rest(); } // nobody there: he hugs himself
            }
            else { yield return Tell("tell_slam"); yield return Do("do_slam"); Free(); yield return Still(1.05f * Mathf.Lerp(.75f, 1f, s)); }
            Free(); yield return Rest(Rnd(.3f, .8f));
        }
        /// <summary>He is full of fluff: only the seam really feels it.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { return shape >= 0 && Me.Model.Hits[shape].Kind == PitHitKind.Weak ? 1f : .6f; }
        IEnumerator Tumble()
        {
            yield return Tell("tell_roll", false); int c = Me.Model.Clip("do_roll"); float from = .16f, to = .95f; if (c >= 0) { from = Me.Model.Clips[c].EventAt("strike", .16f); to = Me.Model.Clips[c].EventAt("land", Mathf.Min(.95f, Me.Model.Clips[c].Seconds)); } int rolls = Far > 5.5f && Run.Level.Melee > 1 ? 2 : 1; for (int i = 0; i < rolls; i++)
            {
                if (i > 0) { Me.Rest(); if (Far < 2f * Me.Scale + .4f) break; yield return Tell("tell_roll", false); } /* he rolled past somebody who kept away: up again and after him, before he gets dizzy */ float far = Mathf.Clamp(Far + 1.5f, Mathf.Lerp(4.5f, 8.5f, Me.Scale), 10.5f), speed = far / Mathf.Max(.3f, to - from); Me.Act("do_roll"); float yaw = Me.Yaw;
                for (float t = 0f; t < to; t += Dt) { Me.FaceNow(yaw); Me.Set(PitMood.Hot, t > from); if (t > from) Me.Go(Quaternion.Euler(0, yaw, 0) * Vector3.forward * speed); yield return null; } Me.Set(PitMood.Hot, false);
            }
            Free(); Me.Stun(1.7f); yield return null; // on his back, stars, seam in the air
        }
        internal override void Heard(int word, PitBody from) { if (word == PitRun.WordGripBroken) { holding = false; if (!split) Me.Stun(1.8f); } }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return holding ? amount * 1.25f : amount; }
        internal override bool LastStand(int by) { if (split) return true; if (V >= 2) return false; split = true; slayer = by; Me.Hp = 1f; Me.Rethink(Split(by)); return true; }
        IEnumerator Split(int by)
        {
            Hold(PitMood.Safe, true); Hold(PitMood.Open, true); int c = Me.Model.Clip("split"); float open = c < 0 ? .5f : Me.Model.Clips[c].EventAt("open", .55f), all = c < 0 ? 1f : Me.Model.Clips[c].Seconds; if (c >= 0) Me.Act("split", 1f, true); yield return Still(open + .15f); var at = Me.Pos + Me.Front * .9f; if (!Run.Floor.Nav.Walkable(at)) at = Me.Pos; Bring("sircuddles", at, Me.Yaw, V + 1); yield return Still(Mathf.Max(.1f, all - open - .3f)); Hold(PitMood.Safe, false); Run.Kill(Me, by, Vector3.zero);
        }
        internal override void Began(string clip) { if (clip == "split" && !Run.Quiet) { Fx.Burst(PitBit.Fluff, Me.Middle + Me.Front * .5f, 26, 4f, .3f, 1.3f, GutsInk, 2f); Fx.Pop(PitBit.Star, Me.Middle, .4f, 2.4f, .3f, Gold); } }
        internal override void Frame(float dt) { if (Run.Quiet || !In("squeeze") || (push += dt) < .5f) return; push = 0f; Fx.Pop(PitBit.Heart, Me.Pos + Vector3.up * (Me.Tall + .2f) + Fx.Sphere() * .3f, .1f, .4f, .9f, Pink); }
    }

    /// <summary>SUCKER: a vacuum cleaner that thinks it is an elephant. The question: what shall it swallow? The answer: not you. Stand so that a balloon is between you and the nozzle; while it chokes it turns its dust bag to you.</summary>
    internal sealed class Sucker : Floor1Brain
    {
        const float Cone = 8.5f, Half = 24f, Drag = 3.1f, Choke = 4.6f; int ate, course; float dust; static readonly PitShotKind Ball = new PitShotKind("ball") { Speed = 10f, Fall = 2.5f, Damage = 11f, Radius = .34f, Push = 8f, Ink = new Color(.78f, .74f, .66f), Spin = 220f, Size = 1f, Sound = "sucker_do_blow" };
        readonly PitBlow lash = new PitBlow { Damage = 14f, Reach = 3.4f, Arc = 85f, Low = .5f, High = 2.4f, Push = 8f }, bite = new PitBlow { Damage = 16f, Push = 10f, Lift = .3f, Stoppable = false, Sound = "sucker_choke" };
        internal override string[] Brood { get { return new[] { "popstar", "oddsock" }; } } internal override float Shy { get { return 5.5f; } }
        internal override bool Worth { get { return Me.Is(PitMood.Open) || T != null && Vector3.Angle(Me.Front, PitNav.Flat(T.Feet - Me.Pos)) > 105f; } }
        internal override void Setup() { On("do_lash", lash); On("do_blow", Ball, "mouth"); Me.Heft = 12f; Stagger = 0f; Me.TurnRate = 95f; Guts = PitBit.Puff; GutsInk = new Color(.8f, .76f, .68f); GutsCount = 46; }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { var k = base.Skin(shape, kind); if (Me.Is(PitMood.Open)) return k == PitHitKind.Armor ? PitHitKind.Body : k; return k == PitHitKind.Weak ? k : k == PitHitKind.Soft && In("suck") ? k : PitHitKind.Armor; }
        protected override PitHitKind Closed(PitHitKind kind) { return kind; }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); Me.TurnRate = 95f; if (Far < 3.6f && Chance(.75f)) { yield return Tell("tell_lash"); yield return Do("do_lash"); yield return Still(.7f); yield break; } if (Far > 9f || !SeesT) { yield return Approach(7f, 3f); }
            if (++course % 3 != 0) { yield return Suck(); yield break; } if (Far < 14f && SeesT) { yield return Tell("tell_blow"); yield return Do("do_blow", 1f, Ahead(Ball.Speed, .8f)); if (ate > 0 || Me.Share < .5f) { yield return Tell("tell_blow"); yield return Do("do_blow", 1f, Ahead(Ball.Speed, .8f)); ate = 0; } } yield return Rest(Rnd(.6f, 1f));
        }
        Vector3 Nose { get { var p = Me.Rig.Point(Me.Model.Points.ContainsKey("nozzle") ? "nozzle" : "mouth"); return p; } }
        IEnumerator Suck()
        {
            yield return Tell("tell_suck", false); yield return Do("do_suck", 1.4f); Me.Act("suck", 1f, true); Me.TurnRate = 42f; for (float t = 0f; t < 3.2f; t += Dt)
            {
                if (T != null) Me.Face(T.Feet); foreach (var f in Run.Foes)
                {
                    if (f == Me || f.Dead || f.Model.Size > 1.1f || !InCone(f.Middle)) continue; var star = f.Brain as PopStar; var to = Nose - f.Middle; if (star != null) star.Sucked = true; f.Shoved = Vector3.ClampMagnitude(f.Shoved + to.normalized * (star != null ? 30f : 22f) * Dt, star != null ? 7f : 4f); if (to.magnitude > 1.1f) continue;
                    if (star == null) { ate++; Run.Kill(f, -1, Vector3.zero); Run.Sound.Play("sucker_choke", Me.Middle, .5f); break; }
                    int by = f.LastBy; Run.Kill(f, -1, Vector3.zero); LetGo(); Me.Rethink(Choking(by)); yield return null; yield break;
                }
                yield return null;
            }
            LetGo(); Me.Rest(); Me.TurnRate = 95f; Hold(PitMood.Open, true); yield return Still(1.7f); Hold(PitMood.Open, false); // out of breath: the bag sags
        }
        void LetGo() { foreach (var f in Run.Foes) { var s = f.Brain as PopStar; if (s != null) s.Sucked = false; } }
        bool InCone(Vector3 at) { var d = at - Me.Pos; d.y = 0f; float far = d.magnitude; return far < Cone && (far < 1.6f || Vector3.Angle(d, Me.Front) < Half); }
        /// <summary>A balloon went off in its throat. It staggers round and shows its bag.</summary>
        IEnumerator Choking(int by)
        {
            Me.TurnRate = 260f; Hold(PitMood.Open, true); Me.Act("choke", 1f, true); Me.Wound(70f, Me.Middle, Vector3.zero, PitPain.Shot, by, 0f); if (Me.Dead) yield break; for (float t = 0f; t < Choke; t += Dt) { if (T != null) Me.Face(Me.Pos * 2f - T.Feet + Quaternion.Euler(0, 40f * Mathf.Sin(t * 5f), 0) * Vector3.forward * .5f); yield return null; } Hold(PitMood.Open, false); Me.Rest(); ate = 2; course = 2; yield return Do("taunt");
        }
        readonly HashSet<PitBody> spat = new HashSet<PitBody>();
        // Wind takes everybody along who is owned here, and the nozzle spits you out again: once per breath.
        internal override void Frame(float dt)
        {
            if (!In("suck")) { spat.Clear(); return; } var nose = Nose; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing || spat.Contains(b) || !InCone(b.Feet) || !Run.Floor.Clear(nose, b.Chest)) continue; var to = PitNav.Flat(nose - b.Feet); float far = to.magnitude; if (far < 1.05f) { spat.Add(b); Land(bite, b, nose); continue; } float k = Mathf.Lerp(1f, .45f, far / Cone); Shove(b, to.normalized * (Drag * 5f * k * dt));
            }
            if (Run.Quiet || (dust += dt) < .03f) return; dust = 0f; float a = Fx.R(-Half, Half), d = Fx.R(3f, Cone); var p = Me.Pos + Quaternion.Euler(0, a, 0) * Me.Front * d + Vector3.up * Fx.R(.1f, 2f); Fx.Burst(PitBit.Streak, p, 1, .2f, .16f, .42f, new Color(.95f, .92f, .85f, .7f), 0f, (nose - p) * 2.6f, 1f, .4f);
        }
    }

    /// <summary>BAGGAGE CLAIM: nine suitcases that believe they are a caterpillar. The question: which one is open? The answer: shoot the open lids; a lost case makes the rest shorter, quicker and angrier. The doctor's bag at the front comes last.</summary>
    internal sealed class BaggageClaim : Floor1Brain
    {
        internal const int Cases = 8; internal const float Gap = 1.12f; const float Belt = 2.7f, Crawl = 3.3f; static readonly PitShotKind Brush = new PitShotKind("brush") { Speed = 11f, Damage = 8f, Radius = .12f, Push = 1.5f, Ink = new Color(.4f, 1f, .85f), Spin = 900f };
        readonly Vector3[] trail = new Vector3[400]; int last; const float Mark = .12f; Vector3[] rail; float[] railAt; float along, round, travelled; internal int Left = Cases; bool riding, tangled; int lunges; internal float Calm; internal bool Tangled { get { return tangled; } } bool brought;
        internal override string[] Brood { get { return new[] { "baggagecase", "oddsock" }; } } internal override float Shy { get { return 6f; } } internal override bool Worth { get { return !Me.Is(PitMood.Safe); } }
        internal override void Setup() { On("do_bite", new PitBlow { Damage = 14f, Reach = 1.6f, Arc = 60f, Push = 6f }); On("do_spray", Brush, "mouth", 4, 50f); Me.Heft = 9f; Stagger = 0f; Me.TurnRate = 380f; Guts = PitBit.Confetti; GutsCount = 40; }
        protected override IEnumerator Enter()
        {
            Lay(); Hold(PitMood.Safe, true); riding = Drives = true; along = 0f; for (int i = 0; i < trail.Length; i++) { trail[i] = On(-(trail.Length - 1 - i) * Mark); } last = trail.Length - 1; Me.Pos = On(0f); for (int i = 0; i < Cases; i++) { var f = Bring("baggagecase", Back((i + 1) * Gap), Me.Yaw, i + 1); if (f != null) ((BaggageCase)f.Brain).Head = this; } brought = true; yield return Do("spawn"); yield return Do("taunt");
        }
        /// <summary>The carousel as the floor gives it (rail0, rail1, ...), or a circle in the middle of the room.</summary>
        void Lay()
        {
            var at = new List<Vector3>(); Vector3 p; float yaw; for (int i = 0; Run.Floor.Mark(Me.Room, "rail" + i, out p, out yaw); i++) at.Add(p); if (at.Count < 6) { at.Clear(); var c = Me.Room >= 0 ? Run.OnFloor(Run.Floor.Rooms[Me.Room].Middle) : Me.Pos; for (int i = 0; i < 28; i++) { float a = Mathf.PI * 2f * i / 28f; at.Add(c + new Vector3(Mathf.Sin(a) * 4.6f, .35f, Mathf.Cos(a) * 5.2f)); } }
            rail = at.ToArray(); railAt = new float[rail.Length + 1]; for (int i = 0; i < rail.Length; i++) railAt[i + 1] = railAt[i] + Vector3.Distance(rail[i], rail[(i + 1) % rail.Length]); round = railAt[rail.Length];
        }
        Vector3 On(float s) { s = Mathf.Repeat(s, round); int i = 0; while (i < rail.Length - 1 && railAt[i + 1] < s) i++; return Vector3.Lerp(rail[i], rail[(i + 1) % rail.Length], (s - railAt[i]) / Mathf.Max(.01f, railAt[i + 1] - railAt[i])); }
        /// <summary>Where the body lies so many meters behind the head.</summary>
        internal Vector3 Back(float meters) { float k = Mathf.Max(0f, meters - travelled) / Mark; int i = Mathf.Min((int)k, trail.Length - 2); return Vector3.Lerp(trail[(last - i + trail.Length * 2) % trail.Length], trail[(last - i - 1 + trail.Length * 2) % trail.Length], k - i); }
        internal override void Drive(float dt)
        {
            if (riding && !tangled) { along += (Belt + (Cases - Left) * .16f) * dt * (In("tell_bite") || In("tell_spray") ? .45f : 1f); var was = Me.Pos; Me.Pos = Vector3.MoveTowards(Me.Pos, On(along), 7f * dt); var d = Me.Pos - was; if (!Me.Rig.Busy && d.sqrMagnitude > 1e-6f) Me.Face(Me.Pos + d); }
        }
        internal override void Frame(float dt) { if (!Run.Host || !brought) return; int n = 0, now = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "baggagecase") { n++; now |= 1 << f.Variant; } shock -= dt; if (n < Left) { Left = n; Calm = .4f; gone = have & ~now; shock = .5f; Me.Rig.Hurt(1f); Run.Sound.Play("baggageclaim_hurt", Me.Middle, 1f); if (n == 0) Hold(PitMood.Safe, false); } have = now; Calm -= dt; Follow(); }
        int have, gone; float shock; /// <summary>The bag next door is gone: this one gapes.</summary>
        internal bool Shocked(int who) { return shock > 0f && ((gone << 1 | gone >> 1) & 1 << who) != 0; }
        void Follow() { float step = Vector3.Distance(Me.Pos, trail[last]); for (int guard = 0; step >= Mark && guard < 60; guard++) { var p = Vector3.MoveTowards(trail[last], Me.Pos, Mark); last = (last + 1) % trail.Length; trail[last] = p; step -= Mark; } travelled = Vector3.Distance(Me.Pos, trail[last]); }
        protected override IEnumerator Life()
        {
            tangled = false; Hold(PitMood.Safe, Left > 0); Drives = riding = riding && Left > 4; if (Left <= 0) { yield return Alone(); yield break; }
            if (riding) { yield return Still(Rnd(2.2f, 3.2f)); if (T == null) yield break; if (Far < 3.8f) yield return Lunge(); else if (SeesT) { yield return Tell("tell_spray"); yield return Do("do_spray", 1f, T == null ? Me.Aim : T.Chest); } yield break; }
            // Off the belt: it tries to lay itself round you.
            float side = Chance(.5f) ? 1f : -1f; for (float t = 0f; t < 3.4f && T != null; t += Dt) { var d = PitNav.Flat(Me.Pos - Goal); var spot = Goal + Quaternion.Euler(0, 55f * side, 0) * d.normalized * 3.6f; if (!Run.Floor.Nav.Walkable(spot)) side = -side; Me.Walk(spot, (Crawl + (Cases - Left) * .18f) / Mathf.Max(.1f, Me.Speed)); yield return null; }
            if (Far > 5f && SeesT && Chance(.5f)) { yield return Tell("tell_spray"); yield return Do("do_spray", 1f, T == null ? Me.Aim : T.Chest); } else { yield return Lunge(); if (++lunges % 2 == 0) yield return Knot(); }
        }
        /// <summary>Head first, zip open.</summary>
        IEnumerator Lunge()
        {
            yield return Tell("tell_bite"); bool rode = riding; riding = false; Drives = true; var from = Me.Pos; var d = PitNav.Flat(Goal - from); var to = from + d.normalized * Mathf.Clamp(d.magnitude - .9f, 0f, 3.8f); to = Run.OnFloor(to); int c = Me.Model.Clip("do_bite"); float hit = c < 0 ? .2f : Mathf.Max(.14f, Me.Model.Clips[c].EventAt("strike", .2f)); Me.Act("do_bite", 1f, false, Goal); for (float t = 0f; t < hit; t += Dt) { Me.Pos = Vector3.Lerp(from, to, t / hit) + Vector3.up * (.5f * Mathf.Sin(t / hit * Mathf.PI)); yield return null; } Me.Pos = to; yield return Still(.55f); riding = rode; Drives = rode;
        }
        /// <summary>It ran into itself: every lid springs open.</summary>
        IEnumerator Knot() { tangled = true; Hold(PitMood.Stunned, true); yield return Still(3f); Hold(PitMood.Stunned, false); tangled = false; }
        /// <summary>Only the doctor's bag is left. It hops like a frog and bites everything.</summary>
        IEnumerator Alone() { Drives = false; yield return Circle(3.6f, Rnd(.4f, .9f), 1f); if (Far > 5f && SeesT && Chance(.6f)) { yield return Tell("tell_spray"); yield return Do("do_spray", 1f, T == null ? Me.Aim : T.Chest); yield return Still(.7f); yield break; } yield return Approach(3.4f, 2f, 1.3f); yield return Lunge(); Drives = false; if (++lunges % 3 == 0) { Me.Stun(2.3f); yield return null; } yield return Still(.9f); }
        internal override void Stopped(PitBody by) { if (Left > 0) return; Drives = false; Me.Stun(1.5f); }
    }

    /// <summary>A suitcase of BAGGAGE CLAIM: shut it is a suitcase, open it is a mouth, a slingshot or somebody's socks.</summary>
    internal sealed class BaggageCase : Floor1Brain
    {
        const float Wide = 3.3f; static readonly PitShotKind Shoe = new PitShotKind("shoe") { Prop = "sneaker", Speed = 9.5f, Fall = 6f, Damage = 9f, Radius = .17f, Push = 2.5f, Ink = new Color(1f, .5f, .75f), Spin = 700f }; internal BaggageClaim Head; float lag, opened = 99f; bool shot; int turns;
        internal override float Shy { get { return 5.5f; } } internal override bool Worth { get { return Me.Is(PitMood.Open); } }
        /// <summary>Open, the whole case is the target; shut, a quarter of every hit still comes through. Before, the lid of an open one swallowed everything and nobody knew why.</summary>
        protected override PitHitKind Closed(PitHitKind kind) { return PitHitKind.Body; } internal override PitHitKind Skin(int shape, PitHitKind kind) { var k = base.Skin(shape, kind); return k == PitHitKind.Armor && !Me.Is(PitMood.Safe) ? PitHitKind.Body : k; } internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1f : .25f; } float aim;
        internal override string[] Brood { get { return new[] { "oddsock" }; } } // alone it is only a suitcase that walks: the head is what the script calls
        internal override void Setup() { Drives = Rooted = true; On("do_chomp", new PitBlow { Damage = 9f, Reach = 1.7f, Arc = 80f, Push = 4f }); Me.Heft = 9f; Stagger = 0f; Me.TurnRate = 300f; Guts = PitBit.Confetti; GutsCount = 22; lag = Mathf.Max(1, Me.Variant) * BaggageClaim.Gap; }
        int Rank() { int n = 1; foreach (var f in Run.Foes) if (!f.Dead && f != Me && f.Kind == "baggagecase" && f.Variant < Me.Variant) n++; return n; }
        internal override void Drive(float dt)
        {
            if (Head == null || Head.Me.Dead) return; lag = Mathf.MoveTowards(lag, Rank() * BaggageClaim.Gap, 2.6f * dt); Me.Pos = Head.Back(lag); if (Me.Is(PitMood.Open) && T != null) Me.Face(T.Feet); else { var d = Head.Back(Mathf.Max(0f, lag - .4f)) - Me.Pos; if (d.sqrMagnitude > .001f) Me.Face(Me.Pos + d); }
        }
        protected override IEnumerator Enter() { yield return Do("spawn"); yield return Still(Me.Variant * .45f); }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); bool knot = false; for (float t = Rnd(.8f, 2.4f); t > 0f; t -= Dt) { if (Head != null && (Head.Tangled || Head.Shocked(Me.Variant))) { knot = true; break; } if (Head != null && Head.Calm > 0f) t += Dt; yield return null; }
            if (!knot && Open() >= (Run.Players > 1 ? 5 : 4)) yield break; if (knot) yield return Still(Rnd(0f, .3f)); turns++; if (!knot && Far < 2.1f) { yield return Tell("tell_chomp"); Hold(PitMood.Open, true); yield return Do("do_chomp"); }
            Hold(PitMood.Open, true); Me.Act("open", 1f, true, T != null ? T.Chest : Me.Aim); yield return Still(.7f); if (!knot && Me.Variant % 3 == 0 && turns % 2 == 1 && Count("oddsock") < 2 + Run.Players) Bring("oddsock", Run.OnFloor(Me.Pos + Me.Front * .9f), Me.Yaw); yield return Still(knot ? 2.6f : Wide - .7f); Hold(PitMood.Open, false); if (Me.Model.Has("shut")) yield return Do("shut"); else Me.Rest();
        }
        int Open() { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f != Me && f.Kind == "baggagecase" && f.Is(PitMood.Open)) n++; return n; }
        internal override void Began(string clip) { if (clip == "open") { opened = 0f; shot = Me.Variant % 3 != 1; if (!Run.Quiet) Fx.Pop(PitBit.Star, Me.Middle, .3f, 1.1f, .22f, Gold); } }
        internal override void Frame(float dt) { bool ajar = In("open") || Me.Is(PitMood.Open); Me.Lit = ajar ? .9f : 0f; Me.Rig.Glow = Mathf.MoveTowards(Me.Rig.Glow, ajar ? 2.4f : 1f, dt * 6f); if (ajar && !Run.Quiet && (aim -= dt) <= 0f) { aim = .42f; Fx.Pop(PitBit.Ring, Me.Middle + Vector3.up * .15f, 1.5f, .55f, .42f, new Color(1f, .85f, .2f)); } opened += dt; if (!shot && opened > .75f) { shot = true; if (In("open")) Shoot(Shoe, "mouth", Me.Aim); } }
    }

    /// <summary>MAMA HOARD: a hermit crab in a wrecked tour van, sitting on your drums. Act one: jump the rings, duck the sweep, break the three locks. Act two: the van spins and calls the laundry; hit it while it is dizzy. Act three: she comes out, soft, quick and furious; make her run into her own junk.</summary>
    internal sealed class MamaHoard : Floor1Brain
    {
        internal const float SecondAt = .64f, ThirdAt = .4f; const float Slam = 23f, RingPain = 11f, Sweep = 15f, Spin = 16f, Rush = 18f; internal int Act = 1, Locks = 3; bool turned; int mode, calls; readonly PitBlow sweep = new PitBlow { Damage = Sweep, Reach = 6.2f, Arc = 80f, Low = 1.12f, High = 4f, Push = 8f, Stoppable = false };
        static readonly PitShotKind Junk = new PitShotKind("junk") { Speed = 11.5f, Fall = 9f, Damage = 12f, Radius = .3f, Push = 5f, Splash = 1.7f, SplashDamage = 10f, Ink = new Color(1f, .6f, .2f), Spin = 400f, Sound = "boom" }; float shine; int aimLock;
        internal override string[] Brood { get { return new[] { "oddsock", "binbelly" }; } } internal override float Shy { get { return 7f; } } internal override bool Worth { get { return !Me.Is(PitMood.Safe) && !Me.Is(PitMood.Hot); } }
        internal override void Setup()
        {
            On("do_slamL", "strike", () => Fist(false)); On("do_slamR", "strike", () => Fist(true)); On("do_sweep", sweep); On("do_throw", Junk, "mouth", 3, 26f); Contact = new PitBlow { Damage = Spin, Radius = 2.1f, Push = 10f, Lift = .4f, High = 3f, Stoppable = false }; ContactEvery = 2.4f; Me.Heft = 40f; Stagger = 0f; Me.TurnRate = 110f; Guts = PitBit.Confetti; GutsCount = 80; Linger = 1.2f;
            On("do_soft_slamL", "strike", () => Fist(false)); On("do_soft_slamR", "strike", () => Fist(true)); On("do_soft_throw", Junk, "mouth", 3, 26f);
        }
        /// <summary>Host, right after she came: whoever fell goes on with the act he had reached, and broken locks stay broken.</summary>
        internal void Skip(int act, int left = 3) { if (act < 2) { if (left < 3 && left > 0) { Locks = left; Me.Hp = Me.Most * (1f - (1f - SecondAt) * (3 - left) / 3f) - 1f; } return; } Act = act; Locks = 0; Me.Hp = Me.Most * (act == 2 ? SecondAt : ThirdAt) - 1f; }
        // The van is a wall; locks, eyes, and later the belly are not.
        internal override PitHitKind Skin(int shape, PitHitKind kind) { var k = base.Skin(shape, kind); if (Me.Is(PitMood.Safe)) return PitHitKind.Armor; if (Me.Is(PitMood.Open)) return k == PitHitKind.Armor ? PitHitKind.Body : k; return k == PitHitKind.Weak ? k : PitHitKind.Armor; } protected override PitHitKind Closed(PitHitKind kind) { return kind; }

        // ---- the claws: a circle where you stood, then a ring
        Vector3 Spot(int side) { var d = PitNav.Flat(Me.Aim - Me.Pos); float far = Mathf.Clamp(d.magnitude, 2.4f, 6.4f); return Run.OnFloor(Me.Pos + (d.sqrMagnitude < .01f ? Me.Front : d.normalized) * far + Vector3.up * .3f); }
        void Fist(bool right) { var at = Spot(0); if (right) { ringAt = at; ringIn = .34f; } // only the right one, the big one, rings
            Run.Shake(at, 1f); if (!Run.Quiet) Fx.Dust(at, 1.6f, Dusty); }
        internal override void Began(string clip) { if (clip == "out" || clip == "rush" || clip == "tangle" || clip.Contains("soft_")) soft = true; if (clip == "rush") Contact.Damage = Rush; // what only the host knows (Act, Locks) must not shape a blow
            if (clip.StartsWith("tell_", StringComparison.Ordinal) && (clip.EndsWith("slamL", StringComparison.Ordinal) || clip.EndsWith("slamR", StringComparison.Ordinal))) { var was = Run.Blame; Run.Blame = Run.Quiet ? "hoard.slam" : Me.Kind; int c = Me.Model.Clip("do_" + clip.Substring(5)); Run.Hazards.Blast(Spot(0), 1.6f, Heavy + (c < 0 ? .2f : Me.Model.Clips[c].EventAt("strike", .2f)), Slam, 6f, new Color(1f, .5f, .2f), PitPain.Bash, true, null, "thump"); Run.Blame = was; } // the circle is the blow: it falls where it was drawn
            if (Run.Quiet) return; if (clip == "vanspin" || clip == "rush") Fx.Lane(Run.OnFloor(Me.Pos), Mathf.Atan2(Me.Aim.x - Me.Pos.x, Me.Aim.z - Me.Pos.z) * Mathf.Rad2Deg, 2.6f, 14f, .8f, Red); if (clip == "out") { Fx.Burst(PitBit.Puff, Me.Middle, 20, 7f, 1.6f, 1f, new Color(.95f, .9f, .8f), -.3f); Run.Shake(Me.Pos, 1.4f); } }
        float Heavy { get { return (soft ? .85f : 1f) * Mathf.Max(.6f, Run.Level.Tell); } }
        /// <summary>Always the same time on every machine, because the circle on the floor counts down with it.</summary>
        IEnumerator Claw(bool left)
        {
            string n = (soft ? "soft_" : "") + (left ? "slamL" : "slamR"); int c = Me.Model.Clip("tell_" + n); float want = Heavy; Me.Act("tell_" + n, c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T != null ? T.Chest : Me.Aim); for (float t = 0f; t < want; t += Dt) { Me.Face(Me.Aim); yield return null; } yield return Do("do_" + n, 1f, Me.Aim);
        }

        protected override IEnumerator Enter() { Hold(PitMood.Safe, true); yield return base.Enter(); yield return Do("taunt"); Hold(PitMood.Safe, false); }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Safe, false); if (Act == 2 && !turned) { turned = true; yield return Bury(); } if (Act == 3) { if (!soft) yield return Leave(); yield return Soft(); yield break; }
            Hold(PitMood.Open, false); mode++; if (Act == 2 && mode % 3 == 0) { yield return VanSpin(); yield break; } if (Act == 2 && mode % 5 == 2 && Count("oddsock") + Count("binbelly") < 2) { yield return Bury(); yield break; }
            if (Far > 6.5f) { if (SeesT && Chance(.85f)) { for (int i = 0; i < 2 && (i == 0 || Far > 6.5f && Chance(Act == 1 ? .45f : .65f)); i++) { yield return Tell("tell_throw", false); yield return Do("do_throw", 1f, Ahead(Junk.Speed, .8f)); } yield return Rest(.6f * Calm); if (Chance(.4f)) yield break; } yield return Approach(5.4f, 3f, 1.4f); }
            if (Far < 5.2f && Chance(.4f)) { yield return Tell("tell_sweep", false); yield return Do("do_sweep"); yield return Rest(1.2f * Calm); yield break; }
            bool left = Far < 5.6f && Chance(.5f); /* farther off: the right one, whose ring runs on over the floor */ yield return Claw(left); if (Locks < 3 || Act == 2) yield return Claw(!left); yield return Rest((Act == 1 ? 1.6f : 1.5f) * Calm); // the claw is stuck in the boards
        }
        /// <summary>Since 0.5.0 she waits less (playtest of Dec 24: 6 health in the first 224 seconds, for somebody who kept away). On EASY as long as ever.</summary>
        float Calm { get { return Mathf.Clamp(Run.Level.Tell, .8f, 1.3f); } }
        /// <summary>The van goes round like a top, from wall to wall, and then it is sick.</summary>
        IEnumerator VanSpin()
        {
            yield return Tell("tell_vanspin", false); yield return Do("do_vanspin"); int legs = Me.Share < .5f ? 3 : 2; for (int i = 0; i < legs; i++)
            {
                var goal = Goal; var way = PitNav.Flat(goal - Me.Pos).normalized; if (way == Vector3.zero) way = Me.Front; Me.Act("vanspin", 1f, true, goal); Run.Glint(Me, null, false); yield return Still(.75f); // the lane on the floor is where she goes, and she goes nowhere else
                Me.Set(PitMood.Hot, true); Me.Bumped = false; for (float t = 0f; t < 1.6f && !Me.Bumped; t += Dt) { Me.Go(way * Mathf.Min(8.2f, 2f + t * 14f)); yield return null; } Me.Bumped = false; Me.Set(PitMood.Hot, false); Run.Shake(Me.Pos, .8f);
            }
            Me.Rest(); Hold(PitMood.Open, true); Hold(PitMood.Stunned, true); yield return Still(3.6f); Hold(PitMood.Stunned, false); Hold(PitMood.Open, false);
        }
        /// <summary>Legs in, doors shut, and the laundry comes to help. Then she stands up, and the floor feels it.</summary>
        IEnumerator Bury()
        {
            Hold(PitMood.Safe, true); yield return Tell("tell_bury", false); yield return Do("do_bury"); calls++; int n = 3 + (Run.Players - 1); for (int i = 0; i < n; i++) { string kind = calls % 2 == 0 && i == 0 ? "binbelly" : "oddsock"; Vector3 at; float yaw; if (!Run.Floor.Mark(Me.Room, "junk" + (1 + Pick(8)), out at, out yaw) && !Run.Floor.Mark(Me.Room, "foe" + (1 + i), out at, out yaw)) at = Me.Pos + Me.Front * 3f; var f = Bring(kind, at, yaw); if (f != null && i == n - 1) { f.Loot = calls % 2 == 1 ? "soda" : "ammo"; Run.Net?.Tell("loot", f.Id, 0, Vector3.zero, f.Loot); } yield return .35f; }
            yield return Still(1.2f); Hold(PitMood.Safe, false); if (T != null) Me.Aim = Me.Pos + Me.Front * 2.4f; yield return Claw(true);
        }
        IEnumerator Leave() { Hold(PitMood.Safe, true); Me.Rest(); Me.Set(PitMood.Hot, false); if (Me.Model.Has("out")) yield return Do("out"); Hold(PitMood.Safe, false); Hold(PitMood.Open, true); Me.TurnRate = 240f; }
        /// <summary>Without the van she is all belly. She knows, and she runs.</summary>
        IEnumerator Soft()
        {
            Hold(PitMood.Open, true); for (float t = 0f; t < 1.3f && T != null; t += Dt) { var d = PitNav.Flat(Me.Pos - Goal); Me.Walk(Goal + Quaternion.Euler(0, 40f, 0) * d.normalized * 6f, 1.7f); Me.Face(Goal); yield return null; } mode++;
            if (mode % 2 == 0) { yield return Tell("tell_rush", false); Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); yield return Charge(9.6f, 3.2f, 22f, "rush", 9f); if (Crashed) { Run.Shake(Me.Pos, 1.2f); Hold(PitMood.Stunned, true); Me.Act("tangle", 1f, true); yield return Still(3.2f); Hold(PitMood.Stunned, false); Me.Rest(); } else yield return Still(1.2f); yield break; }
            if (Far > 8f) { yield return Tell("tell_soft_throw", false); yield return Do("do_soft_throw", 1f, Ahead(Junk.Speed, .7f)); } else { yield return Claw(true); yield return Claw(false); } yield return Still(.9f);
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return 0f; if (pain == PitPain.Fire && amount < 12f) amount *= .5f; float after = (Me.Hp - amount) / Me.Most; if (Act == 1) { int want = LocksAt(after); if (want < Locks) { Locks = want; Me.Act("hurt"); if (Locks == 0) { Act = 2; mode = 0; Me.Rethink(null); } } }
            else if (Act == 2 && after < ThirdAt) { Act = 3; mode = 0; Hold(PitMood.Stunned, false); Me.Rethink(Leave()); } return amount;
        }
        // The boards take a moment to pass the blow on: whoever stepped off the circle has time to jump.
        static int LocksAt(float share) { return share > 1f - (1f - SecondAt) / 3f ? 3 : share > 1f - (1f - SecondAt) * 2f / 3f ? 2 : share > SecondAt ? 1 : 0; }
        /// <summary>Every machine: a lock that gives way flies off in sparks; the ones that still hold glint.</summary>
        void Shine(float dt)
        {
            int now = LocksAt(Me.Share); Vector3 p; while (held > now) { held--; if (Me.Rig.TryPoint("lock" + held, out p)) { Fx.Sparks(p, PitNav.Flat(p - Me.Pos).normalized + Vector3.up, 26, new Color(1f, .85f, .35f), 9f); Fx.Pop(PitBit.Star, p, .2f, 1.6f, .3f, Gold); Run.Shake(Me.Pos, .7f); Run.Sound.Play("mamahoard_hurt", p, 1f); } Me.Rig.Hide("lock" + held); }
            if (now == 0 || (shine += dt) < .8f) return; shine = 0f; aimLock = (aimLock + 1) % now; if (Me.Rig.TryPoint("lock" + aimLock, out p)) Fx.Glint(p, true, .55f);
        }
        int held = 3; float ringIn = -1f; Vector3 ringAt; bool soft;
        /// <summary>Every machine: once she is out, the loops underneath are the soft ones, or the van would come back with idle, move and stun.</summary>
        void Bareback() { if (!soft || Me.Dead) return; string now = Me.Rig.Action; if (now != null && now != "soft_idle" && now != "soft_move" && now != "tangle") return; string want = Me.Is(PitMood.Stunned) ? "tangle" : Me.Vel.sqrMagnitude > .12f ? "soft_move" : "soft_idle"; if (now != want) Me.Rig.Play(want, 1f, true); }
        internal override void Frame(float dt) { Bareback(); if (ringIn > 0f && (ringIn -= dt) <= 0f) { if (Run.Quiet) Run.Blame = "hoard.ring"; bool first = LocksAt(Me.Share) > 0; Run.Hazards.Ring(ringAt, first ? 5.6f : 6.6f, first ? 9f : 11f, RingPain, 4f, new Color(1f, .55f, .2f)); Run.Blame = Me.Kind; } if (!Run.Quiet) Shine(dt); }
    }
}
#endif
