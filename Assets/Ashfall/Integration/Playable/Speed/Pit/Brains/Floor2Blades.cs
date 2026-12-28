#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>NIGIRI: a ninja of rice. Bows, dashes along a line, cuts twice, all on the beat. The question: do you hold your blade in the way on the beat? Then its sword flies aside and it is yours. From the front it cuts bullets in half; behind it, everything works.</summary>
    internal sealed class Nigiri : Cook
    {
        const float Wide = 75f, Rice = .25f, Sharp = 1.4f, Rush = 13f; int parried; bool bowed;
        internal override float Shy { get { return 2.5f; } } internal override bool Worth { get { return base.Worth && Me.Is(PitMood.Open | PitMood.Stunned); } }
        internal override void Setup()
        {
            Contact = new PitBlow { Damage = 11f, Radius = .4f, Push = 3f, Pain = PitPain.Cut, Sound = "nigiri_do_dash" }; ContactEvery = 1.2f; OnCut("do_cut1", new PitBlow { Damage = 7f, Reach = 1.75f, Arc = 50f, Push = 1.5f, Pain = PitPain.Cut }, .08f); OnCut("do_cut2", new PitBlow { Damage = 9f, Reach = 1.85f, Arc = 50f, Push = 3f, Pain = PitPain.Cut }, .08f);
            Me.Heft = .8f; Me.TurnRate = 460f; Stagger = 0f; Guts = PitBit.Confetti; GutsInk = Color.white; GutsCount = 14;
        }
        internal override void Began(string clip) { base.Began(clip); if (clip == "tell_dash" && !Run.Quiet) Fx.Lane(Me.Pos, Mathf.Atan2(Me.Aim.x - Me.Pos.x, Me.Aim.z - Me.Pos.z) * Mathf.Rad2Deg, .8f, 6.4f, .7f, new Color(1f, .2f, .55f)); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); if (!bowed) { bowed = true; if (T != null) Me.Face(T.Feet); yield return Do(OrElse("bow", "taunt"), 1.2f); }
            if (Far > 7f || !SeesT) { yield return Approach(5f, 3f); yield break; } yield return Circle(3.9f, Rnd(.7f, 1.5f), .9f); yield return Claim(true, 3.9f, 3f); if (!Turn) yield break;
            if (Far > 2.8f && Chance(.55f)) { float yaw = Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg; Me.FaceNow(yaw); yield return TellFor("tell_dash", ToBeat(Mathf.Max(.55f, .62f * Run.Level.Tell) + (Watched ? 0f : .3f)), true, false); Me.FaceNow(yaw); yield return Charge(Rush, .5f, 0f, "do_dash", 1.8f); Free(); if (Crashed) { yield return Dazed("reel", 1.7f); yield break; } }
            else { yield return Approach(1.5f, 1.6f, 1.2f); if (Far > 2.2f) { Free(); yield break; } yield return OnBeat("cut1", 1, true, true, .5f, 1.3f, 1f); if (Far < 3.4f) yield return OnBeat("cut2", 1, true, true, .2f, 1.3f, 1f); Free(); }
            Hold(PitMood.Open, true); yield return Still(Rnd(.8f, 1.1f)); Hold(PitMood.Open, false);
        }
        IEnumerator Riposte() { Free(); yield return Do("parry"); yield return Claim(true, 2f, .8f); if (Turn && Far < 2.4f) yield return OnBeat("cut1", 1, true, true, .35f); Free(); Hold(PitMood.Open, true); yield return Still(.8f); Hold(PitMood.Open, false); }
        internal override void Stopped(PitBody by) { Me.Rethink(Dazed("reel", 1.7f)); }
        bool Guards(PitBody by) { return !Me.Is(PitMood.Open | PitMood.Stunned | PitMood.Hot) && Before(by, Wide); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { float how = pain == PitPain.Cut ? Sharp : pain == PitPain.Shot ? .8f : 1f; return !Guards(by) ? how : pain == PitPain.Shot ? 0f : pain == PitPain.Fire ? how : how * Rice; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Me.Is(PitMood.Open | PitMood.Stunned | PitMood.Hot) || !From(by, Wide)) return amount; if (!Run.Host) return amount; if (!Me.Rig.Busy) Me.Act("parry"); if (pain != PitPain.Shot && ++parried >= 3) { parried = 0; Me.Rethink(Riposte()); } return amount;
        }
    }

    /// <summary>WOK STAR: the sushi master in his own shell. Three cuts on the beat; stop three and he reels. The question: can you keep time? His spin has to be let past, his thrown wok leaves his back bare. Whoever bows gets a bow and a moment.</summary>
    internal sealed class WokStar : Cook
    {
        const float Shell = .22f, Reel_ = 3.2f; int stopped, act = 1, turn; bool bowed; float bounce; Vector3 slide, den;
        internal override float Shy { get { return Me.Rig.Action == "wokspin" || Me.Rig.Action == "do_wokspin" ? 6f : 3.4f; } } internal override bool Worth { get { return base.Worth && Me.Is(PitMood.Open | PitMood.Stunned); } }
        internal override void Setup()
        {
            den = Me.Pos; Contact = new PitBlow { Damage = 8f, Radius = .95f, Push = 7f, Stoppable = false, Sound = "wokstar_do_wokspin" }; ContactEvery = 1.3f; OnCut("do_cut1", new PitBlow { Damage = 7f, Reach = 2.9f, Arc = 42f, Push = 3f, Sound = "pan_hit" }, .08f); OnCut("do_cut2", new PitBlow { Damage = 8f, Reach = 2.9f, Arc = 60f, Push = 3f, Low = .45f, Pain = PitPain.Cut }, .08f); OnCut("do_cut3", new PitBlow { Damage = 12f, Reach = 3.1f, Arc = 48f, Push = 6f, Pain = PitPain.Cut }, .08f);
            On("do_cut3", "strike", () => Run.Shake(Me.Pos, .6f)); On("do_throwwok", Dish.Wok, "mouth"); Me.Heft = 11f; Me.TurnRate = 200f; Stagger = 0f; Guts = PitBit.Confetti; GutsCount = 60; Linger = 1.5f;
        }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Safe | PitMood.Stunned | PitMood.Hot, false); if (!bowed) { bowed = true; yield return Bow(); }
            if (Me.Pos.y > den.y + .35f) yield return Down();
            int now = Me.Share > .66f ? 1 : Me.Share > .33f ? 2 : 3; if (now != act) { act = now; Hold(PitMood.Safe, true); yield return Do("taunt"); Hold(PitMood.Safe, false); Hold(PitMood.Fast, act == 3); turn = 1; }
            Me.Act("guard", 1f, true); yield return Approach(2.7f, Rnd(1.6f, 2.8f), 1.15f, false); Me.Rest(); int what = turn++ % 3;
            if (what == 1) { yield return Spin(act == 1 ? 3.2f : act == 2 ? 4f : 4.6f); yield break; } if (what == 2 && Far > 3f) { yield return Throw(); yield break; } if (Far > 4.6f) { if (SeesT) yield return Pounce(); if (Far > 4.6f) yield break; }
            stopped = 0; float calm = act == 1 ? .15f : 0f; yield return OnBeat("cut1", 1, true, true, .5f + calm, 2f, 1.9f); yield return OnBeat("cut2", 1, true, true, .35f + calm, 2f, 1.9f); yield return OnBeat("cut3", 1, true, true, .45f + calm, 2f, 1.9f); Hold(PitMood.Open, true); yield return Still(act == 1 ? 1.7f : 1.4f); Hold(PitMood.Open, false);
        }
        /// <summary>The ledges along the walls are not for him: up there no blade reaches him and no way leads down.</summary>
        bool Up(Vector3 at) { at.y = den.y + .7f; int n = Run.Floor.Nav.Nearest(at, .5f); var on = n < 0 ? den : Run.Floor.Nav.Place(n); return on.y > den.y + .35f && PitNav.Flat(on - at).magnitude < .36f || Run.OnFloor(at + Vector3.up * .2f).y > den.y + .35f; }
        IEnumerator Down() { var to = den; for (float k = .15f; k < 1f; k += .1f) { var p = Vector3.Lerp(Me.Pos, den, k); p.y = den.y + .2f; if (!Up(p) && Run.Floor.Nav.Walkable(Run.OnFloor(p))) { to = Run.OnFloor(p); break; } } yield return Leap(Stand(to), .8f, .5f, false); }
        IEnumerator Bow() { if (T != null) Me.Face(T.Feet); Me.Act("bow", 1f, true); bool polite = false; for (float t = 0f; t < 2f; t += Dt) { foreach (var b in Run.Bodies) if (b.Standing && b.Head.y - b.Feet.y < 1.2f) polite = true; yield return null; } Me.Rest(); if (!polite) yield break; Loud("wokstar_bow"); Hold(PitMood.Open, true); yield return Do("taunt"); yield return Still(1.5f); Hold(PitMood.Open, false); }
        /// <summary>Whoever keeps away gets him all the same: he draws the pan back, and then he is there, and the three cuts follow. A step to the side, or block them.</summary>
        IEnumerator Pounce()
        {
            Hold(PitMood.Open, false); yield return TellFor("tell_cut3", .65f * Run.Level.Tell, false); var way = PitNav.Flat(Ahead(12f, .6f) - Me.Pos); float far = Mathf.Min(way.magnitude - 1.7f, 9f); if (far < 1f) yield break; var to = Me.Pos + way.normalized * far; to.y = den.y + .2f; if (Up(to) || !Run.Floor.Nav.Walkable(Run.OnFloor(to))) yield break; if (!Run.Quiet) Loud("wokstar_do_wokspin"); yield return Leap(Stand(to), 1.2f, .5f, true); Run.Shake(Me.Pos, .5f); if (T != null) Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg);
        }
        /// <summary>Into the shell and round and round, from wall to wall; then the room keeps turning for him.</summary>
        IEnumerator Spin(float seconds)
        {
            yield return Tell("tell_wokspin", false); Hold(PitMood.Safe, true); Hold(PitMood.Hot, true); Me.Act("do_wokspin", 1f, true); slide = PitNav.Flat(Goal - Me.Pos).normalized; Me.Bumped = false; for (float t = 0f; t < seconds; t += Dt)
            {
                float pace = act == 3 ? 7.4f : 6.2f; if (Me.Bumped || !Run.Floor.Nav.Walkable(Me.Pos + slide * 1.3f) || Up(Me.Pos + slide * 1.3f)) { Me.Bumped = false; if (bounce <= 0f) { bounce = .3f; Run.Shake(Me.Pos, .4f); Loud("pan_hit"); var to = PitNav.Flat(Goal - Me.Pos).normalized; slide = Quaternion.Euler(0, Rnd(-28f, 28f), 0) * (to.sqrMagnitude > .1f ? to : -slide); } } bounce -= Dt; /* he slides on for a good half meter: stop that at the edge, too */ if (Me.Vel.sqrMagnitude > 1f && Up(Me.Pos + PitNav.Flat(Me.Vel).normalized * .55f)) Me.Vel = Vector3.zero; Me.Go(Up(Me.Pos + slide * .55f) ? Vector3.zero : slide * pace); yield return null;
            }
            Hold(PitMood.Safe | PitMood.Hot, false); yield return Dazed(null, 2.6f);
        }
        /// <summary>The throwing clip runs at two thirds, so that the wok is back in his hand when he reaches for it. Until then he has nothing to hide behind.</summary>
        IEnumerator Throw() { for (int i = act >= 2 ? 2 : 1; i > 0; i--) { Hold(PitMood.Open, false); yield return Tell("tell_throwwok"); Me.Act("do_throwwok", .67f, false, T != null ? T.Chest : Me.Aim); yield return Still(.3f); Hold(PitMood.Open, true); yield return Still(i > 1 ? 2.2f : 3.5f); } Hold(PitMood.Open, false); }
        internal override void Stopped(PitBody by) { Loud("wokstar_parry"); if (++stopped < (act == 3 ? 2 : 3)) return; stopped = 0; Me.Rethink(Dazed("reel", Reel_)); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { float how = pain == PitPain.Cut ? 1.15f : 1f; return Me.Is(PitMood.Open | PitMood.Stunned) ? how : pain == PitPain.Shot && Before(by, 80f) ? 0f : how * Shell; }
        /// <summary>One opening never costs him more than the rest of an act: then he closes up and comes back with the next one.</summary>
        float rang; internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) { if (pain == PitPain.Shot && Me.Age - rang > .25f) { rang = Me.Age; Tink(by, at); } return amount; }
            float end = Me.Share > .66f ? .655f : Me.Share > .33f ? .325f : 0f, left = Me.Hp - end * Me.Most; if (end <= 0f || amount < left) return amount; if (Run.Host) Me.Rethink(null); return left;
        }
    }

    /// <summary>SILVER SERVICE: a waiter behind his dome. The question: will you wait until he serves? Shots at the dome come back to you; when he lifts it there is a pudding under it, and behind it a waiter. Turns slowly, so walk round him.</summary>
    internal sealed class SilverService : Cook
    {
        const float Wide = 72f, Soft = 1.4f, Dented = .15f; bool bowed; float rang, whirl;
        internal override float Shy { get { return 4.4f; } } internal override bool Worth { get { return base.Worth && (Me.Is(PitMood.Open | PitMood.Stunned) || T == null || !Before(T, Wide)); } }
        internal override void Setup() { On("do_serve", "fire", () => Shoot(Dish.Pudding, Spot("bomb"), Me.Aim, Me.Share < .55f ? 2 : 1, 24f)); On("tell_serve", "open", () => { if (Run.Host) Hold(PitMood.Open, true); }); On("do_peck", new PitBlow { Damage = 10f, Reach = 1.9f, Arc = 40f, Push = 4f }); Me.Heft = 1.6f; Me.TurnRate = 150f; ReelSeconds = 1.8f; Stagger = .6f; Guts = PitBit.Spark; GutsCount = 18; }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); Me.TurnRate = whirl > 0f ? 420f : 150f; whirl = 0f; if (!bowed) { bowed = true; yield return Do("bow"); } Me.Act("guard", 1f, true); if (Far > 9f || !SeesT) { yield return Approach(6f, 3f); Me.Rest(); yield break; }
            if (Far < 2.6f) { Me.Rest(); yield return Claim(true, 1.6f, 1f); if (Turn) yield return Approach(1.4f, .9f, 1.5f); if (Turn && Far < 2f) yield return Strike("peck"); Free(); yield return Rest(.35f); yield break; }
            yield return Approach(4.2f, Rnd(.6f, 1.3f), 1f); yield return Rest(Rnd(.1f, .4f)); yield return Claim(false, 4.5f, 2.5f); Me.Rest(); if (!Turn || !SeesT) { Free(); yield break; }
            yield return Tell("tell_serve"); Hold(PitMood.Open, true); yield return Do("do_serve", 1f, Ahead(9f, .8f)); Free(); if (Chance(.3f)) yield return Do("bow", 1.2f); else yield return Still(.6f); Hold(PitMood.Open, false);
        }
        internal override float Taste(PitShotKind kind) { return kind == Dish.Pudding ? 1.2f : 1f; }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return kind == PitHitKind.Armor && Me.Is(PitMood.Open | PitMood.Stunned) ? PitHitKind.Body : base.Skin(shape, kind); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open | PitMood.Stunned) ? Soft : !Before(by, Wide) ? 1f : pain == PitPain.Shot ? 0f : pain == PitPain.Fire ? .6f : Dented; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount <= 0f && pain == PitPain.Shot && Me.Age - rang > .3f) { rang = Me.Age; Tink(by, at); } if (amount > 0f && Run.Host && !Me.Is(PitMood.Open | PitMood.Stunned) && !From(by, Wide)) { whirl = 1f; Me.TurnRate = 420f; } return amount; }
    }

    /// <summary>PINCH: a lobster in full plate. The question: do you get behind it? It turns slowly. Its clamp holds on; hit the soft claw or tear loose. If the clamp misses, both claws are stuck in the floor for a moment.</summary>
    internal sealed class Pinch : Cook
    {
        const float Wide = 72f, Plate = .2f, Behind = 1.6f; PitBody prey;
        internal override float Shy { get { return 3.6f; } } internal override bool Worth { get { return base.Worth && (Me.Is(PitMood.Open | PitMood.Stunned) || T == null || !Before(T, Wide) || Far > 5f); } }
        internal override void Setup()
        {
            On("do_clamp", new PitBlow { Damage = 6f, Reach = 2f, Arc = 38f, Push = 0f, Stoppable = false, Sound = "pinch_do_clamp", Then = Clamp }); On("do_snap", new PitBlow { Damage = 9f, Reach = 1.9f, Arc = 50f, Push = 4f }); On("do_flick", new PitBlow { Damage = 9f, Reach = 2.2f, Arc = 180f, Push = 7f, High = .7f, Stoppable = false, Sound = "axe_swing" });
            Me.Heft = 5f; Me.TurnRate = 78f; Stagger = .45f; ReelSeconds = 2.2f; Guts = PitBit.Spark; GutsInk = new Color(1f, .4f, .2f); GutsCount = 24;
        }
        void Clamp(PitBody b) { Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 70f, Damage = 3f, Every = .8f, Most = 4f, Pain = PitPain.Bash }); if (b.Grip != null && b.Grip.By == Me) Send(WordOn, b); }
        internal override void Heard(int word, PitBody from) { if (word == WordOn) { prey = from; Me.Rethink(Have()); } else if (word == PitRun.WordGripBroken && prey != null) { prey = null; Me.Rethink(Dazed(null, 2f)); } }
        IEnumerator Have() { Hold(PitMood.Open, true); Me.Act("hold", 1f, true); for (float t = 0f; t < 4.2f && (t < .4f || Holds); t += Dt) yield return null; prey = null; Me.Rest(); Hold(PitMood.Open, false); yield return Do("taunt"); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); prey = null; if (T != null && Far < 2.5f && !Before(T, 105f)) { yield return Tell("tell_flick", false, false); Me.Act("do_flick"); yield return Leap(Stand(Me.Pos - PitNav.Flat(Goal - Me.Pos).normalized * 3.6f), .7f, .5f, false); yield return Rest(.9f); yield break; }
            if (Far > 2.8f) { yield return Approach(2.6f, 1.6f, 1.1f); if (Far > 3f) yield break; } yield return Claim(true, 2.8f, 1.6f); if (!Turn) yield break;
            if (Chance(.5f)) { yield return Strike("snap"); Free(); if (Me.Model.Has("guard")) Me.Act("guard", 1f, true); yield return Still(Rnd(.6f, 1f)); Me.Rest(); yield break; }
            yield return Tell("tell_clamp", false); Me.Act("do_clamp"); for (float t = 0f; t < .32f; t += Dt) { Me.Go(Me.Front * 5f); yield return null; } yield return Still(.35f); Free(); if (prey != null || Holds) { yield return Have(); yield break; } Hold(PitMood.Open, true); Loud("cleaver_stick"); Me.Act("stun", 1f, true); yield return Still(1.7f); Me.Rest(); Hold(PitMood.Open, false);
        }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return kind == PitHitKind.Armor && Me.Is(PitMood.Open | PitMood.Stunned) ? PitHitKind.Soft : base.Skin(shape, kind); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open | PitMood.Stunned) ? 1.15f : Before(by, Wide) ? pain == PitPain.Fire ? .5f : Plate : Behind; }
    }
}
#endif
