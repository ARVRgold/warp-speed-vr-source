#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What belongs to the bow besides the bow (0.5.0, floor 8): flames an arrow lights at, hooks for a rope arrow, the lines between them that one slides along, and the arrows that stay in whoever they hit.</summary>
    internal sealed class PitArchery
    {
        internal sealed class Hook { internal Vector3 At, From; internal int Index; internal bool Done; }
        internal sealed class Line { internal Vector3 A, B; internal float Age; internal Vector3 Way { get { return (B - A).normalized; } } internal float Long { get { return Vector3.Distance(A, B); } } }
        sealed class Pin { public PitRig Rig; public PitFoe Foe; public int Bone; public Matrix4x4 On; public float Age; }
        readonly PitRun run; readonly List<Pin> pins = new List<Pin>(); internal readonly List<Vector3> Flames = new List<Vector3>(); internal readonly List<Hook> Hooks = new List<Hook>(); internal readonly List<Line> Lines = new List<Line>(); /// <summary>Host: a rope arrow has met a hook (the script makes the line for everybody with the word "zip").</summary>
        internal Action<Hook> Hooked; internal int Shot, Met, Slid; internal PitArchery(PitRun run) { this.run = run; }

        internal void Clear() { Flames.Clear(); Hooks.Clear(); Lines.Clear(); foreach (var p in pins) p.Rig.Dispose(); pins.Clear(); slide = null; Shut(); foreach (var b in run.Bodies) { var you = b as PitSelf; if (you != null) you.Ride = null; } }
        internal Line Span(Vector3 a, Vector3 b) { var l = new Line { A = a, B = b }; Lines.Add(l); if (!run.Quiet) { run.Sound.Play("rope_tight", b, 1f); run.Fx.Pop(PitBit.Star, b, .2f, 1.2f, .3f, new Color(1f, .9f, .3f)); } return l; }

        // ---------------------------------------------------------------- the eye of the bow

        /// <summary>What an arrow this way is meant for: a foe (a soft spot on it, if that is where the arrow points), or a hook. Strong help: nobody here is an archer.</summary>
        internal bool Seek(Vector3 from, Vector3 way, object last, out object what, out Vector3 at, out Vector3 speed)
        {
            what = null; at = speed = Vector3.zero; float best = float.PositiveInfinity;
            foreach (var f in run.Foes)
            {
                if (!f.Targetable) continue; var to = f.Middle - from; float far = to.magnitude; if (far > 75f || far < .3f) continue; float round = Mathf.Atan2(Mathf.Max(f.Radius, f.Tall * .32f), far) * Mathf.Rad2Deg, off = Mathf.Max(0f, Vector3.Angle(way, to) - round), most = far < 5f ? 17f : 12f; if (off > most) continue;
                float cost = off + far * .1f - (ReferenceEquals(f, last) ? 3f : 0f) + (f.Brain.Worth ? 0f : 4f); if (cost >= best || !run.Floor.Clear(from, f.Middle)) continue; best = cost; what = f; at = Spot(f, from, way, off <= 0f); speed = f.Vel;
            }
            foreach (var h in Hooks) { if (h.Done) continue; var to = h.At - from; float off = Mathf.Max(0f, Vector3.Angle(way, to) - Mathf.Atan2(.6f, to.magnitude) * Mathf.Rad2Deg), cost = off + to.magnitude * .05f - (ReferenceEquals(h, last) ? 3f : 0f); if (off > 14f || cost >= best) continue; best = cost; what = h; at = h.At; speed = Vector3.zero; }
            return what != null;
        }
        /// <summary>The weak spot if the arrow points near it; else the very place it points at; else the middle.</summary>
        static Vector3 Spot(PitFoe f, Vector3 from, Vector3 way, bool on)
        {
            Vector3 best = f.Middle; float least = 7f; for (int i = 0; i < f.Model.Hits.Length; i++) { var c = f.ShapeCollider(i); if (c == null || !c.enabled || f.KindOf(i) != PitHitKind.Weak && f.KindOf(i) != PitHitKind.Soft) continue; var at = c.bounds.center; float off = Vector3.Angle(way, at - from) - Mathf.Atan2(c.bounds.extents.magnitude * .6f, Vector3.Distance(at, from)) * Mathf.Rad2Deg; if (off < least) { least = off; best = at; } }
            if (least < 7f || !on) return best; Vector3 met; f.ShapeOnWay(from, from + way * (Vector3.Distance(from, f.Middle) + f.Radius), .1f, out met); return met;
        }

        // ---------------------------------------------------------------- arrows that stay

        internal void Stay(PitShot s)
        {
            if (run.Quiet) return; PitFoe f = null; float least = .6f; foreach (var o in run.Foes) { if (o.Dead) continue; float gap = o.Gap(s.At, s.At); if (gap < least) { least = gap; f = o; } } if (f == null) return; var model = run.Prop(s.Kind.Prop); if (model == null) return; int bone = 0; float near = float.PositiveInfinity; for (int i = 0; i < f.Model.Bones.Length; i++) { float d = ((Vector3)f.Rig.BoneMatrix(i).GetColumn(3) - s.At).sqrMagnitude; if (d < near) { near = d; bone = i; } }
            Pin p; if (pins.Count >= 14) { p = pins[0]; pins.RemoveAt(0); p.Rig.Dispose(); } p = new Pin { Rig = new PitRig(model, run.Stage, "Arrow in " + f.Kind), Foe = f, Bone = bone }; var way = s.V.sqrMagnitude > .1f ? s.V.normalized : Vector3.forward; p.On = f.Rig.BoneMatrix(bone).inverse * Matrix4x4.TRS(s.At - way * .24f, Quaternion.LookRotation(way), Vector3.one); pins.Add(p); Place(p, 0f);
        }
        void Place(Pin p, float dt) { var m = p.Foe.Rig.BoneMatrix(p.Bone) * p.On; float wobble = Mathf.Exp(-9f * p.Age) * Mathf.Sin(p.Age * 70f) * 7f; p.Rig.Root.SetPositionAndRotation(m.GetColumn(3), m.rotation * Quaternion.Euler(wobble, 0f, 0f)); p.Rig.Light = p.Foe.Rig.Light; if (p.Rig.Root.gameObject.activeSelf == p.Foe.Is(PitMood.Hidden)) p.Rig.Root.gameObject.SetActive(!p.Foe.Is(PitMood.Hidden)); p.Rig.Step(dt); }

        // ---------------------------------------------------------------- lines to slide along

        Line slide; float along, pace; int by = -1; internal bool Slides { get { return slide != null; } }
        internal void Step(float dt)
        {
            for (int i = pins.Count - 1; i >= 0; i--) { var p = pins[i]; p.Age += dt; if (p.Foe.Dead && p.Foe.DeadFor > .25f || !run.Foes.Contains(p.Foe) || p.Age > 25f) { p.Rig.Dispose(); pins.RemoveAt(i); } else Place(p, dt); }
            foreach (var s in run.Shots.Live) { if (s.Gone || s.Kind != Tools.Bow.Rope) continue; foreach (var h in Hooks) if (!h.Done && (s.At - h.At).sqrMagnitude < .6f * .6f) { run.Shots.End(s, true); if (run.Host) { h.Done = true; Hooked?.Invoke(h); } break; } }
            foreach (var l in Lines) l.Age += dt; foreach (var b in run.Bodies) { var you = b as PitSelf; if (you != null) Slide(you, dt); }
        }
        /// <summary>Close a hand near a line and it takes you along; the speed comes softly and goes softly. Letting go only counts where there is a floor below, so nobody falls out of a tree by accident.</summary>
        void Slide(PitSelf you, float dt)
        {
            if (slide == null)
            {
                if (!you.Standing || you.Grip != null || Lines.Count == 0) return; foreach (var l in Lines) for (int i = 0; i < 2; i++) { var h = you.Hands[i]; if (!h.Tracked || h.Grip < .6f || l.Age < .3f) continue; float t = Mathf.Clamp(Vector3.Dot(h.At - l.A, l.Way), 0f, l.Long); if (t > l.Long * .6f || (l.A + l.Way * t - h.At).magnitude > .75f) continue; slide = l; along = t; pace = 0f; by = i; Slid++; Open(l); if (!run.Quiet) { run.Sound.Play("zip_on", h.At, 1f); PitSelf.Buzz(i, 1f, .1f); } you.Ride = Along; return; } return;
            }
            pace = Mathf.MoveTowards(pace, Mathf.Clamp(Mathf.Sqrt(2f * 5f * Mathf.Max(.05f, slide.Long - along - .5f)), .8f, 8.5f), 6f * dt); along += pace * dt; var hand = you.Hands[by]; if (!run.Quiet) { if ((whirr -= dt) < 0f) { whirr = .5f; run.Sound.Play("zip_run", hand.At, Mathf.Clamp01(pace / 8f)); } PitSelf.Buzz(by, .12f + pace * .03f, .03f); }
            if (along >= slide.Long - .6f || you.Down) { slide = null; Shut(); you.Ride = null; if (!run.Quiet) run.Sound.Play("zip_off", hand.At, 1f); }
        }
        readonly List<Collider> opened = new List<Collider>(); /// <summary>Round every deck stand walls nobody sees, so that nobody steps off by accident. On the line one goes through them.</summary>
        void Open(Line l) { Shut(); foreach (var c in Physics.OverlapCapsule(l.A + Vector3.down * .8f, l.B + Vector3.down * .8f, 1.4f, 1 << World.R23PlayableMap.PlayerOnlyLayer, QueryTriggerInteraction.Ignore)) if (c.enabled) { c.enabled = false; opened.Add(c); } }
        void Shut() { foreach (var c in opened) if (c != null) c.enabled = true; opened.Clear(); }
        float whirr; /// <summary>The body hangs under the line by the hand: up to it softly, then along with it.</summary>
        Vector3 Along(PitSelf you) { var at = slide.A + slide.Way * along + Vector3.down * .16f; var off = Vector3.ClampMagnitude(at - (you.Head + Vector3.up * .38f), .6f); return slide.Way * pace + off * 5f; }

        internal void Draw(PitFx fx)
        {
            foreach (var l in Lines) { var ink = new Color32(255, 214, 92, 255); int n = Mathf.Clamp((int)(l.Long / 2f), 2, 12); float grown = Mathf.Clamp01(l.Age * 3f); var p = l.A; for (int i = 1; i <= n; i++) { float t = i / (float)n * grown; var q = Vector3.Lerp(l.A, l.B, t) + Vector3.down * (Mathf.Sin(t * Mathf.PI) * l.Long * .012f); fx.Cord(p, q, .022f, ink, run.Eye); p = q; } }
            foreach (var h in Hooks) if (!h.Done && (h.At - run.Eye).sqrMagnitude < 60f * 60f) { float r = .55f + .08f * Mathf.Sin(run.Clock * 5f); Round(fx, h.At, r, PitBit.Ring, new Color(1f, .82f, .2f, .9f)); }
        }
        internal void Round(PitFx fx, Vector3 at, float r, PitBit cell, Color ink) { Vector3 x = run.Gaze * Vector3.right * r, y = run.Gaze * Vector3.up * r; fx.Quad(at - x - y, at - x + y, at + x + y, at + x - y, cell, ink); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>
    /// THE BOW: it lies in the hand that holds no gun, the other hand closes anywhere near the string and pulls. Every five centimeters are a click in both hands, a full draw is a knock.
    /// Arrows never run out. Held into a flame the next five burn; pointed at a hook the arrow takes a rope along. Closing the string hand on the grip itself changes hands.
    /// </summary>
    internal sealed class Bow : PitTool
    {
        internal const float Long = .45f, Full = .36f, Least = .07f; const float Rise = .085f, Rested = .175f, Half = .38f; /* the arrow lies this high over the fist; the string rests that far behind it; half an arrow */
        internal static readonly PitShotKind Plain = Arrow("arrow", new Color(1f, .9f, .4f), PitPain.Cut, 90f), Fire = Arrow("arrow_fire", new Color(1f, .5f, .1f), PitPain.Fire, 100f), Rope = Arrow("arrow_rope", new Color(1f, .82f, .3f), PitPain.Cut, 60f);
        static PitShotKind Arrow(string id, Color ink, PitPain pain, float damage) { return new PitShotKind(id) { Speed = 32f, Fall = 4f, Damage = damage, Push = 3f, Radius = .13f, Sticks = true, Life = 6f, Spin = 0f, Tumble = false, Ink = ink, Pain = pain, Sound = "bow_hit", Landed = (run, s, b) => run.Archery.Stay(s) }; }
        static int swapped = -1; int hold = -1; bool pulls, byGrip, full; float pull, ready, warm, clicked; int lit; Vector3 aim = Vector3.forward, tip; object goal; Vector3 goalAt, goalSpeed; readonly PitRig[] heads = new PitRig[3]; static int shown;
        internal override bool BothHands { get { return true; } } internal override string Label { get { return "BOW"; } } internal override string Detail { get { return lit > 0 ? "FIRE " + lit : pulls ? pull >= Full ? "LET GO" : "PULL" : "PULL THE STRING"; } } internal override bool Using { get { return pulls; } } internal float Pulled { get { return pull; } } internal object Goal { get { return pulls ? goal : null; } } internal int Lit { get { return lit; } set { lit = value; } }
        /// <summary>The hand that holds the bow, and the one that pulls.</summary>
        internal int BowHand { get { return hold; } } PitHand B { get { return Me.Hands[hold]; } } PitHand S { get { return Me.Hands[1 - hold]; } }
        protected override void Ready() { hold = swapped >= 0 ? swapped : 1 - Me.Main; if (Run.Quiet) return; string[] ids = { "arrow", "arrow_fire", "arrow_rope" }; for (int i = 0; i < 3; i++) { var m = Run.Prop(ids[i]); if (m != null) { heads[i] = new PitRig(m, Run.Stage, "Nocked " + ids[i]); heads[i].Root.gameObject.SetActive(false); } } }

        protected override void Use(float dt)
        {
            ready -= dt; if (!pulls) settle -= dt; var b = B; var s = S; Vector3 up, way; Lie(b, s, out up, out way); var rest = b.At + up * Rise; var nock = rest - way * (Rested + pull);
            if (!pulls)
            {
                pull = Mathf.MoveTowards(pull, 0f, dt * 9f); bool grip = s.GripDown, trigger = s.TriggerDown; if ((grip || trigger) && s.Tracked)
                {
                    var off = Quaternion.Inverse(Quaternion.LookRotation(way, up)) * (s.At - b.At); if (grip && off.magnitude < .12f && off.z > -.07f) { Swap(); return; }
                    if (ready <= 0f && !(PitDragon.Now != null && PitDragon.Now.Wants(Me, 1 - hold)) && off.z < .06f && off.z > -.85f && Mathf.Abs(off.x) < .34f && Mathf.Abs(off.y - Rise) < .42f) { pulls = true; byGrip = grip; full = false; clicked = 0f; goal = null; Run.Sound.Play("bow_grab", s.At, .8f); PitSelf.Buzz(1 - hold, .6f, .04f); }
                }
            }
            else
            {
                float want = Mathf.Clamp(Vector3.Distance(s.At + (rest - s.At).normalized * .045f, rest) - Rested, 0f, Long); pull = Mathf.MoveTowards(pull, want, dt * (want > pull ? 2.6f : 6f)); Clicks();
                bool gone = byGrip ? s.Grip < .35f : s.Trigger < .35f; if (gone) { pulls = false; if (pull > Least) Loose(rest, way); else { pull = Mathf.Min(pull, .03f); Run.Sound.Play("bow_grab", s.At, .4f); } goal = null; }
            }
            Lie(b, s, out up, out way); aim = way; rest = b.At + up * Rise; nock = rest - way * (Rested + pull); tip = nock + way * (Half * 2f); Kindle(dt);
            if (pulls && pull > .1f) { var was = goal; Run.Archery.Seek(nock, way, goal, out goal, out goalAt, out goalSpeed); if (goal != null && !ReferenceEquals(goal, was) && pull > .15f) PitSelf.Buzz(1 - hold, .45f, .03f); } Dress(b, up, way, nock, dt);
        }
        /// <summary>How the bow lies: with its hand while nothing is pulled, and along the line between the two hands once it is.</summary>
        void Lie(PitHand b, PitHand s, out Vector3 up, out Vector3 way)
        {
            up = b.Up; way = b.Forward; if (!pulls) { if (settle > 0f) { way = Vector3.Slerp(way, aim, Mathf.Clamp01(settle * 4f)); up = Vector3.ProjectOnPlane(up, way).normalized; } return; } settle = .25f; var line = b.At - s.At; if (line.magnitude < .08f) return; var u = Vector3.ProjectOnPlane(b.Up, line).normalized; if (u.sqrMagnitude < .5f) u = Vector3.ProjectOnPlane(Vector3.up, line).normalized; var d = (b.At + u * Rise - s.At).normalized;
            float k = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(pull / .13f)); way = Vector3.Slerp(b.Forward, d, k); up = Vector3.ProjectOnPlane(b.Up, way).normalized;
        }
        float settle;
        void Clicks()
        {
            float step = Mathf.Floor(pull / .05f) * .05f; if (step > clicked + .001f && pull < Full) { clicked = step; float k = pull / Full; Run.Sound.Play("bow_click", B.At, .35f + .4f * k); PitSelf.Buzz(1 - hold, .25f + .4f * k, .025f); PitSelf.Buzz(hold, .15f + .25f * k, .02f); } else if (step < clicked - .06f) clicked = step;
            if (!full && pull >= Full) { full = true; Run.Sound.Play("bow_full", B.At, .9f); PitSelf.Buzz(0, 1f, .07f); PitSelf.Buzz(1, 1f, .07f); if (!Run.Quiet) Run.Fx.Pop(PitBit.Star, tip, .02f, .22f, .22f, new Color(1f, .95f, .5f)); } else if (full && pull < Full - .06f) full = false;
        }
        /// <summary>The tip of the arrow in a flame, for a moment: this one burns, and the next four with it.</summary>
        void Kindle(float dt)
        {
            bool hot = false; foreach (var f in Run.Archery.Flames) if (PitTool.Near(tip, tip - aim * .5f, f, f + Vector3.up * .3f) < .42f) hot = true; warm = hot ? warm + dt : 0f; if (warm < .12f || lit >= 5) return; bool first = lit == 0; lit = 5; if (!first) return; Run.Sound.Play("bow_lit", tip, 1f); PitSelf.Buzz(0, .7f, .12f); PitSelf.Buzz(1, .7f, .12f); if (!Run.Quiet) Run.Fx.Burst(PitBit.Spark, tip, 12, 2.5f, .07f, .5f, new Color(1f, .6f, .1f), 2f);
        }
        void Loose(Vector3 rest, Vector3 way)
        {
            float power = Mathf.Lerp(.22f, 1f, Mathf.InverseLerp(Least, Full, pull)); var kind = goal is PitArchery.Hook ? Rope : lit > 0 ? Fire : Plain; if (kind == Fire) lit--; float speed = Mathf.Lerp(15f, kind.Speed, power); var from = rest - way * (Rested + pull - Half); var v = way * speed;
            if (goal != null) { var foe = goal as PitFoe; if (foe == null || foe.Targetable) { float t = Vector3.Distance(from, goalAt) / speed; var to = goalAt + goalSpeed * Mathf.Min(t, .8f); t = Mathf.Max(.02f, Vector3.Distance(from, to) / speed); v = (to - from) / t + Vector3.up * (.5f * kind.Fall * t); } }
            var shot = Run.Shots.Throw(kind, from, v, Me, power); Run.Net?.ShotReturned(shot); Run.Archery.Shot++; shown++; ready = .22f; full = false; Rig?.Play("twang", 1f, false, 0f, 0f); Run.Sound.Play("bow_shot", rest, Mathf.Lerp(.5f, 1f, power)); PitSelf.Buzz(hold, 1f, .06f); PitSelf.Buzz(1 - hold, .5f, .04f); pull = 0f; if (!Run.Quiet) Run.Fx.Burst(PitBit.Note, rest + way * .3f, 2, 1.2f, .12f, .6f, new Color(1f, .5f, .85f), -.6f, way * 2f);
        }
        protected override void Seat() { Stick(Rig, hold, pulls); for (int i = 0; i < 3; i++) Stick(heads[i], hold, pulls); }
        void Swap() { hold = 1 - hold; swapped = hold; pull = 0f; ready = .2f; Run.Sound.Play("bow_grab", B.At, 1f); PitSelf.Buzz(hold, .8f, .06f); }

        void Dress(PitHand b, Vector3 up, Vector3 way, Vector3 nock, float dt)
        {
            if (Rig == null) return; Rig.Root.SetPositionAndRotation(b.At, Quaternion.LookRotation(way, up)); if (pulls || pull > .002f) { Rig.Play("draw", 0f, true, Mathf.Max(.0001f, pull / Long), 0f); } else if (Rig.Action == "draw") Rig.Release(0f);
            int head = goal is PitArchery.Hook ? 2 : lit > 0 ? 1 : 0; for (int i = 0; i < 3; i++) { var r = heads[i]; if (r == null) continue; bool on = i == head && ready <= 0f && Rig.Root.gameObject.activeSelf; if (r.Root.gameObject.activeSelf != on) { r.Root.gameObject.SetActive(on); if (on && ready > -.1f) PitSelf.Buzz(hold, .2f, .02f); } if (!on) continue; r.Root.SetPositionAndRotation(nock + way * Half, Quaternion.LookRotation(way, up)); r.Light = Rig.Light; r.Step(dt); }
            if (lit > 0 && (smoke -= dt) < 0f) { smoke = .05f; Run.Fx.Burst(PitBit.Puff, tip - way * .04f, 1, .25f, .09f, .28f, new Color(1f, Run.Fx.R(.45f, .85f), .1f, .9f), -2.4f, default(Vector3), 1f, .4f); }
        }
        float smoke;
        /// <summary>A soft ring on whatever the arrow will meet, and dots on the way there.</summary>
        internal override void Draw(PitFx fx)
        {
            if (Rig == null || !Rig.Root.gameObject.activeSelf) return; if (!pulls) { if (shown < 4 && ready <= 0f && S.Tracked) Hint(fx); return; } if (pull < .1f) return; float k = Mathf.InverseLerp(.1f, Full, pull); var ink = goal is PitArchery.Hook ? new Color(1f, .82f, .2f) : pull >= Full ? new Color(1f, .35f, .55f) : Color.white; var from = tip; var to = goal != null ? goalAt : tip + aim * 14f; float far = Vector3.Distance(from, to), eye = Vector3.Distance(Run.Eye, to);
            int n = goal != null ? 7 : 5; for (int i = 1; i <= n; i++) { float t = i / (n + 1f), r = .012f + .0035f * Vector3.Distance(Run.Eye, Vector3.Lerp(from, to, t)); var dot = ink; dot.a = k * (goal != null ? .75f : .5f * (1f - t)); float time = t * far / Mathf.Lerp(15f, 32f, k), all = far / Mathf.Lerp(15f, 32f, k); Run.Archery.Round(fx, Vector3.Lerp(from, to, t) + (goal != null ? Vector3.up * (2f * time * (all - time)) : Vector3.down * (2f * time * time)), r, PitBit.Disc, dot); }
            if (goal == null) return; ink.a = .35f + .65f * k; float size = Mathf.Max(.13f, eye * .028f) * (pull >= Full ? 1f + .07f * Mathf.Sin(Clock * 14f) : Mathf.Lerp(2.2f, 1f, k)); var lift = (Run.Eye - to).normalized * Mathf.Min(.5f, eye * .1f); Run.Archery.Round(fx, to + lift, size, PitBit.Ring, ink);
        }
        /// <summary>The first few times: small arrows run from the string to where the hand should go.</summary>
        void Hint(PitFx fx)
        {
            var root = Rig.Root; var back = -root.forward; var from = Rig.Point("nock") + back * .03f; var wide = Vector3.Cross(back, (Run.Eye - from).normalized).normalized * .036f; if (wide.sqrMagnitude < .0001f) return; for (int i = 0; i < 4; i++) { float light = Mathf.Clamp01(1f - Mathf.Repeat(Clock * 1.7f - i * .22f, 1f) * 1.5f); var at = from + back * (.05f + i * .085f); var d = back * .036f; fx.Quad(at - wide - d, at - wide + d, at + wide + d, at + wide - d, PitBit.Chevron, Color.Lerp(new Color(1f, .75f, .1f, .35f), new Color(1f, .95f, .3f, 1f), light)); }
        }
        internal override void Show(bool on) { base.Show(on); pulls = full = false; pull = 0f; goal = null; ready = .15f; settle = 0f; if (on && Rig != null) Rig.Release(0f); if (!on) foreach (var h in heads) h?.Root.gameObject.SetActive(false); }
        internal override void Dispose() { base.Dispose(); for (int i = 0; i < 3; i++) { heads[i]?.Dispose(); heads[i] = null; } }
        /// <summary>A friend pulls: string and arrow as far as this machine knows.</summary>
        internal static void Friend(PitMirror m, PitRig bow, ref PitRig arrow, bool on, float dt)
        {
            if (!on || bow == null) { arrow?.Dispose(); arrow = null; return; } if (arrow == null) { var model = m.Run.Prop("arrow"); if (model == null) return; arrow = new PitRig(model, m.Run.Stage, "Friend's arrow"); } if (m.Using && bow.Action != "draw") bow.Play("draw", 2.4f, true); else if (!m.Using && bow.Action == "draw") { bow.Play("twang"); m.Run.Sound.Play("bow_shot", bow.Root.position, .7f); } var way = bow.Root.forward; arrow.Root.SetPositionAndRotation(bow.Point("nock") + way * Half, bow.Root.rotation); arrow.Light = bow.Light; arrow.Step(dt);
        }
    }
}
#endif
