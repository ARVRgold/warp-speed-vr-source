#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal sealed partial class PitSound
    {
        /// <summary>Floor 6: 0 is bone dry, as everything in THE PIT always was. When THE ECHO is free (about .6) every noise comes back three times, softer each time and a little farther away.</summary>
        internal float Echo; struct Answer { public AudioClip Clip; public Vector3 At; public float Loud, Range, Due; public bool Flat; } readonly List<Answer> answers = new List<Answer>();
        void Later(AudioClip clip, Vector3 at, float loud, float range, bool flat)
        {
            if (answers.Count > 30) return; var away = Ear == null ? Vector3.up : (at - Ear.position).normalized; float now = Time.unscaledTime; for (int i = 1; i <= 3; i++) { float k = loud * Echo * Mathf.Pow(.52f, i - 1); if (k < .04f) break; answers.Add(new Answer { Clip = clip, At = at + away * (3f * i), Loud = k, Range = range + 6f * i, Due = now + .34f * i, Flat = flat }); }
        }
        void Echoes()
        {
            if (answers.Count == 0) return; if (Echo <= 0f) { answers.Clear(); return; } float now = Time.unscaledTime; for (int i = answers.Count - 1; i >= 0; i--)
            {
                var a = answers[i]; if (a.Due > now) continue; answers.RemoveAt(i); if (a.Clip == null || now - a.Due > .3f) continue; Voice free = null; foreach (var v in voices) if (!v.Source.isPlaying) { free = v; break; } if (free == null) continue;
                free.Weight = a.Loud * .3f; free.Raw = a.Loud; free.On = null; var s = free.Source; s.Stop(); s.transform.position = a.At; s.clip = a.Clip; s.spatialBlend = a.Flat ? 0f : 1f; s.maxDistance = a.Range; s.volume = Mathf.Clamp01(a.Loud * Volume); s.pitch = 1f; s.Play();
            }
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>ECHO GUN: chrome and orange, two horns. A battery of 24 shots; whatever it hits rings again .35 s later on the next foe within five meters, and once more on the one after that.</summary>
    internal sealed class EchoGun : PitTool
    {
        const int Most = 24; const float Every = .32f, Damage = 45f, Far = 30f, Round = 5f, Wait = .35f; static readonly Color ink = new Color(1f, .62f, .18f), pale = new Color(1f, .95f, .8f); static readonly float[] Share = { 1f, .6f, .35f };
        sealed class Ring { public Vector3 At; public int Step; public float Due; public readonly List<object> Had = new List<object>(); } readonly List<Ring> rings = new List<Ring>(); int left = Most; float rest, lit; Vector3 to;
        internal override string Label { get { return "ECHO GUN"; } } internal override string Detail { get { return left > 0 ? left + " / 24" : "NEEDS A BOX"; } } internal override int Count { get { return left; } } internal override bool Refill() { if (left >= Most) return false; left = Most; return true; } internal override bool Using { get { return lit > 0f; } }
        Vector3 Muzzle { get { Vector3 at; return Rig != null && Rig.TryPoint("muzzle", out at) ? at : At(0f, .06f, .34f); } }
        protected override void Use(float dt)
        {
            rest -= dt; lit -= dt; Echoes(); if (H.TriggerDown && left <= 0) { Run.Sound.Play("dry", H.At, .6f); return; } if (H.Trigger < .55f || rest > 0f || left <= 0) return; rest = Every; left--; lit = .14f; var from = Muzzle; var way = H.Forward; to = from + way * Far; RaycastHit wall; if (Physics.Linecast(from, to, out wall, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { to = wall.point; Run.WallHit?.Invoke(wall.collider, Damage); }
            var f = Run.FoeOnWay(from, to, .16f, null); Rig?.Play("fire"); Run.Sound.Play("echogun_fire", from, 1f); PitSelf.Buzz(Hand, .8f, .08f); if (f != null) { Vector3 at; int shape = f.ShapeOnWay(from, to, .16f, out at); if (shape < 0) at = f.Middle; Run.Strike(f, shape, Damage, at, way, Me, 2.5f, PitPain.Shot, .3f); to = at; var r = new Ring { At = f.Middle, Step = 1, Due = Clock + Wait }; r.Had.Add(f); rings.Add(r); } else if (!Run.Quiet) Run.Fx.Pop(PitBit.Ring, to, .1f, .7f, .25f, ink); if (!Run.Quiet) Beam(Run, from, to);
        }
        /// <summary>The bill of the shots before: also while the gun is on your back.</summary>
        internal override void Rest(float dt) { base.Rest(dt); rest -= dt; lit = 0f; Echoes(); }
        void Echoes()
        {
            for (int i = rings.Count - 1; i >= 0; i--)
            {
                var r = rings[i]; if (Clock < r.Due) continue; PitFoe next = null; float least = Round; foreach (var f in Run.Foes) { if (!f.Targetable || r.Had.Contains(f)) continue; float d = Vector3.Distance(f.Middle, r.At) - f.Radius; if (d < least) { least = d; next = f; } } if (next == null) { if (!Run.Quiet) Run.Fx.Pop(PitBit.Ring, r.At, .4f, 2.4f, .4f, Fade(ink, .5f)); rings.RemoveAt(i); continue; }
                var at = next.Middle; if (!Run.Quiet) { Arc(Run.Fx, r.At, at, r.Step); Run.Fx.Pop(PitBit.Ring, at, .2f, 1.6f, .3f, ink); Run.Sound.Play("echogun_echo", at, r.Step == 1 ? .9f : .6f); } Run.Strike(next, -1, Damage * Share[r.Step], at, (at - r.At).normalized, Me, 1.5f, PitPain.Shot, .15f); r.Had.Add(next); r.At = at; r.Due = Clock + Wait; if (++r.Step >= Share.Length) rings.RemoveAt(i);
            }
        }
        static Color Fade(Color c, float a) { c.a = a; return c; } static void Arc(PitFx fx, Vector3 a, Vector3 b, int step) { var up = Vector3.up * (.5f + .12f * Vector3.Distance(a, b)); var was = a; for (int i = 1; i <= 7; i++) { float k = i / 7f; var p = Vector3.Lerp(a, b, k) + up * (4f * k * (1f - k)); fx.Line(was, p, step == 1 ? .12f : .07f, .26f, ink); was = p; } }
        /// <summary>Rings that run along a line, wider toward the end: a sound one can see.</summary>
        static void Beam(PitRun run, Vector3 from, Vector3 to) { float far = Vector3.Distance(from, to); run.Fx.Pop(PitBit.Star, from, .3f, .12f, .09f, pale); run.Fx.Line(from, to, .07f, .13f, ink); run.Fx.Line(from, to, .03f, .1f, pale); int n = Mathf.Clamp((int)(far / 1.3f), 2, 12); for (int i = 1; i <= n; i++) { float k = i / (float)n; run.Fx.Pop(PitBit.Ring, Vector3.Lerp(from, to, k), .08f + .05f * i * k, .2f + .3f * k, .16f + .1f * k, Fade(ink, .8f)); } run.Fx.Pop(PitBit.Star, to, .5f, .2f, .14f, pale); }
        /// <summary>A friend fired: to look at only.</summary>
        internal static void Friend(PitRun run, Vector3 at, Quaternion turn) { var from = at + turn * new Vector3(0f, .06f, .34f); var to = from + turn * Vector3.forward * 22f; RaycastHit wall; if (Physics.Linecast(from, to, out wall, run.Floor.Mask, QueryTriggerInteraction.Ignore)) to = wall.point; Beam(run, from, to); run.Sound.Play("echogun_fire", from, .7f); }
    }

    /// <summary>A round of drinks: squeeze, swing, let go. They never run out, it is a bar.</summary>
    internal sealed class Drinks : PitTool
    {
        static readonly PitShotKind Glass = new PitShotKind("barglass") { Prop = "drink", Speed = 14f, Fall = 3f, Damage = 52f, Radius = .22f, Life = 3f, Spin = 500f, Tumble = true, Ink = new Color(1f, .5f, .7f), Pain = PitPain.Bash, Push = 3f, Sound = "glass_crack" };
        readonly LetGo hold = new LetGo(); float next; internal override string Label { get { return "DRINKS"; } } internal override string Detail { get { return "SQUEEZE, SWING, LET GO"; } }
        protected override void Use(float dt)
        {
            next -= dt; if (Rig != null) { Rig.Root.SetPositionAndRotation(At(0f, -.05f, 0f), H.Turn); if (Rig.Root.gameObject.activeSelf != next <= 0f) Rig.Root.gameObject.SetActive(next <= 0f); } bool go = hold.Step(H); if (next > 0f) return;
            if (go && H.V.magnitude >= 1.4f) { hold.Thrown(); var way = H.V.normalized; var f = Run.NearestFoe(H.At, 18f, way, 16f); if (f != null) way = PitShots.Lob(H.At, f.Middle, Glass.Speed, Run.Water.Space ? 0f : Glass.Fall).normalized; var s = Run.Shots.Throw(Glass, H.At, way * Glass.Speed, Me); Run.Net?.ShotReturned(s); next = .4f; Run.Sound.Play("record_throw", H.At, .8f); PitSelf.Buzz(Hand, .5f, .05f); return; }
            Sweep(At(0f, 0f, .02f), At(0f, .28f, .06f), .1f, 2.2f, v => 26f, 3f, .3f, PitPain.Bash);
        }
        internal override void Show(bool on) { base.Show(on); hold.Forget(); }
    }
}
#endif
