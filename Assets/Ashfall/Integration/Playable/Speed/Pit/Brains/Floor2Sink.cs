#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>CALAMARI: one eye in a sink, its arms in the drains. The question: arms or eye? The eye only peeks to spit ink; cut three arms and it has to come up for air. Rooms with marks sink1.. and drain1.. tell it where it can be.</summary>
    internal sealed class Calamari : Cook
    {
        const float Deep = 1.9f; internal bool Dizzy; internal int Lost; int sink = -1; float next; Vector3 home;
        internal override string[] Brood { get { return new[] { "tentacle" }; } }
        internal override float Shy { get { return 4f; } } internal override bool Worth { get { return base.Worth; } }
        internal override void Setup() { home = Me.Pos; Drives = Rooted = true; On("do_ink", Dish.Ink, "mouth"); Stagger = .3f; ReelSeconds = 1.4f; Guts = PitBit.Drop; GutsInk = new Color(.3f, .15f, .45f); GutsCount = 30; }
        protected override IEnumerator Enter() { Hold(PitMood.Hidden, true); Me.Pos = home + Vector3.down * Deep; next = 1.2f; yield return Arms(); }
        /// <summary>Keeps its arms out: four for one visitor, five for more, each at a drain near somebody.</summary>
        IEnumerator Arms() { int most = Run.Bodies.Count > 1 ? 5 : 4; while (Mates("tentacle") < most && Run.Alive < 14) { var at = Drain(Run, Me.Room, T, Me.Pos); Run.Spawn("tentacle", at, Rnd(0f, 360f), 0, Me.Room); yield return Rnd(.4f, .9f); } }
        internal static Vector3 Drain(PitRun run, int room, PitBody b, Vector3 fallback)
        {
            int n = room >= 0 ? run.Floor.Marks(room, "drain") : 0; Vector3 best = fallback; float least = 99f, yaw; var near = b != null ? b.Feet + Vector3.ClampMagnitude(PitNav.Flat(b.Velocity), 4f) * run.Level.Lead : fallback; /* where he is going: an arm takes a second to come up */ for (int i = 0; i < (n > 0 ? n : 8); i++) { Vector3 p; if (n > 0) run.Floor.Mark(room, "drain" + (i + 1), out p, out yaw); else { int k = run.Floor.Nav.Nearest(near + Quaternion.Euler(0, i * 45f + 20f, 0) * Vector3.forward * 2.3f, 1f); if (k < 0) continue; p = run.Floor.Nav.Place(k); } bool taken = false; foreach (var f in run.Foes) if (!f.Dead && f.Kind == "tentacle" && PitNav.Flat(f.Pos - p).magnitude < 1.4f) taken = true; float d = PitNav.Flat(p - near).magnitude; d = Mathf.Abs(d - 1.9f); if (!taken && d < least) { least = d; best = p; } } return best;
        }
        /// <summary>To another sink; to the one nearest to its prey when it comes up to see who did that.</summary>
        void Move(bool close = false)
        {
            int n = Me.Room >= 0 ? Run.Floor.Marks(Me.Room, "sink") : 0; if (n < 1) return; float yaw; int k = Pick(n); if (k == sink) k = (k + 1) % n; if (close && T != null) { float least = 1e9f; for (int i = 0; i < n; i++) { Vector3 p; if (!Run.Floor.Mark(Me.Room, "sink" + (i + 1), out p, out yaw)) continue; float d = PitNav.Flat(p - T.Feet).sqrMagnitude; if (d < least) { least = d; k = i; } } } sink = k; Run.Floor.Mark(Me.Room, "sink" + (k + 1), out home, out yaw); Me.Pos = home + Vector3.down * Deep; Me.FaceNow(yaw);
        }
        IEnumerator Lift(bool on, float seconds) { float a = Me.Pos.y, b = home.y - (on ? 0f : Deep); if (on) Hold(PitMood.Hidden, false); for (float t = 0f; t < seconds; t += Dt) { Me.Pos = new Vector3(home.x, Mathf.Lerp(a, b, t / seconds), home.z); if (T != null) Me.Face(T.Feet); yield return null; } Me.Pos = new Vector3(home.x, b, home.z); if (!on) Hold(PitMood.Hidden, true); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Stunned, false); if (!Me.Is(PitMood.Hidden)) { Me.Rest(); yield return Lift(false, .4f); } if (Lost >= 3) { Lost = 0; Move(true); Me.Act("peek", 1f, true); yield return Lift(true, .5f); Me.Act("look", 1f, true); Dizzy = true; Hold(PitMood.Open | PitMood.Stunned, true); yield return Still(7.5f); Hold(PitMood.Open | PitMood.Stunned, false); Dizzy = false; Me.Rest(); yield return Lift(false, .5f); yield return Arms(); yield break; }
            for (float t = 0f; t < next && Lost < 3; t += Dt) yield return null; next = Rnd(.9f, 1.6f) * Mathf.Max(.8f, Run.Level.Tell); if (Lost >= 3) yield break; Move(); Me.Act("peek", 1f, true); yield return Lift(true, .4f); Me.Rest(); int spits = (Me.Share < .6f ? 4 : 3) - (Run.Level.Ranged < 2 ? 1 : 0); for (int i = 0; i < spits; i++) { yield return Tell("tell_ink"); yield return Do("do_ink", 1f, Ahead(11f, i % 2 == 0 ? 1f : .3f)); }
            Me.Act("look", 1f, true); Hold(PitMood.Open, true); yield return Rest(.9f); Hold(PitMood.Open, false); Me.Rest(); yield return Lift(false, .35f); if (Mates("tentacle") == 0) yield return Arms();
        }
        internal override void Died(int by) { foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "tentacle") f.Wound(9999f, f.Middle, Vector3.zero, PitPain.Fall, by, 0f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Stunned) ? 1.3f : Me.Is(PitMood.Open) ? .9f : .3f; }
    }

    /// <summary>TENTACLE: bubbles, then an arm out of the drain. It slaps along a line or takes hold. Blades take it off. If nobody is in reach it tries another drain.</summary>
    internal sealed class Tentacle : Cook
    {
        const float Blade = 1.7f, Lead_ = .7f, Reach = 3.1f; float idle; float bubble; bool gripped;
        internal override float Shy { get { return 3.7f; } }
        internal override void Setup()
        {
            Rooted = Drives = true; Me.TurnRate = 170f; Stagger = 1.2f; ReelSeconds = .9f; Guts = PitBit.Drop; GutsInk = new Color(.75f, .3f, .5f); GutsCount = 14; On("do_slap", new PitBlow { Damage = 14f, Reach = Reach, Arc = 19f, High = .8f, Push = 5f, Sound = "tentacle_do_slap" }); On("do_slap", "strike", () => { Run.Shake(Me.Pos, .3f); if (!Run.Quiet) Fx.Dust(Me.Pos + Me.Front * 2.2f, .7f, new Color(.7f, .8f, 1f, .7f)); });
            On("do_grab", new PitBlow { Damage = 4f, Reach = 2.4f, Arc = 32f, Push = 0f, Stoppable = false, Then = b => { Run.Grab(b, new PitGrip { By = Me, Point = "t9", Strength = 55f, Pull = 3f, Near = 1.2f, Damage = 3f, Every = .8f, Most = 5f }); if (b.Grip != null && b.Grip.By == Me) Send(WordOn, b); } });
        }
        internal override void Began(string clip) { base.Began(clip); if (Run.Quiet) return; if (clip == "tell_slap") Fx.Lane(Me.Pos, Mathf.Atan2(Me.Aim.x - Me.Pos.x, Me.Aim.z - Me.Pos.z) * Mathf.Rad2Deg, 1f, Reach, .8f, new Color(1f, .25f, .5f)); if (clip == "rise") Fx.Burst(PitBit.Drop, Me.Pos + Vector3.up * .3f, 14, 4f, .12f, .7f, new Color(.6f, .9f, 1f), 8f, Vector3.up * 3f); }
        /// <summary>While the eye sees stars, no arm knows what to do.</summary>
        bool Eye { get { foreach (var f in Run.Foes) if (!f.Dead) { var c = f.Brain as Calamari; if (c != null) return c.Dizzy; } return false; } }
        protected override IEnumerator Enter() { yield return Rise(); }
        IEnumerator Rise() { Hold(PitMood.Hidden, true); Me.Act("sway", 1f, true); yield return Still(Lead_ + .2f); Hold(PitMood.Hidden, false); if (T != null) Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); yield return Do("rise"); idle = 0f; }
        internal override void Heard(int word, PitBody from) { if (word == WordOn) { gripped = true; Me.Rethink(Squeeze()); } else if (word == PitRun.WordGripBroken && gripped) { gripped = false; Me.Rethink(Dazed(null, 1.4f)); } }
        IEnumerator Squeeze() { Me.Act("sway", 1.6f, true); for (float t = 0f; t < 5.2f && (t < .4f || Holds); t += Dt) yield return null; gripped = false; Me.Rest(); yield return Still(.9f); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Stunned, false); gripped = false; if (Eye) { Me.Rest(); for (float t = 0f; t < .4f; t += Dt) { Me.Pos += Vector3.down * (Me.Tall * 2.2f * Dt); yield return null; } Hold(PitMood.Hidden, true); while (Eye) yield return null; Me.Pos = Calamari.Drain(Run, Me.Room, T, Me.Pos); yield return Rise(); yield break; }
            Me.Act("sway", 1f, true); if (Far > Reach + .3f) { idle += .3f; yield return Rest(.3f); if (idle > (Run.Level.Melee > 1 ? .55f : 1.3f)) { Me.Rest(); for (float t = 0f; t < .45f; t += Dt) { Me.Pos += Vector3.down * (Me.Tall * 2f * Dt); yield return null; } Hold(PitMood.Hidden, true); Me.Pos = Calamari.Drain(Run, Me.Room, T, Me.Pos); yield return Rise(); } yield break; }
            idle = 0f; yield return Rest(Rnd(.05f, .3f)); bool took = false; for (float t = 0f; t < 2f && !took; t += Dt) { took = Run.Tokens.Take(Me, Me.Target, true); if (T != null) Me.Face(T.Feet); yield return null; } if (!took || Far > Reach + .3f) { Free(); yield break; }
            if (Far > 2.2f || Chance(.62f)) yield return Strike("slap"); else yield return Strike("grab", false); Free(); yield return Still(Rnd(.4f, .8f));
        }
        internal override void Died(int by) { foreach (var f in Run.Foes) { var c = f.Dead ? null : f.Brain as Calamari; if (c != null && by >= 0) c.Lost++; } }
        internal override void Fell(Vector3 push) { if (Me.Model.Has("cutoff")) Me.Rig.Play("cutoff", 1f, true); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Cut ? Blade : pain == PitPain.Shot ? .85f : pain == PitPain.Fire ? 1.3f : .7f; }
        internal override void Frame(float dt) { if (Run.Quiet || Me.Dead || !Me.Is(PitMood.Hidden) || Me.Rig.Action != "sway" || (bubble += dt) < .07f) return; bubble = 0f; var s = Fx.Sphere() * .3f; s.y = .05f; Fx.Burst(PitBit.Drop, Me.Pos + s, 1, .8f, .1f, .4f, new Color(.7f, .95f, 1f), 3f, Vector3.up * 1.6f); }
    }
}
#endif
