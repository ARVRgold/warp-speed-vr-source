#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// CORDON BLEUGH: an octopus in his own pot. Act 1: his arms slam on the beat round the pot, and an arm that has slammed is stuck for a moment. Act 2: arms in pairs, and the soup comes over the rim (the floor's script does the flood).
    /// Act 3: the hat is off, he climbs out and rushes round the pot, and only the bald top hurts him. The question in every act: when is he busy with himself?
    /// Needs marks boss (the middle of the pot) and arm1..arm8 (feet of the arms, looking outward); without them it makes a ring of its own.
    /// </summary>
    internal sealed class CordonBleugh : Cook
    {
        internal static readonly string[] Arms = { "cb_arm_a", "cb_arm_b", "cb_arm_c", "cb_arm_d" };
        const float Lid = .06f, Eyes = .5f, Tired = 1.2f, Awake = .22f, Second = .67f, Third = .34f, Ring = 7.4f;
        internal int Part = 1, Cut, Floods; Vector3 pot; float armAt, blowAt, throwAt = 7f, floodAt = 5f; int next; bool met, bald; float around, steam;
        /// <summary>What an arm that is cut off costs him: two arms an act for one visitor, three for two, four for three, five for four.</summary>
        float Chunk { get { int n = Run.Players; return n < 2 ? .17f : n < 3 ? .114f : n < 4 ? .084f : .067f; } }
        internal override string[] Brood { get { return new[] { "cb_arm_a", "cb_arm_b", "cb_arm_c", "cb_arm_d", "cb_arm", "sunnyside", "kernel", "icecube" }; } }
        internal override float Shy { get { return Part == 3 ? 6f : 9f; } } internal override bool Worth { get { return base.Worth && Me.Is(PitMood.Open | PitMood.Stunned); } }
        internal override void Setup()
        {
            pot = Me.Pos; Drives = Rooted = true; Me.Heft = 40f; Me.TurnRate = 70f; Stagger = 0f; Guts = PitBit.Drop; GutsInk = new Color(1f, .5f, .2f); GutsCount = 90; Linger = 2.5f; On("do_spit", Dish.Meatball, "mouth"); On("do_throw", "fire", Toss); On("bald_do_spit", Dish.Meatball, "mouth"); On("bald_do_throw", "fire", Toss); Contact = new PitBlow { Damage = 18f, Radius = 1.2f, Push = 9f, Stoppable = false, Sound = "cordonbleugh_do_rush" }; ContactEvery = 1.6f;
        }
        internal override void Began(string clip)
        {
            base.Began(clip); if (clip == "out") bald = true;
            if (clip == "hurtbig" || clip == "bald_hurtbig") { var was = Run.Blame; Run.Blame = Me.Kind; Run.Hazards.Ring(Me.Pos, 6.5f, 14f, 12f, 5f, new Color(1f, .6f, .2f)); Run.Blame = was; Run.Shake(Me.Pos, 1f); }
        }

        // ---- the arms
        internal Vector3 Slot(int i, out float yaw) { Vector3 at; if (Me.Room >= 0 && Run.Floor.Mark(Me.Room, "arm" + (i + 1), out at, out yaw)) return at; yaw = i * 45f; return new Vector3(pot.x, Run.Floor.Rooms.Count > 0 ? Run.OnFloor(pot + Vector3.up * .5f).y : pot.y, pot.z) + Quaternion.Euler(0, yaw, 0) * Vector3.forward * (Run.Floor.Marks(Mathf.Max(0, Me.Room), "arm") > 0 ? 5.6f : 2.2f); }
        /// <summary>The free place for an arm nearest to somebody.</summary>
        internal Vector3 Free(PitFoe but, out float yaw)
        {
            PitBody b = null; int up = 0; foreach (var o in Run.Bodies) if (o.Standing && (b == null || Chance(1f / ++up))) b = o; int best = 0; float least = 1e9f; for (int i = 0; i < 8; i++) { var p = Slot(i, out yaw); bool taken = false; foreach (var f in Run.Foes) if (f != but && !f.Dead && f.Brain is ChefArm && (f.Pos - p).sqrMagnitude < 1f) taken = true; if (taken) continue; float d = (b == null ? 0f : PitNav.Flat(p - b.Feet).sqrMagnitude) + Rnd(0f, 6f); if (d < least) { least = d; best = i; } } return Slot(best, out yaw);
        }
        bool Eager { get { return Run.Level.Melee > 1; } }
        int Out { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is ChefArm) n++; return n; } }
        /// <summary>Arms do not all come down at once.</summary>
        internal bool Allow(float gap) { if (Me.Age < blowAt) return false; blowAt = Me.Age + gap; return true; }
        internal void Lost(int by, float rest) { Cut++; if (!Run.Host) return; if (Cut % 2 == 1) (Run.Script as Floors.DeathByCatering)?.Supply(); Loud("cordonbleugh_hurt"); Feels(rest, by); }
        /// <summary>0.5.1 W: every hit on an arm counts at once, not only the last one. Whoever has a slow gun and falls before an arm is off used to begin from nothing each time, for ever. Both arms of an act cost him what they always did.</summary>
        internal void Feels(float share, int by) { if (Run.Host && share > 0f) Me.Wound(Me.Most * Chunk * share, Me.Middle, Vector3.zero, PitPain.Fall, by, 0f); }
        void Reach(int most) { if (Me.Age < armAt || Out >= most || Run.Alive > 13) return; armAt = Me.Age + (Part == 2 ? .5f : 1.6f); float yaw; var at = Free(null, out yaw); int k = next++ % 4; bool own = Run.FoeModels.ContainsKey(Arms[k]); Run.Spawn(own ? Arms[k] : "cb_arm", at, yaw, own ? 0 : k, Me.Room); }
        void Withdraw() { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Brain is ChefArm) f.Wound(99999f, f.Middle, Vector3.up * Own, PitPain.Fall, -1, 0f); }

        // ---- what he does himself
        int dish; void Toss() { if (!Run.Host || Run.Alive > 9) return; int what = dish++ % 3; string kind = what == 0 ? "sunnyside" : what == 1 ? "icecube" : "kernel"; int n = 2 + (Run.Bodies.Count > 2 ? 1 : 0) + (what == 2 ? 1 : 0); for (int i = 0; i < n; i++) { Vector3 at; var near = T != null ? T.Feet : Me.Pos + Me.Front * 9f; if (!Run.Floor.Nav.Spot(near, 3f, 5.5f, dish * 7 + i * 3, out at)) at = near; Run.Spawn(kind, at, Rnd(0f, 360f), 0, Me.Room); } }
        /// <summary>In act 3 hat and soup are gone: the clips that show him without them. "out" starts it on every machine; whoever joins later sees it by his health.</summary>
        string Bare(string clip) { return bald && Me.Model.Has("bald_" + clip) ? "bald_" + clip : clip; }
        IEnumerator Give(string name, float rate = 1f, Vector3? aim = null) { string clip = Bare("do_" + name); if (Me.Model.Has(clip)) yield return Do(clip, rate, aim); else yield return Deal(name, rate, aim); }
        IEnumerator Serve() { yield return TellFor(Bare("tell_throw"), .8f * Run.Level.Tell); yield return Give("throw"); }
        IEnumerator Spit(int n) { Hold(PitMood.Open, true); for (int i = 0; i < n; i++) { yield return TellFor(Bare("tell_spit"), ToBeat(.55f, 1), false); yield return Give("spit", 1.2f, T != null ? T.Feet + PitNav.Flat(T.Velocity) * .5f : Me.Aim); } yield return Still(.9f); Hold(PitMood.Open, false); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Stunned | PitMood.Hot | PitMood.Open, false); if (!met) { met = true; yield return Do("laugh"); }
            if (Part == 1) { Reach(Mathf.Min(4, 1 + Run.Bodies.Count)); if (Me.Share <= Second + .005f) { yield return Turn_(2); yield break; } if (Me.Age > throwAt && Run.Level != PitLevel.All[0]) { throwAt = Me.Age + 8f; yield return Serve(); } if (T != null) Me.Face(T.Feet); yield return null; yield break; }
            if (Part == 2)
            {
                Reach(Mathf.Min(4, 2 + Run.Bodies.Count / 2)); if (Me.Share <= Third + .005f) { yield return Turn_(3); yield break; } if (Me.Age > floodAt) { floodAt = Me.Age + 24f; Floods++; Me.Act("laugh"); Run.Script?.Tell("soup", 1); yield return Still(1f); }
                if (Me.Age > throwAt) { throwAt = Me.Age + (Eager ? 5f : 7f) * Mathf.Max(.9f, Run.Level.Tell); if (Chance(.35f)) yield return Serve(); else yield return Spit(Eager || Run.Players > 1 ? 3 : 2); } if (T != null) Me.Face(T.Feet); yield return null; yield break;
            }
            yield return Last();
        }
        IEnumerator Turn_(int to)
        {
            Withdraw(); Hold(PitMood.Safe, true); yield return Do("hurtbig"); Part = to; Run.Script?.Tell("chef", to);
            if (to == 2) { yield return Do("duckunder"); floodAt = Me.Age + 1f; throwAt = Me.Age + 8f; armAt = Me.Age + 6f; Hold(PitMood.Safe, false); yield break; }
            yield return Do("hatoff"); var from = Me.Pos; around = T != null ? Mathf.Atan2(Goal.x - pot.x, Goal.z - pot.z) * Mathf.Rad2Deg + 70f : 0f; var land = At_(around); Me.Act("out", 1f, true); int c = Me.Model.Clip("out"); float most = c < 0 ? 1f : Me.Model.Clips[c].Seconds; for (float t = 0f; t < most; t += Dt) { float k = t / most; var p = Vector3.Lerp(from, land, k); p.y += 3.2f * 4f * k * (1f - k); Me.Pos = p; if (T != null) Me.Face(T.Feet); yield return null; }
            Me.Pos = land; Me.Rest(); Hold(PitMood.Safe, false); yield return Do(Bare("hurtbig")); // the floor feels him land
        }
        float Wide { get { return Run.Floor.Marks(Mathf.Max(0, Me.Room), "arm") > 0 ? Ring : 5f; } }
        Vector3 At_(float degrees) { var p = pot + Quaternion.Euler(0, degrees, 0) * Vector3.forward * Wide; p.y = pot.y + 3f; float yaw; p.y = Slot(0, out yaw).y; return p; }
        IEnumerator Last()
        {
            // Round the pot, past whoever stands there; then he has to hold on to something.
            float want = Mathf.Atan2(Goal.x - pot.x, Goal.z - pot.z) * Mathf.Rad2Deg, turn = Mathf.DeltaAngle(around, want), side = turn < 0f ? -1f : 1f, go = Mathf.Abs(turn) + 55f; for (int i = 1; i <= 5; i++) Run.Script?.Tell("path", 0, 0, At_(around + side * go * i / 5f)); Me.Face(At_(around + side * 25f)); yield return TellFor("tell_rush", 1f * Run.Level.Tell, false, false); Me.Act(OrElse("do_rush", "rush"), 1f, true); Hold(PitMood.Hot, true);
            float speed = Eager ? 68f : 58f; while (go > 0f) { float step = Mathf.Min(go, speed * Dt); go -= step; around += side * step; Me.Pos = At_(around); Me.FaceNow(around + side * 90f); yield return null; }
            Hold(PitMood.Hot, false); if (T != null) Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); yield return Do(Bare("hurtbig")); Hold(PitMood.Open | PitMood.Stunned, true); yield return Still(Eager ? 3f : 3.6f); Hold(PitMood.Open | PitMood.Stunned, false); yield return Spit(Eager ? 3 : 2); if (Me.Age > throwAt) { throwAt = Me.Age + 13f; yield return Serve(); }
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool open = Me.Is(PitMood.Open | PitMood.Stunned); return Part < 3 && !bald && !open ? Lid : Me.Is(PitMood.Stunned) ? Tired : open ? Eyes : Awake; }
        /// <summary>No act can be skipped, however big the gun.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { float floor = Part == 1 ? Second : Part == 2 ? Third : 0f; return Part == 3 ? amount : Mathf.Min(amount, Mathf.Max(0f, Me.Hp - floor * Me.Most)); }
        internal override bool LastStand(int by) { return Part < 3; }
        internal override void Died(int by) { Withdraw(); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != Me) f.Wound(99999f, f.Middle, Vector3.zero, PitPain.Fall, by, 0f); }
        internal override void Frame(float dt) { var floor = Run.Script as Floors.DeathByCatering; if (floor != null && Run.Host && Me.Share < floor.Lowest) floor.Lowest = Me.Share; if (!bald && Me.Share < Third - .02f) bald = true; Wear(bald, "bald_"); if (Run.Quiet || Me.Dead || (steam += dt) < .12f) return; steam = 0f; var s = Fx.Sphere() * 3.6f; s.y = 0f; Fx.Burst(PitBit.Puff, pot + s + Vector3.up * .4f, 1, .3f, .9f, 1.6f, new Color(1f, .9f, .8f, .35f), -.5f, Vector3.up * 1.6f, 1f, 2.2f); }
    }

    /// <summary>
    /// An arm of the chef. a: the cleaver, comes down fast and sticks long. b: the whisk, sweeps low (jump). c: the rolling pin, sends a wave along the floor (jump). d: the torch, leaves fire where it struck.
    /// In the air it hardly feels anything; stuck in the floor it is just an arm.
    /// </summary>
    internal sealed class ChefArm : Cook
    {
        const float Long = 6.3f, Half = .85f, Up = .25f, Down = 1.2f; char tool; float home, bubble, felt = 1f; /* what is left of it, as far as he has felt it */ PitBlow slam, sweep;
        /// <summary>1, and less for everybody who has already fallen into the soup a few times. The script says it on every machine.</summary>
        float Soft { get { var s = Run.Script as Floors.DeathByCatering; return (Run.Players > 1 ? 1.35f : 1f) * (s == null ? 1f : 1f - .1f * Mathf.Min(5, s.Gentle)); } }
        internal override float Shy { get { return 5f; } } internal override bool Worth { get { return base.Worth && Me.Is(PitMood.Open | PitMood.Stunned); } }
        internal override void Setup()
        {
            tool = Me.Kind.Length > 7 ? Me.Kind[7] : (char)('a' + Mathf.Clamp(Me.Variant, 0, 3)); home = Me.Yaw; Rooted = Drives = true; Me.Heft = 30f; Me.TurnRate = 110f; Stagger = 0f; Guts = PitBit.Drop; GutsInk = new Color(1f, .45f, .5f); GutsCount = 26; Linger = .6f; slam = new PitBlow { Damage = 14f, Push = 6f, Lift = .4f, Stoppable = false, Sound = "cb_arm_do_slam" };
            On("do_slam", "strike", Slam); On("do_sweep", sweep = new PitBlow { Damage = 10f, Reach = Long - .8f, Arc = 80f, High = .6f, Push = 6f, Stoppable = false, Sound = "cb_arm_do_sweep" }); On("do_throw", Dish.Meatball, Me.Model.Points.ContainsKey("a11") ? "a11" : "mouth");
        }
        /// <summary>VOICE: the four arms share the sounds of cb_arm; the core looks for cb_arm_a_... and finds none.</summary>
        void Voice(string what) { if (Me.Kind.Length > 6 && !Run.Quiet) { string name = "cb_arm_" + what; if (Run.Sound.Has(name)) Run.Sound.Play(name, Me.Middle, 1f); } }
        internal override void Began(string clip) { base.Began(clip); if (clip != "die" && clip != "hurt") Voice(clip); slam.Damage = 14f * Soft; sweep.Damage = 10f * Soft; if (clip == "tell_slam" && !Run.Quiet) Fx.Lane(Me.Pos, Toward, Half * 2f, Long, Mathf.Max(.6f, Me.Rig.ActionLeft), new Color(1f, .3f, .15f)); if (clip == "rise" && !Run.Quiet) Fx.Burst(PitBit.Drop, Me.Pos + Vector3.up * .4f, 20, 5f, .2f, .8f, new Color(1f, .6f, .25f), 8f, Vector3.up * 4f); }
        float Toward { get { return Mathf.Atan2(Me.Aim.x - Me.Pos.x, Me.Aim.z - Me.Pos.z) * Mathf.Rad2Deg; } }
        void Slam()
        {
            var way = Me.Front; Run.Shake(Me.Pos + way * 4f, .8f); if (!Run.Quiet) for (int i = 1; i < 6; i++) Fx.Dust(Me.Pos + way * i, .6f, new Color(1f, .85f, .65f, .8f)); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(b.Feet - Me.Pos); float along = Vector3.Dot(d, way), off = (d - way * along).magnitude; if (along > -.3f && along < Long && off < Half + PitBody.Thick) { /* out from under it, not along it: nobody has the arm in his eyes while it lies there */ if (b.Hurt(slam.Damage, Me.Pos + way * along + Vector3.up, slam.Pain, (Beside(d - way * along, way, b) + Vector3.up * .3f) * 7.5f) > 0f && !Run.Quiet) { Run.Fx.Hit(b.Chest, .6f, Me.Model.Accent); Run.Sound.Play(slam.Sound, b.Chest, .9f); } } else if (off < Half + 1.2f && along < Long) Run.Dodged(b); }
            if (tool == 'c') Run.Hazards.Ring(Me.Pos + way * 4.6f, 5.5f, 5f, 8f * Soft, 4f, new Color(1f, .8f, .4f)); if (tool == 'd') for (int i = 1; i < 4; i++) Run.Hazards.Pool(PitPatchKind.Fire, Me.Pos + way * (i * 1.7f + .6f), .7f, 2.8f, 8f * Soft);
        }
        static Vector3 Beside(Vector3 off, Vector3 way, PitBody b) { return off.sqrMagnitude > .0025f ? off.normalized : Quaternion.Euler(0, b.Index % 2 == 0 ? 90f : -90f, 0) * way; }
        /// <summary>An arm on the floor is in the way: whoever walks into it slides off to the side.</summary>
        void Aside(float dt) { var way = Me.Front; foreach (var b in Run.Bodies) { if (!(b is PitSelf) || !b.Standing) continue; var d = PitNav.Flat(b.Head - Me.Pos); float along = Vector3.Dot(d, way); var off = d - way * along; if (along > .2f && along < Long - .4f && off.magnitude < .8f) SpeedModifierBus.RaiseVelocityImpulse(Beside(off, way, b), (1.1f - off.magnitude) * 30f * dt); } }
        protected override IEnumerator Enter() { yield return Rise(); }
        IEnumerator Rise() { Hold(PitMood.Hidden, true); yield return Still(.9f); Hold(PitMood.Hidden, false); yield return Do("rise"); }
        CordonBleugh Chef { get { foreach (var f in Run.Foes) if (!f.Dead) { var c = f.Brain as CordonBleugh; if (c != null) return c; } return null; } }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); Me.Act("sway", 1f, true); float calm = Rnd(.35f, .9f); for (float t = 0f; t < calm; t += Dt) { Look(); yield return null; } var chef = Chef; float gap = (chef == null || chef.Part == 1 ? 1.1f : .75f) * Mathf.Max(.9f, Run.Level.Tell) + Mathf.Max(.2f, 1.6f - Soft) / Mathf.Max(1, Run.Players); for (float t = 0f; t < 5f && chef != null && !chef.Allow(gap); t += Dt) { Look(); yield return null; }
            float off = T == null ? 99f : Mathf.Abs(Mathf.DeltaAngle(home, Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg)); if (Far > Long + 1f || off > 80f) { if (Chance(off > 80f ? .4f : .8f)) { yield return TellFor("tell_throw", .8f * Run.Level.Tell); yield return Deal("throw", 1f, T != null ? T.Feet + PitNav.Flat(T.Velocity) * .5f : Me.Aim); Hold(PitMood.Open, true); Me.Act("stuck", .7f, true); yield return Still(1.5f); Hold(PitMood.Open, false); Me.Rest(); } else yield return Elsewhere(chef); yield break; }
            if (tool == 'b' ? Chance(.55f) : Chance(.12f)) { yield return TellFor("tell_sweep", 1f * Run.Level.Tell, false); yield return Deal("sweep"); Hold(PitMood.Open, true); Me.Act("stuck", 1f, true); yield return Still(1.3f); Hold(PitMood.Open, false); yield break; }
            int c = Me.Model.Clip("do_slam"); float hit = c < 0 ? .2f : Me.Model.Clips[c].EventAt("strike", .2f), least = Mathf.Max(.6f, .75f * Run.Level.Tell) + (Watched ? 0f : .3f); float wait = ToBeat(least + hit, 1) - hit; Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); yield return TellFor("tell_slam", wait, false, false); yield return Deal("slam"); Me.Act("stuck", 1f, true); Hold(PitMood.Open, true); yield return Still(tool == 'a' ? 2.3f : 1.8f); Hold(PitMood.Open, false); Me.Rest();
        }
        void Look() { if (T == null) return; float want = Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg, d = Mathf.Clamp(Mathf.DeltaAngle(home, want), -70f, 70f); Me.Face(Me.Pos + Quaternion.Euler(0, home + d, 0) * Vector3.forward * 5f); }
        IEnumerator Elsewhere(CordonBleugh chef) { if (chef == null) { yield return Still(.5f); yield break; } Me.Rest(); float y = Me.Pos.y; for (float t = 0f; t < .6f; t += Dt) { Me.Pos += Vector3.down * (7f * Dt); yield return null; } Hold(PitMood.Hidden, true); float yaw; var at = chef.Free(Me, out yaw); at.y = y; Me.Pos = at; home = yaw; Me.FaceNow(yaw); yield return Rise(); }
        internal override void Died(int by) { if (by >= 0) Chef?.Lost(by, felt); }
        internal override void Fell(Vector3 push) { Voice("die"); if (Me.Model.Has("cutoff")) Me.Rig.Play("cutoff", 1f, true); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return (pain == PitPain.Cut ? 1.15f : 1f) * (Me.Is(PitMood.Open | PitMood.Stunned) ? Down : Up); }
        internal override void Frame(float dt) { if (Run.Host && !Me.Dead && Me.Share < felt - .02f) { float was = felt; felt = Me.Share; Chef?.Feels(was - felt, Me.LastBy); } if (!Me.Dead && Me.Is(PitMood.Open)) Aside(dt); if (Run.Quiet || Me.Dead || !Me.Is(PitMood.Hidden) || (bubble += dt) < .05f) return; bubble = 0f; var s = Fx.Sphere() * .6f; s.y = .1f; Fx.Burst(PitBit.Drop, Me.Pos + s, 1, 1f, .16f, .5f, new Color(1f, .7f, .3f), 4f, Vector3.up * 2.4f); }
    }
}
#endif
