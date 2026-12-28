#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal enum PitPatchKind : byte { Fire, Grease, Ice, Ink, Goo, Shock }

    /// <summary>A foe whose blows at flyers a simulated player can see coming.</summary>
    internal interface IAirFoe { object Threat(PitBody b, Vector3 going, out Vector3 away); }

    /// <summary>Rings to jump, floors that burn, things about to blow. Every machine runs its own copy from the same start and judges its own player.</summary>
    internal sealed class PitHazards
    {
        abstract class Thing { internal float Age; internal string Who; internal abstract bool Step(PitRun run, float dt); internal virtual void Draw(PitFx fx) { } }
        readonly List<Thing> things = new List<Thing>(); readonly PitRun run; internal int Count { get { return things.Count; } }
        internal PitHazards(PitRun run) { this.run = run; }
        void Add(Thing t) { t.Who = run.Blame; things.Add(t); }
        internal void Clear() { things.Clear(); }
        internal void Step(float dt) { for (int i = things.Count - 1; i >= 0; i--) { var t = things[i]; t.Age += dt; run.Blame = t.Who; bool lives = t.Step(run, dt); run.Blame = null; if (!lives) { int at = things.IndexOf(t); if (at >= 0) things.RemoveAt(at); i = Mathf.Min(i, things.Count); } } }
        internal void Draw(PitFx fx) { foreach (var t in things) t.Draw(fx); }
        /// <summary>For the test pilot: seconds until the next ring reaches a body (99: none); and is it standing where something will go off or burns?</summary>
        internal float RingIn(PitBody b) { float least = 99f; foreach (var t in things) { var w = t as Wave; if (w == null || w.Hit(b)) continue; var d = PitNav.Flat(b.Feet - w.At); float r = .5f + w.Age * w.Speed, gap = d.magnitude - r; if (gap < -.3f || d.magnitude > w.Most || w.Half < 179f && Mathf.Abs(Mathf.DeltaAngle(w.Yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg)) > w.Half) continue; least = Mathf.Min(least, gap / w.Speed); } return least; }
        internal bool Hot(Vector3 at, out Vector3 center, out float radius) { foreach (var t in things) { var g = t as Bang; if (g != null && PitNav.Flat(at - g.At).magnitude < g.Radius + .3f) { center = g.At; radius = g.Radius + .3f; return true; } var p = t as Patch; if (p != null && (p.Kind == PitPatchKind.Fire || p.Kind == PitPatchKind.Shock) && !p.ForFoes && PitNav.Flat(at - p.At).magnitude < p.Radius + .2f) { center = p.At; radius = p.Radius + .2f; return true; } } center = at; radius = 0f; return false; }

        // ---- a ring that runs along the floor: jump
        sealed class Wave : Thing
        {
            internal Vector3 At; internal float Speed, Most, High = .42f, Damage, Push, Yaw, Half = 180f; internal PitPain Pain; internal Color Ink; readonly List<PitBody> hit = new List<PitBody>(); float before; internal bool Hit(PitBody b) { return hit.Contains(b); }
            internal override bool Step(PitRun run, float dt)
            {
                float r = .5f + Age * Speed; foreach (var b in run.Bodies)
                {
                    if (!b.Owned || !b.Standing || hit.Contains(b)) continue; var d = PitNav.Flat(b.Feet - At); float far = d.magnitude; if (far > r + .15f || far < before - .35f || Mathf.Abs(b.Feet.y - At.y) > 2.5f) continue;
                    if (Half < 179f && Mathf.Abs(Mathf.DeltaAngle(Yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg)) > Half) continue; hit.Add(b);
                    if (b.Feet.y - At.y > High * .72f) { run.Dodged(b); continue; } b.Hurt(Damage, At, Pain, d.normalized * Push + Vector3.up * Push * .35f);
                }
                before = r; return r < Most;
            }
            internal override void Draw(PitFx fx)
            {
                float r = .5f + Age * Speed, fade = Mathf.Clamp01((Most - r) / 1.5f); int n = Mathf.Clamp((int)(r * 7f), 18, 44); var ink = Ink; ink.a = .9f * fade; var low = Ink * .7f; low.a = .5f * fade; Vector3 prior = Vector3.zero;
                for (int i = 0; i <= n; i++)
                {
                    float a = (Yaw - Mathf.Min(180f, Half) + 2f * Mathf.Min(180f, Half) * i / n) * Mathf.Deg2Rad; var p = At + new Vector3(Mathf.Sin(a) * r, .02f, Mathf.Cos(a) * r);
                    if (i > 0) { var up = Vector3.up * High * (.8f + .3f * Mathf.Sin(i * 2.4f + Age * 20f)) * fade; fx.Quad(prior, prior + up, p + up, p, PitBit.Band, ink); var inward = (At - p).normalized * .7f; var inPrior = (At - prior).normalized * .7f; fx.Quad(prior, prior + inPrior, p + inward, p, PitBit.Streak, low); }
                    prior = p;
                }
            }
        }
        /// <summary>half: only a slice of the ring, to both sides of yaw (180: all round).</summary>
        internal void Ring(Vector3 at, float speed, float most, float damage, float push, Color ink, PitPain pain = PitPain.Bash, float high = .42f, float yaw = 0f, float half = 180f) { Add(new Wave { At = run.OnFloor(at), Speed = speed, Most = most, Damage = damage, Push = push, Ink = ink, Pain = pain, High = high, Yaw = yaw, Half = half }); }

        // ---- a patch of something on the floor
        sealed class Patch : Thing
        {
            internal Vector3 At; internal float Radius, Life, Rate, tick; internal PitPatchKind Kind; internal bool ForFoes; readonly Dictionary<PitBody, float> due = new Dictionary<PitBody, float>(); float puff;
            internal override bool Step(PitRun run, float dt)
            {
                foreach (var b in run.Bodies)
                {
                    if (!b.Owned || !b.Standing || ForFoes && Kind == PitPatchKind.Fire) continue; if (PitNav.Flat(b.Feet - At).magnitude > Radius || b.Feet.y - At.y > .3f || b.Feet.y - At.y < -.6f) continue;
                    if (Kind == PitPatchKind.Fire || Kind == PitPatchKind.Shock) { float next; due.TryGetValue(b, out next); if (Age >= next) { due[b] = Age + .5f; b.Hurt(Rate * .5f, At, Kind == PitPatchKind.Fire ? PitPain.Fire : PitPain.Shock, Vector3.zero); } }
                    else if (Kind == PitPatchKind.Goo) b.Slow(.25f, .45f); else if (Kind == PitPatchKind.Ink) b.Slow(.25f, .7f); else if (Kind == PitPatchKind.Ice || Kind == PitPatchKind.Grease) run.Slide(b, dt, Kind == PitPatchKind.Ice ? .5f : .85f);
                }
                if ((tick += dt) >= .5f) { tick = 0f; if (Kind == PitPatchKind.Fire && run.Host) foreach (var f in run.Foes) if (!f.Dead && !f.Flying && PitNav.Flat(f.Pos - At).magnitude < Radius + f.Model.Radius * .5f && Mathf.Abs(f.Pos.y - At.y) < .6f) f.Burn(ForFoes ? Rate * .5f : 0f, 1.2f); }
                if (Kind == PitPatchKind.Fire && !run.Quiet && (puff += dt) > .07f) { puff = 0f; var fx = run.Fx; float a = fx.R(0, 6.28f), r = Mathf.Sqrt(fx.R(0, 1)) * Radius; var p = At + new Vector3(Mathf.Sin(a) * r, .05f, Mathf.Cos(a) * r); fx.Burst(PitBit.Drop, p, 1, .2f, fx.R(.18f, .4f), .5f, fx.R(0, 1) < .5f ? new Color(1f, .45f, .08f) : new Color(1f, .8f, .15f), -3.2f, default(Vector3), 1f, .2f); }
                return Age < Life;
            }
            internal override void Draw(PitFx fx)
            {
                float open = Mathf.Min(1f, Age * 5f) * Mathf.Min(1f, (Life - Age) * 1.5f) * Radius; var at = At + Vector3.up * .022f; Color ink = Kind == PitPatchKind.Fire ? new Color(.9f, .25f, .05f, .5f + .1f * Mathf.Sin(Age * 13f)) : Kind == PitPatchKind.Grease ? new Color(.95f, .8f, .3f, .55f) : Kind == PitPatchKind.Ice ? new Color(.6f, .92f, 1f, .6f) : Kind == PitPatchKind.Ink ? new Color(.08f, .05f, .14f, .85f) : Kind == PitPatchKind.Goo ? new Color(.5f, .95f, .2f, .65f) : new Color(.7f, .5f, 1f, .5f);
                float turn = At.x * 7.3f + At.z * 3.1f; Vector3 x = new Vector3(Mathf.Cos(turn), 0, Mathf.Sin(turn)) * open, z = new Vector3(-Mathf.Sin(turn), 0, Mathf.Cos(turn)) * open; fx.Quad(at - x - z, at - x + z, at + x + z, at + x - z, PitBit.Puff, ink);
            }
        }
        internal void Pool(PitPatchKind kind, Vector3 at, float radius, float seconds, float damagePerSecond = 0f, bool forFoes = false)
        {
            int same = 0; Thing oldest = null; foreach (var t in things) { var p = t as Patch; if (p != null) { same++; if (oldest == null || t.Age > oldest.Age) oldest = t; } } if (same >= 24) things.Remove(oldest);
            Add(new Patch { Kind = kind, At = run.OnFloor(at), Radius = radius, Life = seconds, Rate = damagePerSecond, ForFoes = forFoes });
        }

        // ---- something about to blow
        sealed class Bang : Thing
        {
            internal Vector3 At; internal float Radius, Delay, Damage, Push; internal PitPain Pain; internal Color Ink; internal PitFx.Mark Mark; internal Action<Vector3> After; internal string Sound; internal PitRun Air;
            internal override void Draw(PitFx fx) { if (Air != null) Closing(fx, Air, At, Radius, Age / Delay, Age); }
            internal override bool Step(PitRun run, float dt)
            {
                if (Age < Delay) return true; run.Boom(At, Radius, Ink, Sound);
                foreach (var b in run.Bodies)
                {
                    if (!b.Owned || !b.Standing) continue; Vector3 on; float d = Mathf.Max(0f, b.Miss(At, At, out on) - PitBody.Thick); if (d > Radius) continue; if (!run.Floor.Clear(At + Vector3.up * .3f, b.Chest)) continue;
                    b.Hurt(Damage * Mathf.Lerp(1f, .45f, d / Radius), At, Pain, (PitNav.Flat(b.Chest - At).normalized + Vector3.up * .4f) * Push);
                }
                After?.Invoke(At); return false;
            }
        }
        /// <summary>Something that goes off in the air, where a mark on the floor tells nobody anything: a bright ring closes on a second one, and when they meet, it goes off. For whoever flies, floats or hangs on a wall (0.5.0, playtest of Dec 24: bosses could not reach a flyer).</summary>
        internal void Burst(Vector3 at, float radius, float delay, float damage, float push, PitPain pain, Color ink, string sound = "boom") { Add(new Bang { At = at, Radius = radius, Delay = delay, Damage = damage, Push = push, Ink = ink, Pain = pain, Sound = sound, Air = run }); if (!run.Quiet) run.Sound.Play("glint_red", at, .7f); }
        /// <summary>How much of a round mark may stand before the eyes: all of it from outside, nothing of it once one is in it (a red wall before the face says nothing and is no fun in a headset).</summary>
        internal static float Clear(PitRun run, Vector3 at, float radius) { return Mathf.Clamp01(((at - run.Eye).magnitude - radius * .95f) / (radius * 1.3f)); }
        static Color Thin(Color c, float share) { c.a *= share; return c; }
        static void Closing(PitFx fx, PitRun run, Vector3 at, float radius, float k, float age)
        {
            float clear = Clear(run, at, radius), near = 1f - Mathf.Clamp01(((at - run.Eye).magnitude - radius * .95f) / (radius * .45f)); if (near > .02f)
            {
                // Inside: the same two rings lie flat round one, below the hips: clear of what one aims at.
                float now = Mathf.Clamp01(k); var mid = new Vector3(at.x, run.Eye.y - 1.35f, at.z); Vector3 e = Vector3.right, n = Vector3.forward; Facing(fx, mid, e, n, radius * 1.05f, PitBit.Ring, new Color(1f, .85f, .3f, .9f * near)); Facing(fx, mid, e, n, radius * Mathf.Lerp(2.3f, 1f, now), PitBit.Ring, new Color(1f, .2f, .18f, near));
            }
            if (clear <= .02f) return;
            var gaze = run.Gaze;
            k = Mathf.Clamp01(k); float r = radius * Mathf.Lerp(2.3f, 1f, k), blink = .75f + .25f * Mathf.Sin(age * (14f + 26f * k)); Vector3 x = gaze * Vector3.right, y = gaze * Vector3.up; float far = Clear(run, at, r); /* the big one that closes: gone sooner, it is wider than the circle */
            Facing(fx, at, x, y, radius * 1.02f, PitBit.Disc, Thin(new Color(1f, .12f, .2f, .10f + .28f * k), clear * clear)); Facing(fx, at, x, y, radius * 1.08f, PitBit.Ring, Thin(new Color(1f, .85f, .3f, blink), clear)); Facing(fx, at, x, y, r * 1.06f, PitBit.Ring, Thin(new Color(1f, 1f, 1f, .5f + .5f * k), far)); Facing(fx, at, x, y, r, PitBit.Ring, Thin(new Color(1f, .25f, .2f, .8f + .2f * k), far)); Facing(fx, at, x, y, radius * .55f * (.7f + .3f * blink), PitBit.Star, Thin(new Color(1f, .9f, .4f, .35f + .6f * k), clear));
        }
        static void Facing(PitFx fx, Vector3 at, Vector3 x, Vector3 y, float r, PitBit cell, Color ink) { fx.Quad(at - (x + y) * r, at + (y - x) * r, at + (x + y) * r, at + (x - y) * r, cell, ink); }
        /// <summary>For simulated players who fly: the burst that would hit them if they go on like this, and which way it goes past.</summary>
        internal object BurstFor(PitBody b, Vector3 going, out Vector3 away)
        {
            away = Vector3.zero; foreach (var t in things) { var g = t as Bang; if (g == null || g.Air == null) continue; var there = b.Chest + going * (g.Delay - g.Age) - g.At; if (there.magnitude > g.Radius + 1f) continue; var side = there - (going.sqrMagnitude > 1f ? Vector3.Project(there, going) : Vector3.zero); away = side.sqrMagnitude > .04f ? side.normalized : Vector3.up; return g; } return null;
        }
        internal void Blast(Vector3 at, float radius, float delay, float damage, float push, Color ink, PitPain pain = PitPain.Bash, bool warn = true, Action<Vector3> after = null, string sound = "boom")
        {
            var b = new Bang { At = at, Radius = radius, Delay = delay, Damage = damage, Push = push, Ink = ink, Pain = pain, After = after, Sound = sound }; if (warn && delay > .1f) b.Mark = run.Fx.Warn(run.OnFloor(at), radius, delay, new Color(1f, .25f, .15f)); Add(b);
        }
    }
}
#endif
