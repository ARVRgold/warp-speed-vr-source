#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>
    /// THE SHIELD (0.5.0, floor 8): strapped to the arm without the gun, beside whatever the hands hold. It always faces away from you. Held in the way it stops things;
    /// pushed forward it sends back whatever meets it in the next half second, and clangs a note. Three pushes in a row are a riff that stuns everybody near.
    /// </summary>
    internal sealed class Shield : PitTool
    {
        internal const float Window = .5f, Round = .4f; float pushed = 9f, since = 9f, riffed = -9f, moved, hot, aside, hits = -9f; bool low = true; int notes; Vector3 face, way = Vector3.forward; readonly System.Collections.Generic.Dictionary<PitFoe, float> met = new System.Collections.Generic.Dictionary<PitFoe, float>();
        internal override string Label { get { return "SHIELD"; } } internal int Pushes, Sent, Riffs, Stopped; /// <summary>In the half second after a push.</summary>
        internal bool Pushing { get { return pushed < Window; } } internal int Notes { get { return notes; } } internal Vector3 Face { get { return face; } } internal Vector3 Way { get { return way; } }
        /// <summary>The arm it sits on: the one without the gun; with a bow, the arm that holds the bow.</summary>
        internal int On { get { var bow = Bag.Tool as Bow; return bow != null ? bow.BowHand : 1 - Me.Main; } }
        /// <summary>That hand has other work: the shield hangs on the outside of the arm, out of the way.</summary>
        bool Busy(PitHand h) { var t = Bag.Tool; if (t is Bow) return true; if (t != null && t.BothHands) return true; if (t is Axe || t is AxeOfAxes || t is Shirtgun) return h.Grip > .5f && Vector3.Distance(h.At, H.At) < .6f; var held = Bag.Held; return held != null && (held.What == "gun:uzis" || held.What == "gun:matadors"); }
        protected override void Use(float dt)
        {
            var h = Me.Hands[On]; pushed += dt; since += dt; bool busy = Busy(h), pulls = Bag.Tool is Bow b && b.Using; aside = Mathf.MoveTowards(aside, busy && !Pushing ? 1f : 0f, dt * 9f); var heart = Me.Head + Vector3.down * .32f; var off = h.At - heart; off.y *= .5f; var ahead = PitNav.Flat(Me.Look).normalized; if (ahead.sqrMagnitude < .5f) ahead = way; var front = (off.normalized * .65f + ahead * .5f + Vector3.up * .08f).normalized; float side = On == 0 ? -1f : 1f; var right = Vector3.Cross(Vector3.up, ahead);
            var goal = Vector3.Slerp(front, (right * side + ahead * .25f).normalized, aside); way = Vector3.Slerp(way, goal, 1f - Mathf.Exp(-22f * dt)).normalized; var up = Vector3.ProjectOnPlane(Vector3.Slerp(Vector3.up, h.Up, .35f), way).normalized; if (up.sqrMagnitude < .5f) up = Vector3.up; var at = h.At + way * .05f - h.Forward * (.05f + .13f * aside); face = at + way * .1f;
            float speed = Vector3.Dot(h.V, front), least = busy ? 1.9f : 1.15f; if (speed < .45f) { low = true; moved = 0f; } else moved += speed * dt; if (low && !pulls && h.Tracked && speed > least && moved > .035f && since > .22f && Me.Standing) Push(front); if (since > 1.9f && notes > 0 && notes < 3) notes = 0;
            if (Rig == null) { if (Pushing) Bump(front); return; } Rig.Root.SetPositionAndRotation(at, Quaternion.LookRotation(way, up)); Rig.Light = Color.Lerp(Run.Floor.LightAt(at), Color.white, .25f); Rig.SetBase(notes == 2 ? "hot" : "idle"); if (Pushing) Bump(front);
        }
        protected override void Seat() { Stick(Rig, On); }
        void Push(Vector3 front)
        {
            low = false; pushed = 0f; Pushes++; notes = since < 1.9f ? notes + 1 : 1; since = 0f; met.Clear(); Rig?.Play("clang", 1f, false, 0f, .03f); Run.Sound.Play("shield_" + Mathf.Min(3, notes), face, 1f); PitSelf.Buzz(On, .9f, .07f); if (!Run.Quiet) { Run.Fx.Pop(PitBit.Ring, face + front * .15f, .3f, 1.25f, .28f, notes >= 3 ? new Color(1f, .3f, .7f) : new Color(.35f, .95f, 1f)); Run.Fx.Burst(PitBit.Note, face + front * .2f, 1 + notes, 1.6f, .15f, .7f, Color.HSVToRGB(.5f + notes * .14f, .7f, 1f), -.8f, front * 2f); }
            Run.Script?.Request("push", notes, face, "", Me); if (notes < 3) return; notes = 0; if (Run.Clock - riffed < 5f) return; riffed = Run.Clock; Riffs++; Riff();
        }
        void Riff()
        {
            Run.Sound.Play("shield_riff", face, 1f); PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); if (!Run.Quiet) { Run.Fx.Flat(PitBit.Ring, Run.OnFloor(Me.Feet), 1f, 12f, .5f, new Color(1f, .3f, .7f)); Run.Fx.Flat(PitBit.Ring, Run.OnFloor(Me.Feet), .5f, 9f, .7f, new Color(.35f, .95f, 1f)); Run.Fx.Burst(PitBit.Note, face, 10, 4f, .22f, 1f, new Color(1f, .85f, .2f), -.6f); }
            for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (f.Targetable && Mathf.Max(0f, f.Gap(Me.Chest, Me.Chest)) < 5.5f) Run.Strike(f, -1, 16f, f.Middle, (f.Middle - Me.Chest).normalized, Me, 5f, PitPain.Shock, f.Model.Size < 2.6f ? 9f : 1f); }
        }
        /// <summary>Whoever stands right before a pushed shield gets it on the nose.</summary>
        void Bump(Vector3 front) { if (pushed > .22f) return; for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (!f.Targetable || met.ContainsKey(f) || f.Gap(face, face + front * .35f) > .34f) continue; Vector3 at; int shape = f.ShapeOnWay(face, f.Middle, .3f, out at); if (f.KindOf(shape) == PitHitKind.Armor && !f.Is(PitMood.Safe)) shape = -1; met[f] = 1f; f.Told(PitRun.WordPushed, Me); if (!f.Targetable) continue; Run.Strike(f, shape, 26f, at, front, Me, 8f, PitPain.Bash, .8f); PitSelf.Buzz(On, 1f, .1f); } }
        internal override PitGuard Guard(Vector3 at, Vector3 fly, float size, float damage, out Vector3 back)
        {
            back = -fly; var d = fly.normalized; if (!Me.Standing || Vector3.Dot(face - Me.Chest, -d) < .04f || Vector3.Dot(way, -d) < (Pushing ? -.1f : .45f)) return PitGuard.None; if (Vector3.ProjectOnPlane(at - face, d).magnitude > Round + size + (Pushing ? .3f : 0f)) return PitGuard.None; float gap = Vector3.Dot(face - at, d); if (gap > .9f || gap < -.45f) return PitGuard.None;
            Rig?.Play("clang", 1.4f, false, 0f, .03f); PitSelf.Buzz(On, 1f, .1f); if (Run.Clock - hits > .1f) { hits = Run.Clock; Run.Sound.Play(Pushing ? "shield_send" : "shield_stop", face, 1f); } if (!Pushing) { Stopped++; return PitGuard.Block; } Sent++; back = Homeward(Run, at, fly, 1.7f); if (!Run.Quiet) Run.Fx.Pop(PitBit.Star, at, .2f, 1.1f, .22f, new Color(1f, .9f, .3f)); return PitGuard.Bat;
        }
        internal override void Show(bool on) { base.Show(on); pushed = since = 9f; notes = 0; }
        /// <summary>A friend's shield: only that they have one goes over the line; it sits where their other arm must be.</summary>
        internal static void Friend(PitMirror m, ref PitRig rig, bool on, float push, float dt)
        {
            if (!on) { rig?.Dispose(); rig = null; return; } if (rig == null) { var model = m.Run.Prop("shield"); if (model == null) return; rig = new PitRig(model, m.Run.Stage, "Friend's shield"); } var turn = Quaternion.Euler(0, m.NetYaw, 0); var right = turn * Vector3.right; float side = m.Held.Length > 0 && Vector3.Dot(m.NetTool - m.Feet, right) < -.05f && m.Held != "bow" ? 1f : -1f; float k = push < .35f ? Mathf.Sin(push / .35f * Mathf.PI) : 0f; var at = m.Feet + Vector3.up * (m.Head.y - m.Feet.y - .42f) + right * (.3f * side) + turn * Vector3.forward * (.3f + .3f * k); rig.Root.SetPositionAndRotation(at, turn * Quaternion.Euler(0, 24f * side * (1f - k), 0)); rig.Light = m.Run.Floor.LightAt(at); rig.Step(dt);
        }
    }

    /// <summary>
    /// THE AXE OF AXES (0.5.0, floor 8): a guitar that is an ax that is a guitar. By the neck in one hand, better in both; the edge leads where the knuckles point. The trigger strums: a wave runs forward and takes everybody along.
    /// </summary>
    internal sealed class AxeOfAxes : PitTool
    {
        const float Rest_ = 1.15f; float rung = -9f, ready, tip; Vector3 was; bool had; readonly Swish air = new Swish(); /// <summary>From the great chord on it has its low half back (every machine).</summary>
        internal static bool Loud; internal int Chords; internal override string Label { get { return "AXE OF AXES"; } } internal override string Detail { get { return ready > 0f ? "TUNING" : "TRIGGER: CHORD"; } }
        bool Two { get { return Other.Grip > .5f && Vector3.Distance(Other.At, At(0, -.3f, 0)) < .42f; } }
        protected override void Use(float dt)
        {
            ready -= dt; bool two = Two; var along = H.Up; var lead = H.Forward; if (two) { var a = (H.At - Other.At).normalized; if (Vector3.Dot(a, H.Up) > .4f) { along = a; if (Vector3.Dot(H.Forward, Other.Forward) > .2f) lead += Other.Forward * .6f; } } lead = Vector3.ProjectOnPlane(lead, along); if (Rig != null) Rig.Root.rotation = (lead.sqrMagnitude > .01f ? Quaternion.LookRotation(lead, along) : H.Turn) * Quaternion.Euler(0, Hand == 1 ? 90f : -90f, 0);
            Vector3 lowEnd = H.At + along * .3f, high = H.At + along * .86f; float s = had ? (high - was).magnitude / Mathf.Max(.001f, dt) : 0f; tip = Mathf.Lerp(tip, s, .6f); had = true; float strong = two ? 1f : .68f; air.Step(Run, Me, high, dt, Clock, "axe_swing", "axe_swing_hard", 4.5f, 13f);
            int n = Sweep(lowEnd, high, .2f, 2.6f, v => Grade(v, 2.6f, 10f, 70f, 175f) * strong, 8f, .4f, PitPain.Cut, 1f); if (n > 0) { Rig?.Play("slam", 1f, false, 0f, .02f); Run.Sound.Play("axe_hit", high, Mathf.Lerp(.55f, 1f, Mathf.InverseLerp(3f, 9f, tip))); if (Clock - rung > .9f && tip > 5.5f) { rung = Clock; Run.Sound.Play(Loud ? "axeofaxes_loud" : "axeofaxes_thin", high, .7f); } } was = high;
            if (H.TriggerDown) { if (ready > 0f) Run.Sound.Play("dry", H.At, .4f); else Strum(two); } if (Rig != null) Rig.SetBase(Loud ? "loud" : "idle");
        }
        protected override void Seat() { Stick(Rig, Hand, Two); }
        void Strum(bool two)
        {
            ready = Rest_; rung = Clock; Chords++; var way = Vector3.Slerp(Me.Look, H.Forward, .35f).normalized; var from = H.At + H.Up * .35f; Rig?.Play("chord", 1f, false, 0f, .03f); Run.Sound.Play(Loud ? "axeofaxes_loud" : "axeofaxes_thin", from, 1f); PitSelf.Buzz(0, 1f, .2f); PitSelf.Buzz(1, 1f, .2f); float reach = Loud ? 13f : 8.5f; Wave(Run, from, way, reach);
            for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (!f.Targetable) continue; var to = f.Middle - from; float far = Mathf.Max(0f, to.magnitude - f.Radius); if (far > reach || Vector3.Angle(way, to) - Mathf.Atan2(f.Radius, Mathf.Max(.3f, to.magnitude)) * Mathf.Rad2Deg > (far < 2.5f ? 60f : 34f) || !Run.Floor.Clear(from, f.Middle)) continue; Vector3 at; int shape = f.ShapeOnWay(from, f.Middle, .3f, out at); if (f.KindOf(shape) == PitHitKind.Armor && !f.Is(PitMood.Safe)) shape = -1; Run.Strike(f, shape, (Loud ? 95f : 58f) * (two ? 1.15f : 1f) * Mathf.Lerp(1f, .6f, far / reach), at, to.normalized + Vector3.up * .3f, Me, 9f, PitPain.Shock, .9f); }
            foreach (var s in Run.Shots.Live) if (!s.Friendly && !s.Gone && !s.Stuck && s.Kind.Stoppable && Vector3.Distance(s.At, from) < 4.5f && Vector3.Angle(way, s.At - from) < 45f) { Run.Shots.Return(s, Me, Homeward(Run, s.At, s.V, 1.4f), 1.5f); }
        }
        internal static void Wave(PitRun run, Vector3 from, Vector3 way, float reach) { if (run.Quiet) return; for (int i = 0; i < 4; i++) run.Fx.Burst(PitBit.Ring, from + way * (.4f + i * .3f), 1, 0f, .5f + .3f * i, .42f + .05f * i, i % 2 == 0 ? new Color(1f, .3f, .7f, .9f) : new Color(1f, .85f, .2f, .9f), 0f, way * reach * 2.2f, 0f, 3.4f); run.Fx.Burst(PitBit.Note, from + way * .5f, 9, 2.2f, .2f, .8f, new Color(1f, .85f, .2f), -.4f, way * reach * 1.3f); }
        internal override void Show(bool on) { base.Show(on); had = false; tip = 0f; air.Forget(); }
    }
}
#endif
