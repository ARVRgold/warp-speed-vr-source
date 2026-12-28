#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor3(Dictionary<string, Func<PitBrain>> table)
        {
            table["yesman"] = () => new Brains.YesMan(); table["staplegator"] = () => new Brains.StapleGator(); table["copycat"] = () => new Brains.CopyCat(); table["groupie"] = () => new Brains.Groupie();
            table["spindoctor"] = () => new Brains.SpinDoctor(); table["talkinghead"] = () => new Brains.TalkingHead(); table["tapeworm"] = () => new Brains.TapeWorm(); table["loanshark"] = () => new Brains.LoanShark(); table["boybanned"] = () => new Brains.BoyBanned(); table["mrtick"] = () => new Brains.MrTick();
            table["subwoofer"] = () => new Brains.Subwoofer(); table["bouncer"] = () => new Brains.Bouncer(); table["levels"] = () => new Brains.Levels(); table["ghostwriter"] = () => new Brains.GhostWriter(); table["cease"] = () => new Brains.Cease(); table["desist"] = () => new Brains.Desist(); table["hush"] = () => new Brains.Hush(); table["bighush"] = () => new Brains.BigHush();
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What DEAD AIR throws. All in one place, so every machine numbers them the same.</summary>
    internal static class DeadShots
    {
        internal static readonly Color Acid = new Color(.72f, 1f, .2f), Violet = new Color(.62f, .4f, 1f), Paper = new Color(.96f, .97f, 1f), Warm = new Color(1f, .74f, .32f), Blue = new Color(.3f, .6f, 1f), Red = new Color(1f, .28f, .3f), Gold = new Color(1f, .82f, .25f);
        internal static readonly PitShotKind Plane = new PitShotKind("paperplane") { Speed = 7f, Damage = 7f, Radius = .18f, Homing = 84f, Life = 4.2f, Spin = 0f, Tumble = false, Push = 1.2f, Ink = Paper, Sound = "shot_wall" };
        internal static readonly PitShotKind Staple = new PitShotKind("staple") { Speed = 12.5f, Damage = 4f, Radius = .08f, Life = 2f, Push = .8f, Ink = new Color(.8f, .86f, .95f), Spin = 900f };
        internal static readonly PitShotKind Needle = new PitShotKind("needle") { Speed = 9.5f, Damage = 7f, Radius = .09f, Life = 2.4f, Push = 1f, Ink = Acid, Tumble = false, Spin = 0f, Pain = PitPain.Cut };
        internal static readonly PitShotKind Tape = new PitShotKind("tapeball") { Speed = 12f, Damage = 2f, Radius = .16f, Life = 1.6f, Push = 0f, Ink = new Color(.42f, .3f, .55f), Pain = PitPain.Goo, Landed = (run, s, b) => { if (b != null && s.By != null && !s.By.Dead) run.Grab(b, new PitGrip { By = s.By, Point = "mouth", Strength = 42f, Pull = 3.4f, Near = .9f, Damage = 2f, Every = 1f, Most = 4.2f, Pain = PitPain.Goo }); } };
        internal static readonly PitShotKind Point = new PitShotKind("pointbeam") { Speed = 15f, Damage = 6f, Radius = .13f, Life = 1.4f, Push = 1.5f, Ink = new Color(1f, .35f, .8f), Tumble = false, Spin = 0f, Pain = PitPain.Shock };
        internal static readonly PitShotKind Level = new PitShotKind("equalizer") { Speed = 10.5f, Damage = 5f, Radius = .16f, Life = 2f, Push = 1.2f, Ink = Acid, Pain = PitPain.Noise };
        internal static readonly PitShotKind Papers = new PitShotKind("legalpaper") { Speed = 9f, Damage = 5f, Radius = .16f, Life = 2f, Push = 1.4f, Ink = Paper, Pain = PitPain.Cut, Spin = 700f };
    }

    /// <summary>What all brains of DEAD AIR share: the music's clock, which part was hit, marks on the floor that last as long as the warning.</summary>
    internal abstract class DeadBrain : PitBrain
    {
        // ---- the beat
        internal static double BeatOf(PitRun run) { return run.Score != null ? run.Score.Beat : run.Clock * 2.0; }
        internal static float BeatLong(PitRun run) { return run.Score != null ? run.Score.BeatSeconds : .5f; }
        protected double Beat { get { return BeatOf(Run); } }
        protected float BeatSeconds { get { return BeatLong(Run); } }
        /// <summary>The next crossing of so many beats that is at least some seconds away.</summary>
        protected double Next(int every, float away = 0f) { return Math.Ceiling((Beat + away / BeatSeconds) / every + 1e-6) * every; }
        protected float Until(double beat) { return (float)(beat - Beat) * BeatSeconds; }
        /// <summary>Waits for a beat; a new song starts its count again, so never longer than it looked at first.</summary>
        protected IEnumerator Till(double beat, float early = 0f, bool look = true) { float most = Until(beat) - early + .1f; for (float t = 0f; t < most && Until(beat) > early; t += Dt) { if (look && T != null) Me.Face(T.Feet); yield return null; } }
        protected float EventAt(string clip, string e, float otherwise = .2f) { int c = Me.Model.Clip(clip); return c < 0 ? otherwise : Me.Model.Clips[c].EventAt(e, otherwise); }
        /// <summary>Warning and blow so that the blow lands on that beat.</summary>
        protected IEnumerator StrikeOn(string name, double beat, bool stoppable = true, bool follow = true, string e = "strike", float glide = 0f, float pace = 1.6f)
        {
            int c = Me.Model.Clip("tell_" + name); float hit = EventAt("do_" + name, e), want = Mathf.Max(.3f, Until(beat) - hit); if (c >= 0) Me.Act("tell_" + name, Me.Model.Clips[c].Seconds / want, true, T != null ? T.Chest : Me.Aim); bool shown = false;
            for (float t = 0f; t < want; t += Dt) { if (follow && T != null && t < want - .22f) Me.Face(T.Feet); if (glide > 0f && t < want - .16f && Far > glide) Me.Walk(Goal, pace); if (!shown && t > want - .3f) { shown = true; Run.Glint(Me, null, stoppable); } yield return null; }
            yield return Do("do_" + name, 1f, T == null ? Me.Aim : e == "fire" ? Ahead(13f, 1.1f) : T.Chest);
        }
        /// <summary>Host: big ones do not end up inside a wall, however they are shoved.</summary>
        protected void KeepIn() { if (!Run.Host || Me.Dead || Me.Is(PitMood.Air | PitMood.Hidden)) return; var h = Hall; float m = Mathf.Min(1f, Me.Radius * .85f); float x = Mathf.Clamp(Me.Pos.x, h.min.x + m, h.max.x - m), z = Mathf.Clamp(Me.Pos.z, h.min.z + m, h.max.z - m); if (Mathf.Abs(x - Me.Pos.x) + Mathf.Abs(z - Me.Pos.z) > .01f && Run.Floor.Nav.Walkable(new Vector3(x, Me.Pos.y, z), 1f)) Me.Pos = new Vector3(x, Me.Pos.y, z); }

        // ---- clips
        protected IEnumerator Loop(string clip, float seconds, bool look = true, float rate = 1f) { Me.Act(clip, rate, true); for (float t = 0f; t < seconds; t += Dt) { if (look && T != null) Me.Face(T.Feet); yield return null; } Me.Rest(); }
        protected bool Doing(string clip) { return Me.Rig.Action == clip; }
        protected bool Attacking { get { var a = Me.Rig.Action; return a != null && (a.StartsWith("tell_", StringComparison.Ordinal) || a.StartsWith("do_", StringComparison.Ordinal)); } }
        int marked = -1; float markTime;
        /// <summary>For Frame: true once at the start of every showing of this clip (when its length is known).</summary>
        protected bool Starts(string clip) { int c = Me.Rig.ActionIndex; if (c < 0) { marked = -1; return false; } if (Me.Rig.Action != clip) { if (marked == Me.Model.Clip(clip)) marked = -1; return false; } bool again = marked == c && Me.Rig.ActionTime < markTime - .05f; markTime = Me.Rig.ActionTime; if (marked == c && !again) return false; marked = c; return true; }

        // ---- which part was hit
        int struck = -1; float struckAt = -1f; PitHitKind struckKind;
        internal override PitHitKind Skin(int shape, PitHitKind kind) { kind = Hide(shape, base.Skin(shape, kind)); struck = shape; struckAt = Run.Clock; struckKind = kind; return kind; }
        protected virtual PitHitKind Hide(int shape, PitHitKind kind) { return kind; }
        /// <summary>Did the hit that is being counted now land on a weak spot? The striker's machine knows the shape, for friends the place decides.</summary>
        protected bool OnWeak(Vector3 at)
        {
            if (struck >= 0 && Mathf.Abs(Run.Clock - struckAt) < .001f) return struckKind == PitHitKind.Weak; for (int i = 0; i < Me.Model.Hits.Length; i++) { if (Me.Model.Hits[i].Kind != PitHitKind.Weak) continue; var c = Me.ShapeCollider(i); if (c != null && c.enabled && (c.ClosestPoint(at) - at).sqrMagnitude < .012f) return true; } return false;
        }

        // ---- places
        protected float Ground { get { float y; return Run.Floor.Nav.Floor(Me.Pos, out y) ? y : Run.OnFloor(Me.Pos).y; } }
        protected Bounds Hall { get { var r = Me.Room >= 0 && Me.Room < Run.Floor.Rooms.Count ? Run.Floor.Rooms[Me.Room] : Run.Floor.Rooms[0]; foreach (var b in r.Boxes) if (b.Contains(new Vector3(Me.Pos.x, b.center.y, Me.Pos.z))) return b; return r.Boxes[0]; } }
        /// <summary>A spot some meters round somebody where one can stand and see him; angle 0 = in front of his nose.</summary>
        protected bool SpotRound(PitBody b, float far, float angle, out Vector3 at)
        {
            var look = PitNav.Flat(b.Look); if (look.sqrMagnitude < .01f) look = Vector3.forward; look.Normalize(); at = Me.Pos; for (int i = 0; i < 9; i++) { float a = angle + (i + 1) / 2 * 27f * (i % 2 == 0 ? 1f : -1f); var p = b.Feet + Quaternion.Euler(0, a, 0) * look * far; p.y = b.Feet.y; int n = Run.Floor.Nav.Node(p, 1.2f); if (n < 0) continue; p = Run.Floor.Nav.Place(n); if (Me.Room >= 0 && Run.Floor.RoomAt(p) != Me.Room || !Run.Floor.Clear(p + Vector3.up, b.Chest)) continue; at = p; return true; } return false;
        }
        protected bool Tell(int word, PitBody from) { if (Run.Host) { Heard(word, from); return true; } Run.Net?.Word(Me, word); return false; }
        protected bool Grips { get { foreach (var b in Run.Bodies) if (b.Grip != null && b.Grip.By == Me) return true; return false; } }
        protected static Color Fade(Color c, float a) { c.a = a; return c; }
        /// <summary>From how far off its nose does this body attack? 0 = face to face, 180 = from behind.</summary>
        protected float Aside(PitBody by) { return by == null ? 0f : Vector3.Angle(Me.Front, PitNav.Flat(by.Feet - Me.Pos)); }
    }

    /// <summary>A line of light (or sound) that runs outward from one point as a slice of a circle, low (jump) or at head height (duck). Every machine runs its own and judges its own player.</summary>
    internal sealed class DeadArcs
    {
        struct Arc { public Vector3 At; public float Yaw, Half, Speed, Most, Age, Damage, Push; public bool On, Low, Wall; public Color Ink; public PitPain Pain; public int Hit; }
        readonly PitFoe me; readonly Arc[] arcs = new Arc[5]; readonly Action<PitFx> draw; internal DeadArcs(PitFoe me) { this.me = me; if (!me.Run.Quiet) { draw = Draw; me.Run.Fx.Extra += draw; } }
        internal void Gone() { if (draw != null) me.Run.Fx.Extra -= draw; }
        internal void Clear() { for (int i = 0; i < arcs.Length; i++) arcs[i].On = false; }
        /// <summary>wall: too high to jump and too low to duck, but it stops at walls and furniture.</summary>
        internal void Add(Vector3 at, float yaw, float half, float speed, float most, float damage, bool low, Color ink, float push = 4f, PitPain pain = PitPain.Noise, bool wall = false) { int k = 0; for (int i = 0; i < arcs.Length; i++) { if (!arcs[i].On) { k = i; break; } if (arcs[i].Age > arcs[k].Age) k = i; } arcs[k] = new Arc { On = true, At = at, Yaw = yaw, Half = half, Speed = speed, Most = most, Damage = damage, Low = low, Ink = ink, Push = push, Pain = pain, Wall = wall }; }
        static bool Within(ref Arc a, Vector3 d) { return d.magnitude < .8f || Mathf.Abs(Mathf.DeltaAngle(a.Yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg)) < a.Half; }
        internal void Step(float dt)
        {
            for (int i = 0; i < arcs.Length; i++)
            {
                if (!arcs[i].On) continue; float before = arcs[i].Age * arcs[i].Speed; arcs[i].Age += dt; float r = arcs[i].Age * arcs[i].Speed; if (r > arcs[i].Most) { arcs[i].On = false; continue; }
                foreach (var b in me.Run.Bodies)
                {
                    if (!b.Owned || !b.Standing || (arcs[i].Hit & 1 << b.Index) != 0) continue; var d = PitNav.Flat(b.Feet - arcs[i].At); float far = d.magnitude; if (far > r + .12f || far < before - .3f || !Within(ref arcs[i], d) || Mathf.Abs(b.Feet.y - arcs[i].At.y) > 2.2f) continue; arcs[i].Hit |= 1 << b.Index;
                    if (arcs[i].Wall ? !me.Run.Floor.Clear(arcs[i].At + Vector3.up * .9f, b.Chest) : arcs[i].Low ? b.Feet.y - arcs[i].At.y > .26f : b.Head.y - arcs[i].At.y < 1.3f) { me.Run.Dodged(b); continue; }
                    if (b.Hurt(arcs[i].Damage, arcs[i].At, arcs[i].Pain, (d.normalized + Vector3.up * .3f) * arcs[i].Push) > 0f && !me.Run.Quiet) me.Run.Fx.Hit(b.Chest, .5f, arcs[i].Ink);
                }
            }
        }
        internal float Due(PitBody b, out bool low) { low = true; float least = 99f; for (int i = 0; i < arcs.Length; i++) { if (!arcs[i].On || arcs[i].Wall || (arcs[i].Hit & 1 << b.Index) != 0) continue; var d = PitNav.Flat(b.Feet - arcs[i].At); float due = (d.magnitude - arcs[i].Age * arcs[i].Speed) / arcs[i].Speed; if (due < -.05f || due >= least || d.magnitude > arcs[i].Most || !Within(ref arcs[i], d)) continue; least = due; low = arcs[i].Low; } return least; }
        void Draw(PitFx fx)
        {
            for (int i = 0; i < arcs.Length; i++)
            {
                if (!arcs[i].On) continue; float r = Mathf.Max(.3f, arcs[i].Age * arcs[i].Speed), fade = Mathf.Clamp01((arcs[i].Most - r) / 1.5f), y = arcs[i].Wall ? .1f : arcs[i].Low ? .06f : 1.34f, tall = arcs[i].Wall ? 1.7f : .24f; int n = Mathf.Clamp((int)(arcs[i].Half * r * .035f), 6, 26); var ink = arcs[i].Ink; ink.a = (arcs[i].Wall ? .55f : 1f) * fade; var glow = arcs[i].Ink; glow.a = .35f * fade; var white = new Color(1f, 1f, 1f, .9f * fade); Vector3 prior = Vector3.zero, priorIn = Vector3.zero;
                for (int k = 0; k <= n; k++) { float a = (arcs[i].Yaw - arcs[i].Half + 2f * arcs[i].Half * k / n) * Mathf.Deg2Rad; var way = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); var p = arcs[i].At + way * r + Vector3.up * y; var back = arcs[i].At + way * Mathf.Max(0f, r - (arcs[i].Wall ? .5f : 1.3f)) + Vector3.up * y; if (k > 0) { var up = Vector3.up * tall; fx.Quad(prior, prior + up, p + up, p, PitBit.Band, ink); if (!arcs[i].Wall) fx.Quad(prior + up * .3f, prior + up * .6f, p + up * .6f, p + up * .3f, PitBit.Band, white); fx.Quad(priorIn, prior, p, back, PitBit.Streak, glow); } prior = p; priorIn = back; }
            }
        }
    }
}
#endif
