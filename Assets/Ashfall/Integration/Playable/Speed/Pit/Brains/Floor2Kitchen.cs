#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor2(Dictionary<string, Func<PitBrain>> table)
        {
            table["sunnyside"] = () => new Brains.SunnySide(); table["popper"] = () => new Brains.Popper(); table["knifeblock"] = () => new Brains.KnifeBlock(); table["hotdog"] = () => new Brains.HotDog(); table["icescream"] = () => new Brains.IceScream();
            table["coldsnap"] = () => new Brains.ColdSnap(); table["icecube"] = () => new Brains.IceCube(); table["nigiri"] = () => new Brains.Nigiri(); table["wokstar"] = () => new Brains.WokStar(); table["calamari"] = () => new Brains.Calamari(); table["tentacle"] = () => new Brains.Tentacle();
            table["silverservice"] = () => new Brains.SilverService(); table["discjockey"] = () => new Brains.DiscJockey(); table["colonelkernel"] = () => new Brains.ColonelKernel(); table["kernel"] = () => new Brains.Kernel(); table["hothead"] = () => new Brains.HotHead(); table["wobble"] = () => new Brains.Wobble(); table["smoothie"] = () => new Brains.Smoothie(); table["pinch"] = () => new Brains.Pinch();
            table["cordonbleugh"] = () => new Brains.CordonBleugh(); table["cb_arm"] = () => new Brains.ChefArm(); foreach (string arm in Brains.CordonBleugh.Arms) { table[arm] = () => new Brains.ChefArm(); if (arm.Length > 6) { PitSound.Like[arm + "_hurt"] = "cb_arm_hurt"; PitSound.Like[arm + "_die"] = "cb_arm_die"; } }
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What the kitchen throws. All in one place, so every machine numbers them alike.</summary>
    internal static class Dish
    {
        internal static readonly PitShotKind Toast = new PitShotKind("toast") { Speed = 10f, Damage = 8f, Radius = .15f, Push = 1.5f, Spin = 720f, Ink = new Color(1f, .72f, .3f), Life = 3f, Landed = (r, s, b) => Fed(r, s, 42f) };
        internal static readonly PitShotKind Knife = new PitShotKind("knife") { Speed = 12.5f, Damage = 11f, Radius = .09f, Push = 1f, Tumble = false, Spin = 0f, Sticks = true, Life = 9f, Pain = PitPain.Cut, Ink = new Color(.8f, .95f, 1f), Sound = "cleaver_stick", Landed = (r, s, b) => Fed(r, s, 30f) };
        internal static readonly PitShotKind Scoop = new PitShotKind("scoop") { Speed = 4.6f, Damage = 9f, Radius = .26f, Homing = 34f, Push = 1f, Spin = 160f, Life = 4.2f, Pain = PitPain.Ice, Ink = new Color(.6f, .95f, 1f), Trail = PitBit.Puff, Landed = (r, s, b) => { Fed(r, s, 30f); if (!s.Friendly && b == null) r.Hazards.Pool(PitPatchKind.Ice, s.At, .7f, 4f); } };
        internal static readonly PitShotKind Pudding = new PitShotKind("pudding") { Speed = 9f, Fall = 8f, Damage = 6f, Splash = 1.9f, SplashDamage = 14f, Radius = .2f, Push = 5f, Spin = 200f, Ink = new Color(1f, .82f, .35f), Life = 4f, Landed = (r, s, b) => Fed(r, s, 70f) };
        internal static readonly PitShotKind Slice = new PitShotKind("slice") { Speed = 9.5f, Damage = 10f, Radius = .2f, Push = 2f, Returns = true, Tumble = false, Spin = 900f, Life = 3.2f, Ink = new Color(1f, .6f, .2f), Pain = PitPain.Cut };
        internal static readonly PitShotKind Olive = new PitShotKind("olive") { Speed = 7.5f, Damage = 6f, Radius = .1f, Bounces = 1, Life = 2.4f, Ink = new Color(.65f, .85f, .25f) };
        internal static readonly PitShotKind Popcorn = new PitShotKind("popcorn") { Speed = 9f, Damage = 7f, Radius = .11f, Bounces = 1, Life = 2f, Ink = new Color(1f, .93f, .7f) };
        internal static readonly PitShotKind Ink = new PitShotKind("inkblob") { Speed = 11f, Fall = 6f, Damage = 8f, Radius = .24f, Push = 1f, Pain = PitPain.Ink, Life = 4f, Ink = new Color(.25f, .15f, .4f), Landed = (r, s, b) => { Fed(r, s, 40f); if (!s.Friendly) { if (b != null) b.InkFor = Mathf.Max(b.InkFor, 4f); else r.Hazards.Pool(PitPatchKind.Ink, s.At, 1f, 7f); } } };
        internal static readonly PitShotKind Fruit = new PitShotKind("fruit") { Speed = 10f, Fall = 3f, Damage = 7f, Radius = .15f, Push = 1.5f, Life = 3.5f, Ink = new Color(1f, .35f, .5f), Landed = (r, s, b) => Fed(r, s, 36f) };
        internal static readonly PitShotKind Wok = new PitShotKind("wok") { Speed = 12.5f, Damage = 14f, Radius = .38f, Push = 5f, Returns = true, Tumble = false, Spin = 1000f, Life = 1.95f /* out and back between his throw and his catch */, Ink = new Color(.85f, .55f, .35f), Pain = PitPain.Cut, Sound = "pan_return" };
        internal static readonly PitShotKind Meatball = new PitShotKind("meatball") { Speed = 10f, Fall = 9f, Damage = 8f, Splash = 1.6f, SplashDamage = 12f, Radius = .26f, Push = 5f, Life = 4f, Ink = new Color(.9f, .4f, .2f), Landed = (r, s, b) => Fed(r, s, 60f) };
        internal static readonly PitShotKind Egg = new PitShotKind("sunnyside") { Prop = "", Speed = 13f, Fall = 5f, Damage = 28f, Radius = .22f, Push = 4f, Life = 2f, Ink = new Color(1f, .8f, .2f), Sound = "sunnyside_die" };
        internal static readonly PitShotKind Tink = new PitShotKind("tink") { Prop = "", Speed = 15f, Damage = 4f, Radius = .06f, Push = .5f, Life = 1.5f, Ink = new Color(1f, .95f, .7f), Stoppable = false };

        /// <summary>A shot that was batted back and met a foe: its own medicine is worth more than a bullet (judged by whoever batted it).</summary>
        static void Fed(PitRun run, PitShot s, float extra)
        {
            if (!s.Friendly || !s.Thrower.Owned || s.Hit.Count == 0) return; var foe = s.Hit[s.Hit.Count - 1] as PitFoe; if (foe == null || foe.Dead) return; var cook = foe.Brain as Cook; if (cook != null) extra *= cook.Taste(s.Kind); if (extra > 0f) run.Strike(foe, -1, extra, s.At, s.V.normalized, s.Thrower, 3f, PitPain.Bash, 2f);
        }
    }

    /// <summary>What the foes of floor 2 have in common: they keep time with the music, and it matters what you hit them with and from where.</summary>
    internal abstract class Cook : PitBrain
    {
        protected const int WordOn = 10, WordOff = 11;
        /// <summary>From an owned body's machine to the host's Heard.</summary>
        protected void Send(int word, PitBody b) { if (Run.Host) Heard(word, b); else Run.Net?.Word(Me, word); }
        /// <summary>How badly it takes a shot of the kitchen that comes back.</summary>
        internal virtual float Taste(PitShotKind kind) { return 1f; }

        // ---- a round: first see whether one can get anywhere at all
        protected abstract IEnumerator Turns();
        protected sealed override IEnumerator Life() { if (Stranded()) { yield return Down(); yield break; } yield return Turns(); }
        /// <summary>Up on a ledge or a counter (rolled, shoved, thrown there) from where no way leads to anybody: both sides would stand and wait.</summary>
        bool Stranded()
        {
            var t = T; if (t == null || Me.Flying || Rooted || Drives || Me.Is(PitMood.Air | PitMood.Hidden) || Me.Pos.y < t.Feet.y + .6f) return false; float left; Run.Floor.Nav.Way(Me.Pos, t.Feet, Me.Radius > .55f, out left); return Mathf.Abs(left - PitNav.Flat(t.Feet - Me.Pos).magnitude) < .002f; /* the grid gives the plain distance when it knows no way */
        }
        IEnumerator Down()
        {
            var t = T; if (t == null) yield break; Hold(PitMood.Open | PitMood.Stunned | PitMood.Hot, false); Me.Rest(); for (float k = .1f; k < 1f; k += .06f) { var p = Vector3.Lerp(Me.Pos, t.Feet, k); p.y = t.Feet.y + .1f; int n = Run.Floor.Nav.Nearest(p, .6f, Me.Radius > .55f); if (n < 0) continue; var on = Run.Floor.Nav.Place(n); if (Mathf.Abs(on.y - t.Feet.y) > .5f) continue; yield return Glide(on, .6f, true); yield break; } yield return Still(1f);
        }

        // ---- what is heard
        float told = -9f; string last_;
        /// <summary>A clip that has a sound of its name (parry, duck, flat, guard) is heard with it, on every machine. tell_ and do_ have theirs already.</summary>
        internal override void Began(string clip)
        {
            if (Run.Quiet) return; int cut = clip.IndexOf('_'); if (cut > 0 && (clip.StartsWith("half_", StringComparison.Ordinal) || clip.StartsWith("empty_", StringComparison.Ordinal) || clip.StartsWith("bald_", StringComparison.Ordinal))) { clip = clip.Substring(cut + 1); if (clip != "idle" && clip != "move" && clip != "stun") Me.Say("_" + clip, .8f); return; }
            if (clip.StartsWith("tell_", StringComparison.Ordinal) || clip.StartsWith("do_", StringComparison.Ordinal) || clip == last_ && Me.Age - told < 1.2f || !Run.Sound.Has(Me.Kind + "_" + clip)) return; told = Me.Age; last_ = clip; Me.Say("_" + clip, .8f);
        }
        string[] worn; string wornAs;
        /// <summary>Every machine, every frame: while it is on, the loops underneath are half_idle, half_move, half_stun instead of idle, move, stun.</summary>
        protected void Wear(bool on, string as_)
        {
            if (Me.Dead) return; if (wornAs != as_) { wornAs = as_; worn = new[] { as_ + "idle", as_ + "move", as_ + "stun" }; } string now = Me.Rig.Action; bool mine = now != null && (now == worn[0] || now == worn[1] || now == worn[2]); if (!on) { if (mine) Me.Rig.Release(); return; }
            if (now != null && !mine) return; string want = Me.Is(PitMood.Stunned) ? worn[2] : Me.Vel.sqrMagnitude > .12f ? worn[1] : worn[0]; if (now != want && Me.Model.Has(want)) Me.Rig.Play(want, 1f, true);
        }
        /// <summary>Host: a sound for everybody.</summary>
        protected void Loud(string sound, float gain = 1f) { Run.Script?.Tell("sound", Mathf.RoundToInt(gain * 100f), 0, Me.Middle, sound); }

        // ---- the beat
        protected float BeatSeconds { get { return Run.Score == null ? .5f : Run.Score.BeatSeconds; } }
        /// <summary>Seconds until the first beat that is a multiple of grid and at least so far away.</summary>
        protected float ToBeat(float least, int grid = 1) { if (Run.Score == null) return least; double beat = Run.Score.Beat, one = Run.Score.BeatSeconds; return (float)((Math.Ceiling((beat + least / one) / grid - 1e-4) * grid - beat) * one); }
        /// <summary>The warning, as long as you like.</summary>
        protected IEnumerator TellFor(string clip, float want, bool stoppable = true, bool follow = true, string glint = null, float near = 0f, float pace = 1.5f)
        {
            int c = Me.Model.Clip(clip); if (c >= 0) Me.Act(clip, Me.Model.Clips[c].Seconds / Mathf.Max(.1f, want), true, T != null ? T.Chest : Me.Aim); else { if (T != null) Me.Aim = T.Chest; if (Contact == null) Hold(PitMood.Hot, true); /* a body without this clip: at least the test pilot sees it coming */ } bool shown = false; for (float t = 0f; t < want; t += Dt) { if (follow && T != null && t < want * .75f) Me.Face(T.Feet); if (near > 0f && Far < 90f && Far > near) Me.Go(PitNav.Flat(Goal - Me.Pos).normalized * Me.Speed * pace); if (!shown && t > want - .32f) { shown = true; Run.Glint(Me, glint, stoppable); } yield return null; } if (c < 0 && Contact == null) Hold(PitMood.Hot, false);
        }
        /// <summary>The blow itself. A body whose maker called the clip "slam" instead of "do_slam" strikes all the same.</summary>
        protected IEnumerator Deal(string name, float rate = 1f, Vector3? aim = null)
        {
            if (Me.Model.Has("do_" + name)) { yield return Do("do_" + name, rate, aim); yield break; } if (aim.HasValue) Me.Aim = aim.Value; if (Me.Model.Has(name)) Me.Act(name, rate, false, aim); yield return Still(.2f); Happened("do_" + name, "strike"); Happened("do_" + name, "fire"); yield return Still(.5f);
        }
        /// <summary>Tell and blow so that the blow falls on the beat.</summary>
        protected IEnumerator OnBeat(string name, int grid = 1, bool stoppable = true, bool follow = true, float least = .5f, float near = 0f, float pace = 1.5f)
        {
            int c = Me.Model.Clip("do_" + name); float hit = c < 0 ? .2f : Me.Model.Clips[c].EventAt("strike", .2f); least = Mathf.Max(.35f, least * Run.Level.Tell) + (Watched ? 0f : .35f); yield return TellFor("tell_" + name, ToBeat(least + hit, grid) - hit, stoppable, follow, null, near, pace); yield return Do("do_" + name, 1f, T != null ? T.Chest : Me.Aim);
        }

        /// <summary>A burst that goes by its maker's name in the reports, also after its death.</summary>
        protected void Burst(Vector3 at, float wide, float wait, float damage, float push, Color ink, PitPain pain, bool warn = true, string sound = "boom") { var was = Run.Blame; Run.Blame = Me.Kind; Run.Hazards.Blast(at, wide, wait, damage, push, ink, pain, warn, null, sound); Run.Blame = was; }

        /// <summary>A cut that only a blade held in its way stops. The usual measure (.3) is meant for shots and fists: with it, a sword stops every blow by just being in the hand.</summary>
        protected void OnCut(string clip, PitBlow blow, float room)
        {
            On(clip, blow, "none"); /* what the test pilot reads */ var bare = new PitBlow { Damage = blow.Damage, Push = blow.Push, Lift = blow.Lift, Reach = blow.Reach, Arc = blow.Arc, Low = blow.Low, High = blow.High, Pain = blow.Pain, Then = blow.Then, Sound = blow.Sound, Stoppable = false };
            On(clip, "strike", () =>
            {
                foreach (var b in Run.Bodies)
                {
                    if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(b.Feet - Me.Pos); float far = d.magnitude; if (far - PitBody.Thick > bare.Reach * Me.Scale || far > .7f && Vector3.Angle(d, Me.Front) > bare.Arc) continue;
                    if (b.Head.y + .1f < Me.Pos.y + bare.Low * Me.Scale || b.Feet.y > Me.Pos.y + bare.High * Me.Scale) { Run.Dodged(b); continue; }
                    var way = far < .05f ? Me.Front : d / far; Vector3 back; if (b.Guard(b.Chest - way * .35f, way * 6f, room, bare.Damage, out back) == PitGuard.None) { Land(bare, b, Me.Middle); continue; } Run.Blocked(b, b.Chest - way * .5f); if (Run.Host) Stopped(b); else Run.Net?.Word(Me, PitRun.WordStopped);
                }
            });
        }

        /// <summary>A bullet that comes back from something shiny. Only whoever fired it sees it, and only he can be hit.</summary>
        protected void Tink(int by, Vector3 at) { if (by < 0 || by >= Run.Bodies.Count || !Run.Bodies[by].Owned) return; var b = Run.Bodies[by]; var s = Run.Shots.Fire(Dish.Tink, at + (b.Chest - at).normalized * .2f, (b.Chest - at + Fx.Sphere() * .5f).normalized * Dish.Tink.Speed, null); s.Blame = Me.Kind; if (Run.Sound.Has(Me.Kind + "_return")) Me.Say("_return", .8f); else Run.Sound.Play("pan_return", at, .8f); }

        // ---- where a hit came from
        protected bool From(int by, float degrees) { if (by < 0 || by >= Run.Bodies.Count) return false; var d = PitNav.Flat(Run.Bodies[by].Feet - Me.Pos); return d.sqrMagnitude < .04f || Vector3.Angle(d, Me.Front) < degrees; }
        protected bool Before(PitBody b, float degrees) { if (b == null) return false; var d = PitNav.Flat(b.Feet - Me.Pos); return d.sqrMagnitude < .04f || Vector3.Angle(d, Me.Front) < degrees; }
        protected bool Holds { get { foreach (var b in Run.Bodies) if (b.Grip != null && b.Grip.By == Me) return true; return false; } }
        /// <summary>Gone by its own will (popped, burst): every machine can tell by the push, see Fell.</summary>
        protected const float Own = 77f; protected void End() { Me.Wound(9999f, Me.Middle, Vector3.up * Own, PitPain.Fall, -1, 0f); }
        /// <summary>A wind or a pull that carries an owned body along at this speed (call every frame; you can walk against it).</summary>
        internal static void Blow(PitBody b, Vector3 v, float dt) { v.y = 0f; float m = v.magnitude; if (m < .01f || b.Grip != null) return; var man = b as PitPuppet; if (man != null) man.Push = Vector3.ClampMagnitude(man.Push + v * 5f * dt, Mathf.Max(m, man.Push.magnitude)); else if (b.Owned) SpeedModifierBus.RaiseVelocityImpulse(v / m, m * 2.2f * dt); }
        /// <summary>A hand of yours closes on something of this foe (your own machine only).</summary>
        protected static bool Plucks(PitBody b, Vector3 at, float reach) { var you = b as PitSelf; if (you == null) return false; for (int i = 0; i < 2; i++) if (you.Hands[i].Grip > .6f && Vector3.Distance(you.Hands[i].At, at) < reach) return true; return false; }
        /// <summary>One of its own clips while it is dizzy, then the plain dizziness for the rest.</summary>
        protected IEnumerator Dazed(string clip, float seconds) { Me.Rest(); Me.Set(PitMood.Air, false); Me.Set(PitMood.Stunned, true); if (clip != null && Me.Model.Has(clip)) Me.Act(clip); for (float t = 0f; t < seconds; t += Dt) yield return null; Me.Set(PitMood.Stunned, false); }
        /// <summary>A place on the floor near a point (that point if there is none better).</summary>
        protected Vector3 Stand(Vector3 at, float reach = 2.5f) { int n = Run.Floor.Nav.Nearest(at, reach, Me.Radius > .55f); return n < 0 ? Me.Pos : Run.Floor.Nav.Place(n); }
        protected bool Near(Vector3 at, string bone, float reach) { int b = Me.Model.Bone(bone); return b >= 0 && Vector3.Distance(at, Me.Rig.BoneMatrix(b).GetColumn(3)) < reach * Me.Scale; }
        /// <summary>Glides somewhere without asking walls or floor. It cannot be hurt meanwhile if safe.</summary>
        protected IEnumerator Glide(Vector3 to, float seconds, bool safe)
        {
            var from = Me.Pos; Drives = true; if (safe) Hold(PitMood.Safe, true); for (float t = 0f; t < seconds; t += Dt) { float k = t / seconds; k = k * k * (3f - 2f * k); Me.Pos = Vector3.Lerp(from, to, k); if (T != null) Me.Face(T.Feet); yield return null; } Me.Pos = to; Drives = false; if (safe) Hold(PitMood.Safe, false);
        }
        /// <summary>A named point of the real body; stand-ins only have a mouth.</summary>
        protected string Spot(string name) { return Me.Model.Points.ContainsKey(name) ? name : "mouth"; }
        protected string OrElse(string clip, string other) { return Me.Model.Has(clip) ? clip : other; }
        protected int Mates(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
    }
}
#endif
