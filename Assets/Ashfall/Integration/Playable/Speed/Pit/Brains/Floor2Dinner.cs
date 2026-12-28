#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>DISC JOCKEY: a pizza on its edge. The question: where will it be in a moment, and are you ready for the slice that comes back? It spins olives in a ring and then, dizzy, falls flat on its face.</summary>
    internal sealed class DiscJockey : Cook
    {
        const float Rim = .2f, Side = .5f, Face = 1.5f; float way = 1f; int turn;
        internal override float Shy { get { return 4f; } } internal override bool Worth { get { return base.Worth; } }
        internal override void Setup() { On("do_slice", Dish.Slice, Spot("slice")); On("do_scratch", "fire", Olives); Contact = new PitBlow { Damage = 11f, Radius = .4f, Push = 6f, Sound = "discjockey_roll" }; Me.Heft = 1.1f; Me.TurnRate = 540f; Stagger = .5f; ReelSeconds = 1.3f; Guts = PitBit.Confetti; GutsInk = new Color(1f, .65f, .2f); GutsCount = 16; }
        int olive; void Olives() { int fires = 0; foreach (var e in Me.Model.Clips[Me.Model.Clip("do_scratch")].Events) if (e.Name == "fire") fires++; int n = Mathf.Max(1, 6 / Mathf.Max(1, fires)); for (int i = 0; i < n; i++) { var d = Quaternion.Euler(0, Me.Yaw + 60f * olive++, 0) * Vector3.forward; Run.Shots.Fire(Dish.Olive, Me.Middle + d * .4f, d * Dish.Olive.Speed, Me, Me.Target); } }
        internal override void Began(string clip) { base.Began(clip); if (clip == "tell_scratch") olive = 0; if (clip == "taunt" && !Run.Quiet) Fx.Lane(Me.Pos, Mathf.Atan2(Me.Aim.x - Me.Pos.x, Me.Aim.z - Me.Pos.z) * Mathf.Rad2Deg, 1f, 9f, .95f, new Color(1f, .6f, .1f)); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); if (Chance(.5f)) way = -way; Me.Act(way < 0f ? OrElse("rollL", "roll") : "roll", 1f, true); float most = Rnd(1.4f, 2.6f); for (float t = 0f; t < most && T != null; t += Dt)
            {
                var d = PitNav.Flat(Me.Pos - Goal); var go = Vector3.Cross(Vector3.up, d.normalized) * way + d.normalized * Mathf.Clamp((5.6f - d.magnitude) * .7f, -1.2f, 1.2f); if (d.magnitude > 9f) Me.Walk(Goal, 1f); else if (Run.Floor.Nav.Walkable(Me.Pos + go.normalized * .9f)) Me.Go(go.normalized * Me.Speed); else { way = -way; Me.Walk(Goal, 1f); } yield return null;
            }
            yield return Claim(false, 5.6f, 1.6f); Me.Rest(); if (!Turn || !SeesT) { Free(); yield break; } int what = turn++ % 3;
            if (what == 1) { float yaw = Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg; Me.FaceNow(yaw); yield return TellFor("taunt", Mathf.Max(.6f, .85f * Run.Level.Tell) + (Watched ? 0f : .35f), true, false); Me.FaceNow(yaw); yield return Charge(9.5f, 1.3f, 0f, "roll", 3.5f); Free(); if (Crashed) { Loud("discjockey_flat"); yield return Flat(2.2f); } yield break; }
            if (what == 0) { yield return Tell("tell_slice"); yield return Do("do_slice", 1f, Ahead(9.5f, .7f)); yield return TellFor("tell_slice", .45f * Run.Level.Tell); yield return Do("do_slice", 1f, Ahead(9.5f, 1f)); Free(); if (Chance(.5f)) yield break; yield return Flat(1.5f); }
            else { yield return Approach(3.4f, 1.6f); yield return Tell("tell_scratch"); yield return Do("do_scratch"); Free(); yield return Flat(2.2f); }
        }
        IEnumerator Flat(float seconds) { Hold(PitMood.Open, true); Me.Act("flat", 1f, true); yield return Still(1f); if (Me.Model.Has("flatidle")) Me.Act("flatidle", 1f, true); yield return Still(seconds - 1f); Me.Rest(); if (Me.Model.Has("getup")) yield return Do("getup", 1.3f); Hold(PitMood.Open, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Me.Is(PitMood.Open | PitMood.Stunned)) return Face; if (Me.Rig.Action != "roll" && Me.Rig.Action != "rollL" || by == null) return 1f; var d = PitNav.Flat(by.Feet - Me.Pos).normalized; return Mathf.Abs(Vector3.Dot(d, Me.Front)) > .7f ? Rim : Side; }
        internal override void Stopped(PitBody by) { }
    }

    /// <summary>COLONEL KERNEL: a cob with a mustache who lets others do it. The question: whom first? He whistles kernels out of nowhere and points; without them he loses his head.</summary>
    internal sealed class ColonelKernel : Cook
    {
        const float Alone = 1.3f, Covered = .05f; bool had; float leapt; int whistles;
        internal override string[] Brood { get { return new[] { "kernel" }; } } internal override float Shy { get { return 3f; } }
        internal override void Setup() { On("do_crop", new PitBlow { Damage = 14f, Reach = 1.9f, Arc = 45f, Push = 5f }); On("do_volley", "fire", Volley); Me.Heft = 1.8f; Stagger = .55f; ReelSeconds = 1.5f; Guts = PitBit.Confetti; GutsInk = new Color(1f, .9f, .4f); GutsCount = 30; }
        float second = -1f;
        /// <summary>First rank, second rank: all at once only one would count. He spits a few himself, more when nobody is left to do it for him.</summary>
        void Volley() { Rank(0); second = .42f; }
        void Rank(int rank)
        {
            int n = 0; foreach (var f in Run.Foes) { if (f.Dead || f.Kind != "kernel" || f.Room != Me.Room || (f.Pos - Me.Pos).sqrMagnitude > 90f || n++ % 2 != rank) continue; var d = Me.Aim - f.Middle; Run.Shots.Fire(Dish.Popcorn, f.Middle, d.normalized * Dish.Popcorn.Speed, f, Me.Target); }
            if (n == 0) Shoot(Dish.Popcorn, "mouth", rank == 0 || T == null ? Me.Aim : T.Chest, rank == 0 ? 5 : 3, rank == 0 ? 36f : 14f); else if (rank == 1) Shoot(Dish.Popcorn, "mouth", Me.Aim, 3, 30f);
        }
        internal override void Frame(float dt) { if (second < 0f) return; second -= dt; if (second < 0f && !Me.Dead && !Me.Is(PitMood.Stunned)) Rank(1); }
        /// <summary>Where a kernel has to stand: two rows in front of him.</summary>
        internal Vector3 Post(int n) { int row = n / 3, file = n % 3 - 1; return Me.Pos + Me.Front * (1.7f + row * .7f) + Quaternion.Euler(0, Me.Yaw, 0) * Vector3.right * file * .75f; }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); int squad = Mates("kernel"); if (squad > 0) had = true; if (Far < 1.9f) { yield return Claim(true, 1.8f, .8f); if (Turn) yield return Strike("crop"); Free(); yield return BackOff(6f, 1.6f, 1.1f); yield break; }
            if (squad == 0 && had) { had = false; Hold(PitMood.Open, true); Me.Act("panic", 1f, true); yield return Panic(1.6f); Me.Rest(); Hold(PitMood.Open, false); }
            if (squad < 3 && Run.Alive < 12 && whistles < 3) { whistles++; yield return Tell("tell_whistle"); yield return Do("do_whistle"); yield return Muster(7 - whistles - squad); /* three times, each squad smaller: then he is alone */ yield return Still(.4f); yield return Salvo(); yield break; }
            if (squad == 0 && Chance(.5f)) { /* nobody left to send: he goes himself */ yield return Claim(true, 5f, 1.5f); if (Turn) { yield return Approach(1.6f, 2.6f, 1.7f); if (Far < 2.3f) { yield return Strike("crop"); if (Far < 2.6f) yield return Strike("crop"); } Free(); Hold(PitMood.Open, true); yield return Rest(.9f); Hold(PitMood.Open, false); yield break; } }
            if (Far > 10f || !SeesT) { yield return Approach(8f, 3f, .8f); yield break; } if (Far < 5.5f) yield return BackOff(8f, 1.5f, 1f); yield return Circle(Mathf.Clamp(Far, 6f, 9f), Rnd(.5f, 1.1f), .5f); yield return Claim(false, Mathf.Clamp(Far, 6f, 9f), 2f); if (Turn) yield return Salvo(); Free(); yield return Still(Rnd(.6f, 1.1f));
        }
        IEnumerator Salvo() { if (!SeesT) yield break; yield return Tell("tell_volley"); yield return Do("do_volley", 1f, Ahead(9f, .6f)); }
        IEnumerator Panic(float seconds) { float yaw = Me.Yaw; for (float t = 0f; t < seconds; t += Dt) { yaw += 210f * Dt * (Mathf.Sin(t * 2.3f) > 0f ? 1f : -1f); var way = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (!Run.Floor.Nav.Walkable(Me.Pos + way)) yaw += 120f; Me.Go(way * Me.Speed * 1.7f); yield return null; } }
        internal override void Died(int by) { foreach (var f in Run.Foes) { var k = f.Dead ? null : f.Brain as Kernel; if (k != null) k.Orphan(); } }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open | PitMood.Stunned) ? Alone : Mates("kernel") > 0 ? Covered : 1f; }
        /// <summary>One of the kernels throws itself in front of him.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!Run.Host || amount <= 0f || Me.Age - leapt < .4f || Me.Is(PitMood.Open)) return amount; PitFoe hero = null; float least = 5f; foreach (var f in Run.Foes) { if (f.Dead || f.Kind != "kernel") continue; float d = Vector3.Distance(f.Pos, Me.Pos); if (d < least) { least = d; hero = f; } } if (hero == null) return amount; leapt = Me.Age; hero.Pos = Vector3.Lerp(hero.Pos, Me.Pos + PitNav.Flat(at - Me.Pos).normalized * .9f, .8f); hero.Wound(99f, at, Vector3.up * 4f, pain, by, 0f); return 0f; }
        protected override IEnumerator Enter() { yield return base.Enter(); yield return Muster(7); yield return Still(.4f); yield return Salvo(); }
        IEnumerator Muster(int most) { for (int i = 0; i < most && Run.Alive < 15; i++) { Bring("kernel", Stand(Me.Pos + Quaternion.Euler(0, Me.Yaw + 180f + (i - 2.5f) * 26f, 0) * Vector3.forward * 1.6f, 2f), Me.Yaw, 0); yield return .12f; } had = true; }
    }

    /// <summary>KERNEL: marches in time, runs when told, swells up and pops. Knock it away before it does. Without the colonel it does not know what to do and pops by itself.</summary>
    internal sealed class Kernel : Cook
    {
        float serve; bool lost; internal override float Shy { get { return 1.5f; } }
        internal override void Setup() { Me.Heft = .2f; Me.TurnRate = 700f; Stagger = 0f; Guts = PitBit.Confetti; GutsInk = new Color(1f, .97f, .85f); GutsCount = 7; Linger = 0f; serve = 2.2f + Me.Id % 6 * .6f; }
        internal void Orphan() { lost = true; Me.Rethink(Scatter()); }
        IEnumerator Scatter() { Me.Act("run", 1.5f, true); float yaw = Rnd(0f, 360f), most = Rnd(.8f, 2.4f); for (float t = 0f; t < most; t += Dt) { yaw += Rnd(-400f, 400f) * Dt; Me.Go(Quaternion.Euler(0, yaw, 0) * Vector3.forward * Me.Speed); yield return null; } End(); yield return null; }
        protected override IEnumerator Turns()
        {
            if (lost) { yield return Scatter(); yield break; } ColonelKernel boss = null; foreach (var f in Run.Foes) { var c = f.Dead ? null : f.Brain as ColonelKernel; if (c != null && (f.Pos - Me.Pos).sqrMagnitude < 200f) boss = c; }
            if (boss != null && Me.Age < serve) { int n = 0; foreach (var f in Run.Foes) { if (f == Me) break; if (!f.Dead && f.Kind == "kernel") n++; } Me.Act("march", 1f, true); for (float t = 0f; t < .5f; t += Dt) { var to = boss.Post(n % 6); if (PitNav.Flat(to - Me.Pos).magnitude > .25f) Me.Walk(to, .9f); else Me.Face(boss.Me.Pos + boss.Me.Front * 20f); yield return null; } yield break; }
            Me.Act("run", 1f, true); yield return Approach(1.25f, 5f, 1.15f); Me.Rest(); if (Far > 1.7f) yield break; yield return TellFor("tell_swell", .62f * Run.Level.Tell, false); End(); yield return null;
        }
        internal override void Fell(Vector3 push) { if (push.y > Own - 7f) { if (!lost) Burst(Me.Middle, 1.15f, 0f, 8f, 4f, new Color(1f, .95f, .7f), PitPain.Bash, false, "kernel_die"); if (!Run.Quiet) Fx.Burst(PitBit.Puff, Me.Middle, 8, 3f, .2f, .6f, new Color(1f, .98f, .9f), 5f); } }
    }

    /// <summary>HOTHEAD: a chili that glows from inside. The question: which side of the flame? It breathes a slow cone, then pants with its tongue out. When it dies it swells and bursts: step back. Fire is its element, ice is not.</summary>
    internal sealed class HotHead : Cook
    {
        const float Long = 4.8f, Half = 23f, Bite = 3.5f, Melts = .3f; float tick, spark; Vector3 trail;
        internal override float Shy { get { return 5.3f; } } internal override bool Worth { get { return base.Worth && Me.Rig.Action != "do_breath" && Me.Rig.Action != "tell_breath"; } }
        internal override void Setup() { Fireproof = true; trail = Me.Pos; On("do_tail", new PitBlow { Damage = 10f, Reach = 2f, Arc = 70f, High = .8f, Push = 5f }); Me.Heft = 1f; Stagger = .5f; ReelSeconds = 1.3f; Guts = PitBit.Drop; GutsInk = new Color(1f, .3f, .1f); GutsCount = 12; Linger = .6f; }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); Me.TurnRate = 420f; if (Far < 1.9f && Chance(.6f)) { yield return Claim(true, 1.8f, .8f); if (Turn) yield return Strike("tail"); Free(); yield return Rest(.6f); yield break; }
            yield return Approach(3.6f, 3f, 1.1f); if (Far > 4.6f) yield break; yield return Claim(true, 3.8f, 2f); if (!Turn) yield break; yield return Tell("tell_breath", false); Me.TurnRate = 40f; Me.Act("do_breath", .4f, true); for (float t = 0f; t < 1.7f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; }
            Free(); Me.TurnRate = 420f; Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(1.5f); Me.Rest(); Hold(PitMood.Open, false); yield return Circle(4f, Rnd(.5f, 1.2f), .8f);
        }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; if (PitNav.Flat(Me.Pos - trail).magnitude > 1.3f) { trail = Me.Pos; Run.Hazards.Pool(PitPatchKind.Fire, Me.Pos - Me.Front * .5f, .32f, 2.2f, 7f); } if (Me.Rig.Action != "do_breath") return; Vector3 from = Me.Rig.Point("mouth"), way = Me.Front; tick -= dt; if (tick <= 0f) { tick = .4f; foreach (var b in Run.Bodies) if (b.Owned && b.Standing) { var d = PitNav.Flat(b.Feet - Me.Pos); if (d.magnitude < Long && (d.magnitude < .7f || Vector3.Angle(d, way) < Half) && Run.Floor.Clear(Me.Middle, b.Chest)) b.Hurt(Bite, from, PitPain.Fire, d.normalized * 1.5f); } }
            if (Run.Quiet || (spark += dt) < .03f) return; spark = 0f; var v = Quaternion.Euler(Fx.R(-9f, 7f), Fx.R(-Half, Half) * .8f, 0) * way * Fx.R(7f, 9.5f); Fx.Burst(PitBit.Drop, from, 1, .3f, .2f, .55f, new Color(1f, Fx.R(.35f, .8f), .12f), -1.5f, v, 1f, 2.6f);
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Fire ? by == null ? 0f : .4f /* he likes it, but he can only eat so much */ : pain == PitPain.Shot ? (Me.Is(PitMood.Open | PitMood.Stunned) ? Melts : Melts * .4f) /* a duel is for blades: bullets melt on the way */ : (pain == PitPain.Ice ? 2f : 1f) * (Me.Is(PitMood.Open | PitMood.Stunned) ? 1.4f : .8f); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Run.Host && pain == PitPain.Ice && amount > 0f && !Me.Is(PitMood.Stunned)) Me.Rethink(Dazed(null, 2.4f)); return amount; }
        internal override void Fell(Vector3 push) { Burst(Me.Pos + Vector3.up * .5f, 2.1f, .95f, 12f, 6f, new Color(1f, .4f, .1f), PitPain.Fire); }
    }

    /// <summary>WOBBLE: a cube of jelly. Bullets stay in it. The question: what cuts? Blades make two of one, and two of each of those; fire melts any. It swallows whoever stands too close: cut your way out.</summary>
    internal sealed class Wobble : Cook
    {
        static readonly float[] Sizes = { 1f, .62f, .4f }, Shares = { 1f, .34f, .12f }; int size; float jig;
        internal override float Shy { get { return 2.6f + 1.2f * Me.Scale; } }
        internal override void Setup()
        {
            size = Mathf.Clamp(Me.Variant, 0, 2); Me.Scale = Sizes[size]; Me.Heft = 4f * Shares[size] + .3f; Me.TurnRate = 260f; Stagger = size == 0 ? .3f : .5f; ReelSeconds = 1f; Guts = PitBit.Drop; GutsInk = new Color(.62f, .95f, .12f, .9f); GutsCount = 26 - size * 8;
            On("do_slapjelly", new PitBlow { Damage = size == 0 ? 16f : 10f, Reach = 2.3f, Arc = 55f, Push = 5f, Sound = "wobble_do_slapjelly" }); On("do_gulp", new PitBlow { Damage = 5f, Reach = 1.6f, Arc = 60f, Push = 0f, Stoppable = false, Sound = "wobble_do_gulp", Then = b => { if (size != 0) return; Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 95f, Damage = 3f, Every = .8f, Most = 5f }); if (b.Grip != null && b.Grip.By == Me) Send(WordOn, b); } });
            Contact = new PitBlow { Damage = size == 2 ? 5f : 8f, Radius = .5f, High = .55f, Push = 3f, Sound = "wobble_move" };
        }
        internal override void Heard(int word, PitBody from) { if (word == WordOn) Me.Rethink(Digest()); else if (word == PitRun.WordGripBroken) { Loud("wobble_split"); Me.Rethink(Dazed(null, 1.8f)); } }
        IEnumerator Digest() { Hold(PitMood.Open, true); for (float t = 0f; t < 5.2f && (t < .4f || Holds); t += Dt) yield return null; Hold(PitMood.Open, false); yield return Do("taunt"); }
        protected override IEnumerator Enter() { if (size > 0) { yield return Leap(Stand(Me.Pos + Me.Front * 1.6f), .9f, .5f, false); yield return Still(Rnd(.2f, .6f)); } else yield return base.Enter(); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); float reach = 1.9f * Me.Scale + .3f; if (Far > reach + 2.6f || !SeesT) { for (int i = 0; i < 2 && T != null; i++) { float left; var way = Run.Floor.Nav.Way(Me.Pos, Goal, Me.Radius > .55f, out left); yield return Leap(Me.Pos + way * (1.1f + .5f * Me.Scale), .35f, .5f, false); yield return Still(.1f); } yield break; }
            yield return Claim(true, reach + 1.2f, 1.4f); if (!Turn) yield break; if (Far > reach) { yield return Approach(reach, 1.4f, 1.3f); }
            if (Far > reach + .4f || size > 0 && Chance(.6f)) { yield return Tell("tell_slapjelly", true); var over = PitNav.Flat(Goal - Me.Pos); yield return Leap(Me.Pos + Vector3.ClampMagnitude(over.normalized * (over.magnitude + .4f), 3.2f), .55f, .5f, true); Free(); Hold(PitMood.Open, true); yield return Still(size == 0 ? 1.3f : 1f); Hold(PitMood.Open, false); yield break; }
            if (size == 0 && Chance(.45f)) yield return Strike("gulp", false); else yield return Strike("slapjelly"); Free(); if (!Holds) yield return Still(Rnd(.5f, .9f));
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Cut ? 1f : pain == PitPain.Fire ? 1.6f : pain == PitPain.Shot ? .2f : .4f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (pain == PitPain.Shot && !Run.Quiet && Me.Age - jig > .2f) { jig = Me.Age; Me.Say("_stick", .8f); } return amount; }
        internal override void Died(int by) { if (size > 1 || Me.Fire > 0f) return; for (int i = 0; i < 2 && Run.Alive < 15; i++) { float yaw = Me.Yaw + (i == 0 ? 90f : -90f); Run.Spawn("wobble", Stand(Me.Pos + Quaternion.Euler(0, yaw, 0) * Vector3.forward * .4f, 1.5f), yaw, size + 1, Me.Room, Shares[size + 1]); } }
        internal override void Fell(Vector3 push) { if (size < 2) Me.Say("_split"); }
    }

    /// <summary>SMOOTHIE: a blender on three legs. The question: against the pull or into the glass? Walk against it, feed it something small, or shoot into the open jar. Then the motor needs a rest.</summary>
    internal sealed class Smoothie : Cook
    {
        const float Pull = 3.3f, Far_ = 10f, Base = .5f, Glass = .25f; float tick, swirl; internal bool Together;
        internal override float Shy { get { return 5.6f; } } internal override bool Worth { get { return base.Worth && (Me.Is(PitMood.Stunned) || Me.Rig.Action != "do_vortex"); } }
        internal override void Setup()
        {
            On("do_spit", "fire", Spit); On("do_leg", new PitBlow { Damage = 11f, Reach = 2.2f, Arc = 60f, Push = 9f, High = .9f }); Me.Heft = 7f; Me.TurnRate = 150f; Stagger = .35f; ReelSeconds = 2.2f; Guts = PitBit.Drop; GutsInk = new Color(1f, .4f, .7f); GutsCount = 40; Linger = .8f;
        }
        void Spit() { int fires = 0; foreach (var e in Me.Model.Clips[Me.Model.Clip("do_spit")].Events) if (e.Name == "fire") fires++; int n = Mathf.Max(1, 5 / Mathf.Max(1, fires)); for (int i = 0; i < n; i++) { int k = n == 1 ? fruit++ % 5 : i; Shoot(Dish.Fruit, "mouth", Me.Rig.Point("mouth") + Quaternion.Euler(0, (k - 2) * 11f, 0) * (Me.Aim - Me.Rig.Point("mouth"))); } } int fruit;
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); if (Far < 2.2f) { yield return Claim(true, 2f, .8f); if (Turn) yield return Strike("leg"); Free(); yield return Rest(.5f); yield break; }
            yield return Approach(6f, 2.5f); yield return Rest(Rnd(.4f, .9f)); if (Chance(.5f)) { yield return Claim(false, 5.5f, 2f); if (Turn && SeesT) { yield return Tell("tell_spit"); yield return Do("do_spit", 1f, Ahead(10f, .5f)); } Free(); yield return Still(Rnd(.6f, 1f)); yield break; }
            yield return Tell("tell_vortex", false); Hold(PitMood.Open, true); Me.Act("do_vortex", .3f, true); bool choked = false; for (float t = 0f; t < 3.6f && !choked; t += Dt) { if (T != null) Me.Face(T.Feet); choked = Drink(); yield return null; }
            Me.Rest(); if (choked) { Loud("smoothie_crack"); yield return Dazed(null, 3.4f); } else yield return Dazed(null, 2.4f); Hold(PitMood.Open, false);
        }
        /// <summary>Whatever is light flies in. One mouthful is one too many.</summary>
        bool Drink() { for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (f.Dead || f == Me || f.Heft > .5f || f.Is(PitMood.Hidden)) continue; var d = PitNav.Flat(Me.Pos - f.Pos); float far = d.magnitude; if (far > Far_) continue; f.Shoved += d.normalized * (26f * Dt); if (far < Me.Radius + .5f) { f.Wound(9999f, f.Middle, Vector3.up * 3f, PitPain.Fall, Me.LastBy, 0f); return true; } } return false; }
        internal override void Frame(float dt)
        {
            if (Me.Dead || Me.Rig.Action != "do_vortex") return; tick -= dt; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(Me.Pos - b.Feet); float far = d.magnitude; if (far > Far_ || !Run.Floor.Clear(Me.Middle, b.Chest)) continue; Blow(b, d.normalized * Mathf.Lerp(Pull, 1.6f, far / Far_), dt); if (far < Me.Radius + .75f && tick <= 0f) { tick = .8f; b.Hurt(12f, Me.Middle, PitPain.Cut, -d.normalized * 9f); Run.Sound.Play("smoothie_do_spit", Me.Middle, 1f); }
            }
            if (Run.Quiet || (swirl += dt) < .04f) return; swirl = 0f; float a = Me.Age * 7f; var top = Me.Pos + Vector3.up * Me.Tall; for (int i = 0; i < 2; i++) { var p = Quaternion.Euler(0, a * 57f + i * 180f, 0) * Vector3.forward * Fx.R(2f, 5f); Fx.Line(top + p, top + p * .7f + Quaternion.Euler(0, a * 57f + i * 180f + 90f, 0) * Vector3.forward * .8f, .06f, .25f, new Color(.9f, .95f, 1f, .6f)); }
        }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return kind == PitHitKind.Armor && Me.Is(PitMood.Stunned) ? PitHitKind.Body : base.Skin(shape, kind); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open | PitMood.Stunned) ? 1.1f : pain == PitPain.Shot ? Glass : Base; }
    }
}
#endif
