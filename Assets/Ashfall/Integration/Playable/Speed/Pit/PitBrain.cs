#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What a blow does and where it reaches. Point: a ball round a named point; else a slice of a circle in front.</summary>
    internal sealed class PitBlow
    {
        internal float Damage = 10f, Push = 3f, Lift = .25f, Reach = 1.6f, Arc = 50f, Low = 0f, High = 2.4f, Radius; internal string Point; internal PitPain Pain = PitPain.Bash; internal bool Stoppable = true;
        /// <summary>Ink, goo, ice, a grip: runs where the hit body is owned.</summary>
        internal Action<PitBody> Then; internal string Sound = "thump";
    }

    /// <summary>
    /// How one kind of foe behaves. Setup runs on every machine and says what its clips do; Life runs on the host only and reads like a story:
    /// walk there, wind up, strike, catch your breath. Everything it does goes through Me, so friends see the same.
    /// </summary>
    internal abstract partial class PitBrain
    {
        internal PitFoe Me; internal float Dt, Retarget, Lean, Roll, Linger = .25f;
        /// <summary>Share of its health taken quickly that makes it reel (0: never).</summary>
        internal float Stagger = .45f, ReelSeconds = 1.1f; internal bool Rooted, Fireproof, Drives; internal float ContactEvery = .9f; internal PitBlow Contact;
        internal PitBit Guts = PitBit.Fluff; internal Color GutsInk = Color.white; internal int GutsCount = 12;
        protected PitRun Run { get { return Me.Run; } }
        protected PitFx Fx { get { return Me.Run.Fx; } }
        internal void Bind(PitFoe me) { Me = me; GutsInk = me.Model.Accent; }

        // ---- what a foe says about itself
        /// <summary>Foes it brings along (the floor must load them too), and does it start on a high mark?</summary>
        internal virtual string[] Brood { get { return Array.Empty<string>(); } } internal virtual bool Roosts { get { return false; } }
        internal virtual void Setup() { }
        protected abstract IEnumerator Life();
        /// <summary>Its entrance (host). The default plays its spawn clip.</summary>
        protected virtual IEnumerator Enter() { if (Me.Model.Has("spawn")) yield return Do("spawn"); }
        /// <summary>For the test pilot, and nothing else: is now a good moment to attack it, and how far should one stand off meanwhile?</summary>
        /// <summary>A thing one can hit or push, not somebody who fights: nobody counts it or has to beat it (floor 6: lever, moons, balls of water).</summary>
        internal virtual bool Thing { get { return false; } } internal virtual bool Worth { get { return !Me.Is(PitMood.Safe) && !Me.Is(PitMood.Hidden); } } internal virtual float Shy { get { return 3f; } } /// <summary>Where his body lies besides where he stands (a giant that fell over): nobody's eyes may be in there. Circles number 0, 1, ... until false.</summary>
        internal virtual bool Bulk(int i, out Vector3 at, out float r) { at = Vector3.zero; r = 0f; return false; }
        internal PitBlow BlowOf(string clip) { foreach (var c in cues) if (c.Blow != null && c.Clip == clip) return c.Blow; return null; }
        internal virtual void Began(string clip) { } /// <summary>Seconds from the last pose into the next clip.</summary>
        internal virtual float Blend { get { return .1f; } }
        internal virtual void Frame(float dt) { }
        internal virtual void Drive(float dt) { }
        internal virtual float Taken(float amount, PitPain pain, int by, Vector3 at) { return amount; }
        /// <summary>How well this kind of blow works here (blades on rice, fire on ice): multiplied in before the number is shown, on every machine.</summary>
        internal virtual float Factor(int shape, PitPain pain, PitBody by) { return 1f; }
        /// <summary>Seconds until something of this foe sweeps through a body (99: nothing coming). low: jump over it, else duck. Test players read it, as a person sees the cable come.</summary>
        internal virtual float Due(PitBody b, out bool low) { low = true; return 99f; }
        internal virtual PitHitKind Skin(int shape, PitHitKind kind) { return Me.Is(PitMood.Safe) ? PitHitKind.Armor : kind; }
        internal virtual bool LastStand(int by) { return false; }
        /// <summary>Host: it is gone (split, burst, let go).</summary>
        internal virtual void Died(int by) { }
        /// <summary>Every machine: it just fell.</summary>
        internal virtual void Fell(Vector3 push) { }
        /// <summary>Light enough to be thrown by the last blow (PitFoe.Toss) instead of falling over where it stands.</summary>
        internal virtual bool Tumbles { get { return false; } }
        internal virtual void Gone() { }
        internal virtual void Touched(PitBody b) { }
        /// <summary>Its shot or blow was stopped by an umbrella, a pan, a blade (host).</summary>
        internal virtual void Stopped(PitBody by) { if (Me.Model.Size < 2f && Stagger > 0f) Me.Stun(1.2f); }
        /// <summary>A friend's machine or yours tells the host something about this foe (a grip broken, a gun taken).</summary>
        internal virtual void Heard(int word, PitBody from) { }

        internal IEnumerator Whole() { yield return Enter(); while (true) { yield return Life(); yield return null; } }
        internal IEnumerator Resume(IEnumerator first) { if (first != null) yield return first; while (true) { yield return Life(); yield return null; } }
        internal IEnumerator Reel(float seconds) { Me.Rest(); Me.Set(PitMood.Stunned, true); Me.Set(PitMood.Air, false); for (float t = 0f; t < seconds; t += Dt) yield return null; Me.Set(PitMood.Stunned, false); }

        // ---- clip events
        sealed class Cue { public string Clip, Event; public PitBlow Blow; public PitShotKind Shot; public string Point; public int Count; public float Fan, Lead; public Action Do; }
        readonly List<Cue> cues = new List<Cue>();
        protected void On(string clip, PitBlow blow, string when = "strike") { cues.Add(new Cue { Clip = clip, Event = when, Blow = blow }); }
        /// <summary>count shots over fan degrees from a named point toward where the act aims.</summary>
        protected void On(string clip, PitShotKind shot, string point, int count = 1, float fan = 0f, string when = "fire") { cues.Add(new Cue { Clip = clip, Event = when, Shot = shot, Point = point, Count = count, Fan = fan }); }
        protected void On(string clip, string when, Action act) { cues.Add(new Cue { Clip = clip, Event = when, Do = act }); }
        internal virtual void Happened(string clip, string e)
        {
            for (int i = 0; i < cues.Count; i++) { var c = cues[i]; if (c.Event != e || c.Clip != clip) continue; if (c.Blow != null) Swing(c.Blow); else if (c.Shot != null) Shoot(c.Shot, c.Point, Me.Aim, c.Count, c.Fan); else c.Do(); }
        }
        /// <summary>The blow lands on every owned body it reaches.</summary>
        internal void Swing(PitBlow blow)
        {
            Vector3 center = blow.Point != null ? Me.Rig.Point(blow.Point) : Me.Middle; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue;
                if (blow.Point != null && blow.Radius > 0f) { Vector3 on; if (b.Miss(center, center, out on) > blow.Radius * Me.Scale + PitBody.Thick) continue; }
                else
                {
                    var d = PitNav.Flat(b.Feet - Me.Pos); float far = d.magnitude; if (far - PitBody.Thick > blow.Reach * Me.Scale) continue; if (far > .7f && Vector3.Angle(d, Me.Front) > blow.Arc) continue;
                    float low = Me.Pos.y + blow.Low * Me.Scale, high = Me.Pos.y + blow.High * Me.Scale; if (b.Head.y + .1f < low || b.Feet.y > high) { if (far < blow.Reach) Run.Dodged(b); continue; }
                }
                if (Me.Tall < 3f && Walled(b)) continue; // no arm goes through a wall (bosses are bigger than their furniture)
                Land(blow, b, center);
            }
        }
        /// <summary>A real wall between the two: four lines, middle, head and half a meter to both sides, and none gets through. A pipe or a lamp post never covers all four.</summary>
        bool Walled(PitBody b)
        {
            if (Run.Floor.Clear(Me.Middle, b.Chest) || Run.Floor.Clear(Me.Pos + Vector3.up * Me.Tall * .85f, b.Head)) return false; var side = Vector3.Cross(Vector3.up, PitNav.Flat(b.Feet - Me.Pos)).normalized * .5f;
            return !Run.Floor.Clear(Me.Middle + side, b.Chest + side * .6f) && !Run.Floor.Clear(Me.Middle - side, b.Chest - side * .6f);
        }
        internal void Land(PitBlow blow, PitBody b, Vector3 from)
        {
            var way = PitNav.Flat(b.Feet - Me.Pos).normalized; if (blow.Stoppable) { Vector3 back; var guard = b.Guard(b.Chest - way * .35f, way * 6f, .3f, blow.Damage, out back); if (guard != PitGuard.None) { Run.Blocked(b, b.Chest - way * .5f); if (Run.Host) Stopped(b); else Run.Net?.Word(Me, PitRun.WordStopped); return; } }
            Tried = Run.Clock; if (b.Hurt(blow.Damage * Me.Might, from, blow.Pain, (way + Vector3.up * blow.Lift) * blow.Push) > 0f) { if (!Run.Quiet) { Run.Fx.Hit(Vector3.Lerp(from, b.Chest, .7f), .6f, Me.Model.Accent); Run.Sound.Play(blow.Sound, b.Chest, .9f); } blow.Then?.Invoke(b); b.Wear?.Bitten(Me); }
        }
        internal PitShot Shoot(PitShotKind kind, string point, Vector3 aim, int count = 1, float fan = 0f)
        {
            Tried = Run.Clock; Vector3 from = point == null ? Me.Middle : Me.Rig.Point(point); PitShot last = null; for (int i = 0; i < count; i++)
            {
                float a = count < 2 ? 0f : Mathf.Lerp(-fan * .5f, fan * .5f, i / (count - 1f)); var to = from + Quaternion.Euler(0, a, 0) * (aim - from); var v = kind.Fall > 0f && !Run.Water.Space ? PitShots.Lob(from, to, kind.Speed, kind.Fall) : (to - from).normalized * kind.Speed; last = Run.Shots.Fire(kind, from, v, Me, Me.Target); last.Power = Me.Might;
            }
            if (!Run.Quiet) Fx.Pop(PitBit.Star, from, .1f, .35f, .1f, kind.Ink); return last;
        }

        // ---- words for stories (host)
        protected PitBody T { get { return Me.Target >= 0 && Me.Target < Run.Bodies.Count ? Run.Bodies[Me.Target] : null; } }
        protected Vector3 Goal { get { var t = T; return t != null ? t.Feet : Me.Pos + Me.Front * 3f; } }
        protected float Far { get { var t = T; return t == null || !t.Standing ? 99f : PitNav.Flat(t.Feet - Me.Pos).magnitude; } }
        protected bool SeesT { get { var t = T; return t != null && t.Standing && Run.Floor.Clear(Me.Middle, t.Chest); } }
        /// <summary>Is the target looking this way? What it cannot see gets a longer warning.</summary>
        protected bool Watched { get { var t = T; return t != null && t.Sees(Me.Middle); } }
        protected float Rnd(float a, float b) { return a + (b - a) * (float)dice.NextDouble(); }
        protected bool Chance(float p) { return dice.NextDouble() < p; }
        protected int Pick(int n) { return dice.Next(n); }
        static readonly System.Random dice = new System.Random(20261223);
        internal static void Seed(int seed) { fieldDice(seed); } static void fieldDice(int seed) { for (int i = 0; i < (seed & 63); i++) dice.Next(); }
        /// <summary>Where the target will be when something with this speed arrives.</summary>
        protected Vector3 Ahead(float speed, float share = 1f) { var t = T; if (t == null) return Me.Pos + Me.Front * 4f; float time = Vector3.Distance(Me.Middle, t.Chest) / Mathf.Max(1f, speed); return t.Chest + PitNav.Flat(t.Velocity) * (time * share * Run.Level.Lead); }

        protected IEnumerator Do(string clip, float rate = 1f, Vector3? aim = null)
        {
            Me.Act(clip, rate, false, aim); int c = Me.Rig.ActionIndex; float most = c < 0 ? 0f : Me.Model.Clips[c].Seconds / Mathf.Max(.1f, rate) + .5f; for (float t = 0f; t < most && Me.Rig.ActionIndex == c && Me.Rig.Busy; t += Dt) yield return null;
        }
        /// <summary>The warning before a blow: slower for beginners and when the target looks elsewhere; ends with a glint (yellow: can be stopped, red: get away).</summary>
        protected IEnumerator Tell(string clip, bool stoppable = true, bool follow = true, string glint = null)
        {
            int c = Me.Model.Clip(clip); if (c < 0) yield break; float seconds = Me.Model.Clips[c].Seconds, want = Mathf.Max(.35f, seconds * Run.Level.Tell) + (Watched ? 0f : .35f); float rate = seconds / want; Me.Act(clip, rate, true, T != null ? T.Chest : Me.Aim); bool shown = false;
            for (float t = 0f; t < want; t += Dt) { if (follow && T != null && t < want * .75f) Me.Face(T.Feet); if (!shown && t > want - .3f) { shown = true; Run.Glint(Me, glint, stoppable); } yield return null; }
        }
        /// <summary>Tell and blow in one go: "bite" plays tell_bite and do_bite.</summary>
        protected IEnumerator Strike(string name, bool stoppable = true, float rate = 1f, bool follow = true) { yield return Tell("tell_" + name, stoppable, follow); yield return Do("do_" + name, rate, T != null ? T.Chest : Me.Aim); }
        protected IEnumerator Rest(float seconds) { for (float t = 0f; t < seconds; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } }
        protected IEnumerator Still(float seconds) { for (float t = 0f; t < seconds; t += Dt) yield return null; }
        /// <summary>Walks up to the target until it is near enough and in sight.</summary>
        protected IEnumerator Approach(float near, float most = 6f, float pace = 1f, bool sight = true) { for (float t = 0f; t < most && T != null && T.Standing && (Far > near || sight && !SeesT); t += Dt) { Me.Walk(Goal, pace); yield return null; } }
        protected IEnumerator WalkTo(Vector3 at, float near = .5f, float most = 8f, float pace = 1f) { for (float t = 0f; t < most && PitNav.Flat(at - Me.Pos).magnitude > near; t += Dt) { Me.Walk(at, pace); yield return null; } }
        /// <summary>Walks round the target at a distance, looking at it.</summary>
        protected IEnumerator Circle(float radius, float seconds, float pace = .7f)
        {
            float side = Chance(.5f) ? 1f : -1f; for (float t = 0f; t < seconds && T != null; t += Dt)
            {
                var d = PitNav.Flat(Me.Pos - Goal); float far = d.magnitude; var way = Vector3.Cross(Vector3.up, d.normalized) * side + d.normalized * Mathf.Clamp((radius - far) * .8f, -1f, 1f); var next = Me.Pos + way.normalized * .8f; if (Me.Flying || Run.Floor.Nav.Walkable(next)) Me.Go(way.normalized * Me.Speed * pace); else { side = -side; if (far > radius + 1f) Me.Walk(Goal, pace); }
                Me.Face(Goal); yield return null;
            }
        }
        protected IEnumerator BackOff(float far, float most = 2f, float pace = .8f) { for (float t = 0f; t < most && Far < far; t += Dt) { var away = PitNav.Flat(Me.Pos - Goal).normalized; if (!Run.Floor.Nav.Walkable(Me.Pos + away * .7f)) yield break; Me.Go(away * Me.Speed * pace); Me.Face(Goal); yield return null; } }
        /// <summary>Waits for its turn to attack, prowling meanwhile; false in Turn after some seconds without one.</summary>
        protected IEnumerator Claim(bool melee, float prowl = 4f, float most = 5f)
        {
            Turn = false; for (float t = 0f; t < most; ) { if (Run.Tokens.Take(Me, Me.Target, melee)) { Turn = true; yield break; } float s = Rnd(.5f, 1.1f); t += s; yield return Circle(prowl, s, .55f); if (Chance(.12f) && Me.Model.Has("taunt")) yield return Do("taunt"); }
        }
        protected bool Turn; protected void Free() { Run.Tokens.Free(Me); }
        /// <summary>Runs straight ahead until it hits a wall, passes its goal or time is up. Crashed tells which. The heading bends a little toward the target.</summary>
        protected IEnumerator Charge(float speed, float most, float bend = 0f, string clip = null, float past = 5f)
        {
            Crashed = false; Me.Bumped = false; float yaw = Me.Yaw; var began = Me.Pos; float reach = Far + past; if (clip != null) Me.Act(clip, 1f, true); Me.Set(PitMood.Hot, true); float shoved = 0f;
            for (float t = 0f; t < most && PitNav.Flat(Me.Pos - began).magnitude < reach; t += Dt)
            {
                if (bend > 0f && T != null) { var d = T.Feet - Me.Pos; if (Vector3.Dot(PitNav.Flat(d), Me.Front) > 0f) yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, bend * Dt); }
                Me.FaceNow(yaw); var before = Me.Pos; Me.Go(Quaternion.Euler(0, yaw, 0) * Vector3.forward * speed); yield return null; shoved = t > .25f && PitNav.Flat(Me.Pos - before).magnitude < speed * Dt * .35f ? shoved + Dt : 0f; if (shoved > .08f) { Crashed = true; break; }
            }
            Me.Set(PitMood.Hot, false); if (clip != null) Me.Rest();
        }
        protected bool Crashed;
        /// <summary>A jump along an arc; its body hurts on the way if Contact is set.</summary>
        protected IEnumerator Leap(Vector3 to, float high, float seconds, bool hot = true, string clip = null)
        {
            var from = Me.Pos; int n = Run.Floor.Nav.Nearest(to, 2.5f, Me.Radius > .55f); if (n >= 0 && !Me.Flying) to = Run.Floor.Nav.Place(n); if (!Run.Floor.Clear(from + Vector3.up * .6f, to + Vector3.up * .6f)) to = Vector3.Lerp(from, to, .5f); if (n >= 0 && !Me.Flying && !Run.Floor.Nav.Walkable(to, 1.2f)) to = from;
            if (clip != null) Me.Act(clip, 1f, true, to); Me.Set(PitMood.Air, true); Me.Set(PitMood.Hot, hot); for (float t = 0f; t < seconds; t += Dt) { float k = t / seconds; var p = Vector3.Lerp(from, to, k); p.y += high * 4f * k * (1f - k); Me.Vel = Me.Want = Vector3.zero; Me.Pos = p; Me.Face(to + (to - from) * .1f); yield return null; }
            Me.Pos = to; Me.Set(PitMood.Air, false); Me.Set(PitMood.Hot, false); if (clip != null) Me.Rest();
        }
        /// <summary>Flies to a point that may move.</summary>
        protected IEnumerator FlyTo(Func<Vector3> goal, float near = .4f, float most = 4f, float pace = 1f, bool look = true) { for (float t = 0f; t < most; t += Dt) { var d = goal() - Me.Pos; if (d.magnitude < near) break; Me.Go(Vector3.ClampMagnitude(d * 2.2f, Me.Speed * pace)); if (look && T != null) Me.Face(T.Feet); else Me.Face(Me.Pos + d); yield return null; } }
        /// <summary>Hovers round the target at a height, for some seconds.</summary>
        protected IEnumerator Hover(float radius, float height, float seconds, float pace = .6f) { float side = Chance(.5f) ? 40f : -40f, a = Mathf.Atan2(Me.Pos.x - Goal.x, Me.Pos.z - Goal.z) * Mathf.Rad2Deg; for (float t = 0f; t < seconds && T != null; t += Dt) { a += side * Dt; var p = Goal + Quaternion.Euler(0, a, 0) * Vector3.forward * radius + Vector3.up * (height + .25f * Mathf.Sin(Me.Age * 2.3f)); Me.Go(Vector3.ClampMagnitude((p - Me.Pos) * 2f, Me.Speed * pace)); if (Me.Bumped) { Me.Bumped = false; side = -side; } Me.Face(T.Feet); yield return null; } }
        protected void Hold(PitMood mood, bool on) { Me.Set(mood, on); }
        /// <summary>Small helpers appear round it.</summary>
        protected PitFoe Bring(string kind, Vector3 at, float yaw, int variant = 0) { return Run.Spawn(kind, at, yaw, variant, Me.Room); }
    }

    /// <summary>Which brain belongs to which kind of foe. Named here one by one, so nothing is lost when the app is stripped.</summary>
    internal static partial class PitBrains
    {
        static Dictionary<string, Func<PitBrain>> kinds;
        static void Collect() { if (kinds != null) return; kinds = new Dictionary<string, Func<PitBrain>>(StringComparer.Ordinal); Floor1(kinds); Floor2(kinds); Floor3(kinds); Floor4(kinds); Floor5(kinds); Floor6(kinds); Floor7(kinds); Floor8(kinds); Floor9(kinds); Floor10(kinds); } static partial void Floor8(Dictionary<string, Func<PitBrain>> table); static partial void Floor6(Dictionary<string, Func<PitBrain>> table); static partial void Floor7(Dictionary<string, Func<PitBrain>> table);
        static partial void Floor1(Dictionary<string, Func<PitBrain>> table); static partial void Floor2(Dictionary<string, Func<PitBrain>> table); static partial void Floor3(Dictionary<string, Func<PitBrain>> table); static partial void Floor4(Dictionary<string, Func<PitBrain>> table); static partial void Floor5(Dictionary<string, Func<PitBrain>> table);
        internal static bool Has(string id) { Collect(); return kinds.ContainsKey(id); }
        internal static IEnumerable<string> All { get { Collect(); return kinds.Keys; } }
        internal static PitBrain Make(string id) { Collect(); Func<PitBrain> make; return kinds.TryGetValue(id, out make) ? make() : new Brains.Lout(); }
    }
}
#endif
