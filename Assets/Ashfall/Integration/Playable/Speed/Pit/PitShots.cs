#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What flies: a cap, a slice of toast, a knife, a record.</summary>
    internal sealed class PitShotKind
    {
        internal string Id, Prop, Sound; internal float Speed = 9f, Fall, Radius = .12f, Damage = 8f, Push = 2f, Life = 5f, Splash, SplashDamage, Homing, Spin = 500f, Size = 1f; internal float Nose /* a tool made to be held, long side up: it flies tip first, and the tip is this far from the grip */; internal int Bounces; internal bool Returns, Sticks, Stoppable = true, Tumble = true, Pierce, Ghost /* flies through scenery */;
        internal PitPain Pain = PitPain.Shot; internal Color Ink = Color.white; internal PitBit Trail = PitBit.Streak; internal bool HasTrail = true;
        /// <summary>Runs on every machine when it lands on the floor, a wall or a body (null).</summary>
        internal Action<PitRun, PitShot, PitBody> Landed;
        internal readonly int Index; internal static readonly List<PitShotKind> All = new List<PitShotKind>();
        internal PitShotKind(string id) { Id = Prop = id; Index = All.Count; All.Add(this); }
    }

    internal sealed class PitShot
    {
        internal int Id; internal PitShotKind Kind; internal Vector3 At, V, From; internal float Age, Turn; internal PitFoe By; internal PitBody Thrower; internal int Target = -1, Bounced; internal bool Stuck, Back, Gone, Home /* called back to the hand: no wall in the way, grip first */; internal float Power = 1f; internal PitRig Rig; internal Quaternion Pose = Quaternion.identity;
        internal readonly List<object> Hit = new List<object>(); internal string Blame;
        internal bool Friendly { get { return Thrower != null; } }
        /// <summary>Back to the hand that threw it. From here on the place is the grip, not the tip.</summary>
        internal void Recall() { if (!Home) At -= V.normalized * Mathf.Min(Kind.Nose, Vector3.Distance(At, From)); Home = true; Stuck = false; }
    }

    /// <summary>Everything in the air. Each machine flies all shots from the same start; the owner of a body judges what hits it, and who bats a shot back tells the others.</summary>
    internal sealed class PitShots
    {
        readonly PitRun run; readonly List<PitShot> live = new List<PitShot>(); readonly Dictionary<string, Stack<PitRig>> spare = new Dictionary<string, Stack<PitRig>>(); int next = 1;
        internal PitShots(PitRun run) { this.run = run; }
        internal IList<PitShot> Live { get { return live; } }
        internal PitShot Find(int id) { foreach (var s in live) if (s.Id == id) return s; return null; }
        internal void Clear() { foreach (var s in live) Park(s); live.Clear(); }

        /// <summary>The speed that lands a falling thing on a spot.</summary>
        internal static Vector3 Lob(Vector3 from, Vector3 to, float speed, float fall) { float t = Mathf.Clamp(Vector3.Distance(from, to) / Mathf.Max(1f, speed), .35f, 3f); return (to - from) / t + Vector3.up * (.5f * fall * t); }

        internal PitShot Fire(PitShotKind kind, Vector3 from, Vector3 v, PitFoe by, int target = -1, int id = 0)
        {
            var s = new PitShot { Id = id != 0 ? id : by != null ? by.NextShot() : next++ | 0x40000000, Kind = kind, At = from, From = from, V = v, By = by, Target = target, Blame = by != null ? by.Kind : run.Blame }; live.Add(s); Dress(s); if (live.Count > 90) End(live[0], true); return s;
        }
        internal PitShot Throw(PitShotKind kind, Vector3 from, Vector3 v, PitBody by, float power = 1f, int id = 0) { var s = Fire(kind, from, v, null, -1, id != 0 ? id : (by.Index + 1) << 24 | (next++ & 0xffffff)); s.Thrower = by; s.Power = power; return s; }
        void Dress(PitShot s)
        {
            if (run.Quiet || string.IsNullOrEmpty(s.Kind.Prop)) return; Stack<PitRig> pool; if (spare.TryGetValue(s.Kind.Prop, out pool) && pool.Count > 0) { s.Rig = pool.Pop(); s.Rig.Root.gameObject.SetActive(true); } else { var model = run.Prop(s.Kind.Prop); if (model != null) s.Rig = new PitRig(model, run.Stage, "Shot " + s.Kind.Id); }
            if (s.Rig != null) { s.Rig.Root.localScale = Vector3.one * s.Kind.Size; s.Rig.Root.position = s.At; s.Rig.Light = run.Floor.LightAt(s.At); s.Rig.Step(0f); }
        }
        void Park(PitShot s) { if (s.Rig == null) return; Stack<PitRig> pool; if (!spare.TryGetValue(s.Kind.Prop, out pool)) spare[s.Kind.Prop] = pool = new Stack<PitRig>(); s.Rig.Root.gameObject.SetActive(false); pool.Push(s.Rig); s.Rig = null; }
        internal void End(PitShot s, bool puff) { if (s.Gone) return; s.Gone = true; if (puff && !run.Quiet) run.Fx.Burst(PitBit.Puff, s.At, 3, 1.2f, .14f, .3f, s.Kind.Ink, 0f); Park(s); }

        /// <summary>A pan, a blade, a hand: the shot is yours now and flies back.</summary>
        internal void Return(PitShot s, PitBody by, Vector3 v, float power, bool tell = true)
        {
            s.Thrower = by; s.V = v; s.From = s.At; s.Age = 0f; s.Power = power; s.Bounced = 0; s.Back = s.Stuck = s.Home = false; s.Hit.Clear(); if (!run.Quiet) { run.Fx.Hit(s.At, .5f, new Color(1f, .9f, .3f)); run.Sound.Play("pan_return", s.At, 1f); } if (tell) run.Net?.ShotReturned(s);
        }

        internal void Step(float dt)
        {
            for (int i = 0; i < live.Count; i++) { var s = live[i]; if (!s.Gone) { run.Blame = s.Blame; Fly(s, dt); run.Blame = null; } }
            for (int i = live.Count - 1; i >= 0; i--) if (live[i].Gone) live.RemoveAt(i);
        }
        void Fly(PitShot s, float dt)
        {
            var k = s.Kind; s.Age += dt; if (s.Stuck) { if (s.Age > k.Life) End(s, true); return; }
            if (s.Age > k.Life) { Land(s, null); End(s, true); return; }
            if (!run.Water.Space) s.V.y -= k.Fall * dt;
            if (k.Homing > 0f) { Vector3? goal = null; if (s.Friendly) { var f = run.NearestFoe(s.At, 14f, s.V, 50f); if (f != null) goal = f.Middle; } else if (s.Target >= 0 && s.Target < run.Bodies.Count && run.Bodies[s.Target].Standing) goal = run.Bodies[s.Target].Chest; if (goal.HasValue) s.V = Vector3.RotateTowards(s.V, (goal.Value - s.At).normalized * s.V.magnitude, k.Homing * Mathf.Deg2Rad * dt, 0f); }
            if (k.Returns && !s.Back && s.Age > k.Life * .42f) { s.Back = true; s.Hit.Clear(); }
            if (s.Back) { Vector3 home = s.Friendly ? s.Thrower.Chest : s.By != null && !s.By.Dead ? s.By.Middle : s.From; var to = home - s.At; if (to.magnitude < .5f) { End(s, false); return; } s.V = Vector3.RotateTowards(s.V, to.normalized * s.V.magnitude, 7f * dt, 0f); }
            Vector3 a = s.At, b = a + s.V * dt; RaycastHit wall = default; bool solid = !k.Ghost && !s.Home && run.Floor.Strikes(a, b, out wall) && !(s.Back && k.Returns); if (solid) { b = wall.point - s.V.normalized * .02f; if (!s.Friendly) run.WallHit?.Invoke(wall.collider, k.Damage); }
            if (s.Friendly) { if (s.Thrower.Owned && Foes(s, a, b)) return; if (!s.Thrower.Owned && !k.Pierce && run.FoeOnWay(a, b, k.Radius, null) != null && k.Bounces == 0) { End(s, true); return; } }
            else if (Bodies(s, a, b)) return;
            s.At = b; if (!run.Quiet) Show(s, dt, solid); if (!solid) return;
            if (s.Bounced < k.Bounces) { s.Bounced++; s.V = Vector3.Reflect(s.V, wall.normal) * .85f; s.Hit.Clear(); run.Sound.Play(k.Sound ?? "armor_tink", s.At, .7f); if (!run.Quiet) run.Fx.Sparks(s.At, wall.normal, 4, k.Ink); return; }
            Land(s, null, wall.normal); if (k.Sticks) { s.Stuck = true; s.Age = Mathf.Max(0f, k.Life - 4f); return; } End(s, true);
        }
        void Land(PitShot s, PitBody on, Vector3 normal = default(Vector3))
        {
            var k = s.Kind; k.Landed?.Invoke(run, s, on);
            if (k.Splash > 0f) { if (s.Friendly) { run.Boom(s.At, k.Splash, k.Ink, k.Sound ?? "boom"); if (s.Thrower.Owned) run.BlastFoes(s.At, k.Splash, k.SplashDamage * s.Power, k.Push * 2f, s.Thrower); } else run.Hazards.Blast(s.At, k.Splash, 0f, k.SplashDamage, k.Push, k.Ink, k.Pain, false, null, k.Sound ?? "boom"); }
            else if (!run.Quiet) { run.Fx.Sparks(s.At, normal == default(Vector3) ? -s.V.normalized : normal, 5, k.Ink, 3f); run.Sound.Play(k.Sound ?? "armor_tink", s.At, .6f); }
        }
        bool Bodies(PitShot s, Vector3 a, Vector3 b)
        {
            var k = s.Kind; foreach (var body in run.Bodies)
            {
                if (!body.Owned || !body.Standing || s.Hit.Contains(body)) continue; Vector3 on; float miss = body.Miss(a, b, out on);
                if (k.Stoppable && miss < 1.6f) { Vector3 back; var guard = body.Guard(b, s.V, k.Radius, k.Damage, out back); if (guard == PitGuard.Bat) { s.At = b; Return(s, body, back, 2f); run.Batted(body, s); return true; } if (guard == PitGuard.Block) { s.At = b; run.Blocked(body, b); Land(s, null); End(s, true); run.Net?.ShotEnded(s); return true; } }
                if (miss > k.Radius + PitBody.Thick) continue; s.At = on; s.Hit.Add(body); body.Hurt(k.Damage * s.Power, s.From, k.Pain, s.V.normalized * k.Push); Land(s, body); if (k.Pierce || k.Returns) continue; End(s, true); run.Net?.ShotEnded(s); return true;
            }
            return false;
        }
        bool Foes(PitShot s, Vector3 a, Vector3 b)
        {
            var k = s.Kind; var foe = run.FoeOnWay(a, b, k.Radius, s.Hit); if (foe == null) return false; s.Hit.Add(foe); Vector3 at; int shape = foe.ShapeOnWay(a, b, k.Radius, out at); s.At = at; run.Strike(foe, shape, k.Damage * s.Power, at, s.V.normalized, s.Thrower, k.Push, k.Pain);
            if (k.Splash > 0f) { Land(s, null); End(s, false); return true; }
            if (s.Bounced < k.Bounces) { s.Bounced++; var next = run.NearestFoe(at, 9f, Vector3.zero, 360f, s.Hit); s.V = (next != null ? (next.Middle - at).normalized : Vector3.Reflect(s.V, (at - foe.Middle).normalized).normalized) * s.V.magnitude; s.At = at + s.V * .02f; return true; }
            if (k.Pierce || k.Returns) return false; Land(s, null); End(s, false); return true;
        }
        void Show(PitShot s, float dt, bool lands)
        {
            var k = s.Kind; if (s.Rig != null) { s.Turn += k.Spin * dt; var way = s.V.sqrMagnitude > .01f ? Quaternion.LookRotation(s.V) : s.Pose; s.Pose = way; if (k.Nose > 0f) s.Rig.Root.SetPositionAndRotation(s.Home ? s.At : s.At - way * Vector3.forward * (lands ? k.Nose : Mathf.Min(k.Nose, Vector3.Distance(s.At, s.From))), way * Quaternion.Euler(s.Home ? -90f : 90f, 0f, 0f)); else s.Rig.Root.SetPositionAndRotation(s.At, k.Tumble ? way * Quaternion.Euler(s.Turn, 0, 0) : k.Prop == "record" ? way * Quaternion.Euler(90f, 0, 0) * Quaternion.Euler(0, 0, s.Turn) : way * Quaternion.Euler(0, 0, s.Turn)); s.Rig.Light = run.Floor.LightAt(s.At); s.Rig.Step(dt); }
            if (k.HasTrail && (int)(s.Age * 30f) != (int)((s.Age - dt) * 30f)) run.Fx.Line(s.At - s.V * .05f, s.At, k.Radius * 1.4f, .18f, s.Friendly ? new Color(1f, .9f, .35f, .7f) : new Color(k.Ink.r, k.Ink.g, k.Ink.b, .65f));
        }
        internal void Dispose() { Clear(); foreach (var pool in spare.Values) foreach (var r in pool) r.Dispose(); spare.Clear(); }
    }
}
#endif
