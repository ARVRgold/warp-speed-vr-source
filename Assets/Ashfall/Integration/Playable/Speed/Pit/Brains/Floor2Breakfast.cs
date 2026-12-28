#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>SUNNY SIDE: slides in curves on its own grease and flips itself onto your face. The question: can you hit it while it flies? On the floor it only slips away under the pan. Stuck on you, it has to be pulled off.</summary>
    internal sealed class SunnySide : Cook
    {
        const float Slip = .32f, Aloft = 2.2f; PitPain last; bool flew; PitBody face; bool off;
        internal override float Shy { get { return 1.4f; } }
        internal override void Setup() { Contact = new PitBlow { Damage = 5f, Radius = .3f, Push = .8f, Sound = "sunnyside_stuck", Then = Stick }; Me.Heft = .35f; Stagger = 0f; Guts = PitBit.Drop; GutsInk = new Color(1f, .78f, .12f); GutsCount = 9; Linger = 0f; }
        void Stick(PitBody b) { Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 40f, Damage = 3f, Every = .8f, Most = 2.5f, Pain = PitPain.Fire }); if (b.Grip != null && b.Grip.By == Me) Send(WordOn, b); }
        internal override void Heard(int word, PitBody from) { if (word == WordOn) { face = from; Me.Rethink(OnFace(from)); } else if (word == PitRun.WordGripBroken && face != null) { off = true; Me.Rethink(Flung(face)); } }
        IEnumerator OnFace(PitBody b) { off = false; Me.Set(PitMood.Air, false); Me.Set(PitMood.Safe, true); Drives = true; Me.Act("stuck", 1f, true); for (float t = 0f; t < 2.6f && b.Standing; t += Dt) { Me.Pos = b.Head + b.Look * .35f + Vector3.down * (Me.Tall * .5f + .12f); yield return null; } yield return Flung(b); }
        IEnumerator Flung(PitBody b) { face = null; Drives = false; Me.Set(PitMood.Safe, false); Me.Rest(); var to = Stand(b.Feet + PitNav.Flat(b.Look).normalized * (off ? 3f : 1.8f)); yield return Leap(to, .45f, .5f, false); yield return Dazed(null, off ? 1.7f : 1f); }
        protected override IEnumerator Turns()
        {
            Drives = false; face = null; Hold(PitMood.Safe | PitMood.Stunned, false); float wave = Rnd(0f, 6f);
            for (float t = 0f; t < 5f && T != null && T.Standing && (Far > 2.7f || !SeesT); t += Dt) { float left; var way = Run.Floor.Nav.Way(Me.Pos, Goal, false, out left); if (left > 2.5f) way = Quaternion.Euler(0, 46f * Mathf.Sin(t * 3.1f + wave), 0) * way; Me.Go(way * Me.Speed); yield return null; }
            yield return Claim(true, 2.9f, 2f); if (!Turn) yield break; if (Far > 3.4f) yield return Approach(2.7f, 1.2f, 1.2f); yield return Tell("tell_flip"); var over = PitNav.Flat(Goal - Me.Pos); var to = Me.Pos + Vector3.ClampMagnitude(over.normalized * (over.magnitude + .7f), 3.7f); flew = false;
            yield return Leap(to, 1.05f, .62f, true, "do_flip"); Free(); yield return Dazed(null, Rnd(.9f, 1.3f)); if (Chance(.3f)) yield return Do("taunt"); yield return Circle(3.2f, Rnd(.3f, .9f), 1f);
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Air | PitMood.Stunned) ? Aloft : pain == PitPain.Bash ? Slip : 1f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { last = pain; flew = Me.Is(PitMood.Air); return amount; }
        /// <summary>Batted out of the air, it is a thing that flies: into the next foe if there is one.</summary>
        internal override void Died(int by) { if (!Me.LastAir || Me.LastPain != PitPain.Bash || by < 0 || by >= Run.Bodies.Count || !Run.Bodies[by].Owned) return; var b = Run.Bodies[by]; var next = Run.NearestFoe(Me.Middle, 12f, b.Look, 45f); var way = next != null ? (next.Middle - Me.Middle).normalized : (PitNav.Flat(b.Look).normalized + Vector3.up * .15f).normalized; var s = Run.Shots.Throw(Dish.Egg, Me.Middle, way * Dish.Egg.Speed, b); Run.Net?.ShotReturned(s); }
        internal override void Fell(Vector3 push) { Run.Hazards.Pool(PitPatchKind.Grease, Me.Pos, .6f, 4f); }
        internal override void Frame(float dt)
        {
            if (Me.Dead || Me.Rig.Action != "stuck" || Me.Target < 0 && face == null) return; PitBody b = face; if (b == null) foreach (var o in Run.Bodies) if (o.Grip != null && o.Grip.By == Me) b = o; if (b == null) b = T; if (b == null) return;
            Me.Rig.Root.SetPositionAndRotation(b.Head + b.Look * .35f + Vector3.down * .13f, /* far enough to focus on, low enough to look over it */ Quaternion.LookRotation(b.Look, Vector3.up) * Quaternion.Euler(-90f, 0, 0)); if (b.Owned && b.Grip != null && b.Grip.By == Me && Plucks(b, b.Head + b.Look * .3f + Vector3.down * .12f, .36f)) Run.Struggle(b, 99f);
        }
    }

    /// <summary>POPPER: clicks its lever and shoots two slices of toast; ducks into its chrome shell in between. The question: can you bat them back? Its own toast jams it. Variant 1 lives in a hatch and only shows itself to shoot.</summary>
    internal sealed class Popper : Cook
    {
        bool hatch, up; Vector3 home; float smoke, stuffed; const float Deep = .95f;
        internal override float Shy { get { return hatch ? 2.6f : 5f; } }
        internal override void Setup() { On("do_pop", Dish.Toast, "slots"); hatch = Me.Variant == 1; home = Me.Pos; Rooted = Drives = hatch; Me.Heft = 1f; Stagger = .5f; ReelSeconds = 2.2f; Guts = PitBit.Spark; GutsCount = 16; }
        internal override float Taste(PitShotKind kind) { if (kind == Dish.Toast) stuffed = 2.4f; return 1f; }
        protected override IEnumerator Enter() { if (!hatch) { yield return base.Enter(); yield break; } Me.Pos = home + Vector3.down * Deep; Hold(PitMood.Hidden, true); yield return Still(Rnd(.1f, .5f)); }
        IEnumerator Lift(bool on) { float from = Me.Pos.y, to = on ? home.y : home.y - Deep; if (on) Hold(PitMood.Hidden, false); for (float t = 0f; t < .24f; t += Dt) { float k = t / .24f; Me.Pos = new Vector3(home.x, Mathf.Lerp(from, to, on ? Mathf.Sin(k * 1.9f) / Mathf.Sin(1.9f) : k), home.z); if (T != null) Me.Face(T.Feet); yield return null; } Me.Pos = new Vector3(home.x, to, home.z); up = on; if (!on) Hold(PitMood.Hidden, true); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Safe | PitMood.Stunned, false); if (hatch) { yield return Peep(); yield break; }
            if (Far > 10f || !SeesT) { yield return Approach(8f, 4f); yield break; } if (Far < 3.4f) yield return BackOff(5.5f, 1.4f, 1.2f); Duck(true); yield return Circle(Mathf.Clamp(Far, 5f, 7.5f), Rnd(.8f, 1.6f), .7f); Duck(false);
            yield return Claim(false, Mathf.Clamp(Far, 5f, 7.5f), 3f); if (!Turn || !SeesT) { Free(); yield return Rest(.4f); yield break; } yield return Tell("tell_pop"); yield return Do("do_pop", 1f, Ahead(10f, .95f)); Free(); yield return Still(Rnd(.7f, 1f)); if (Chance(.2f)) yield return Do("taunt");
        }
        void Duck(bool on) { Hold(PitMood.Safe, on); if (on) { Me.Act("duck", 1f, true); } else Me.Rest(); }
        IEnumerator Peep()
        {
            if (up || Me.Pos.y > home.y - .5f) { yield return Lift(false); yield return Still(Rnd(1f, 1.9f)); } /* whoever stands right beside the window is not seen: then it looks out all the same */ for (float near = 0f; T == null || !T.Standing || PitNav.Flat(T.Feet - home).magnitude > 9f || near < 3f && !Run.Floor.Clear(home + Vector3.up * .5f, T.Chest); near += .2f) yield return .2f;
            yield return Lift(true); yield return Rest(Rnd(.15f, .4f)); yield return Claim(false, 5f, 3f); if (Turn) { yield return Tell("tell_pop"); yield return Do("do_pop", 1f, Ahead(10f, .95f)); } Free(); yield return Still(Rnd(1.1f, 1.7f)); yield return Lift(false); yield return Still(Rnd(1f, 2f));
        }
        internal override void Frame(float dt) { stuffed -= dt; if (Run.Quiet || Me.Dead || stuffed <= 0f && !Me.Is(PitMood.Stunned) || (smoke += dt) < .12f) return; smoke = 0f; Fx.Burst(PitBit.Puff, Me.Rig.Point("slots"), 1, .3f, .22f, .9f, new Color(.25f, .22f, .22f, .8f), -1.6f, Vector3.up * .8f, 1f, 1.8f); }
    }

    /// <summary>KNIFE BLOCK: throws all five knives at once and then has none. The question: where is the gap in the fan? Then run at it: it is busy collecting them. A pan sends knives back.</summary>
    internal sealed class KnifeBlock : Cook
    {
        const float Wide = 58f, Wood = .5f, Bare = 1.3f; bool empty; int thrown; readonly List<Vector3> lost = new List<Vector3>();
        internal override float Shy { get { return 4.6f; } } internal override bool Worth { get { return base.Worth && (Me.Is(PitMood.Open | PitMood.Stunned)); } }
        internal override void Setup() { On("do_fan", "fire", Fan); On("do_stab", new PitBlow { Damage = 11f, Reach = 1.75f, Arc = 45f, Push = 3f, Pain = PitPain.Cut }); Me.Heft = 1.8f; ReelSeconds = 1.6f; Guts = PitBit.Confetti; GutsInk = new Color(.75f, .5f, .28f); GutsCount = 16; }
        internal void Lost(Vector3 at) { if (lost.Count < 5) lost.Add(at); }
        void Fan()
        {
            int fires = 0; foreach (var e in Me.Model.Clips[Me.Model.Clip("do_fan")].Events) if (e.Name == "fire") fires++; int n = fires >= 5 ? 1 : 5; Vector3 from = Me.Middle + Me.Front * .3f, to = Me.Aim - from; to.y = Mathf.Clamp(to.y, -.6f, .6f);
            for (int i = 0; i < n; i++) { int k = n == 1 ? thrown : i; Run.Shots.Fire(Dish.Knife, from, Quaternion.Euler(0, (k - 2) * Wide * .25f, 0) * to.normalized * Dish.Knife.Speed, Me, Me.Target); } thrown += n;
        }
        internal override void Began(string clip) { base.Began(clip); if (clip == "tell_fan") { thrown = 0; lost.Clear(); } if (clip == "collect") foreach (var s in Run.Shots.Live) if (s.By == Me && s.Stuck) Run.Shots.End(s, true); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Stunned, false); Hold(PitMood.Open, empty); if (empty) { yield return Pickup(); yield break; } if (Far < 2f) { yield return Claim(true, 2f, 1.2f); if (Turn && Far < 2.4f) yield return Strike("stab"); Free(); yield return Rest(Rnd(.5f, .9f)); yield break; } if (Far > 9f || !SeesT) { yield return Approach(6.5f, 4f); yield break; }
            yield return Circle(Mathf.Clamp(Far, 4.2f, 6.5f), Rnd(.7f, 1.5f), 1f); yield return Claim(false, Mathf.Clamp(Far, 4.2f, 6.5f), 3f); if (!Turn || !SeesT) { Free(); yield break; } yield return Tell("tell_fan"); yield return Do("do_fan", 1f, T != null ? T.Chest : Me.Aim); empty = true; Free();
        }
        bool bare; internal override void Frame(float dt) { bare = Me.Is(PitMood.Open); Wear(bare, "empty_"); }
        internal override void Fell(Vector3 push) { if (bare && Me.Model.Has("empty_die")) Me.Rig.Play("empty_die", 1f, true); }
        IEnumerator Pickup()
        {
            // It looks at its empty slots, cannot believe it, and runs for the knives.
            yield return Do(OrElse("empty_taunt", "taunt"), 1.4f); Vector3 to = Me.Pos; float best = 99f; foreach (var p in lost) { int n = Run.Floor.Nav.Nearest(p, 3f); if (n < 0) continue; var q = Run.Floor.Nav.Place(n); float d = PitNav.Flat(q - Me.Pos).magnitude; if (d < best && d > .8f) { best = d; to = q; } } Me.Act("empty_move", 1.2f, true); yield return WalkTo(to, .6f, 3f, 1.35f); Me.Rest(); yield return Do("collect"); yield return Still(.5f); empty = false; Hold(PitMood.Open, false); yield return Rest(Rnd(.3f, .7f));
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? Bare : pain == PitPain.Shot ? Wood : 1f; }
        static KnifeBlock() { var before = Dish.Knife.Landed; Dish.Knife.Landed = (r, s, b) => { before(r, s, b); var block = s.By == null ? null : s.By.Brain as KnifeBlock; if (block != null && !s.Friendly) block.Lost(s.At); }; }
    }
}
#endif
