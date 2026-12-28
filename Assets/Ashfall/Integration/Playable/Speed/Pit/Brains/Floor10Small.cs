#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor10(Dictionary<string, Func<PitBrain>> table)
        {
            table["dustbunny"] = () => new Brains.DustBunny(); table["termite"] = () => new Brains.TermMite(); table["sparkplug"] = () => new Brains.SparkPlug(); table["moth"] = () => new Brains.MothBall(); table["remote"] = () => new Brains.RemoteController(); table["clip"] = () => new Brains.PaperClipper();
            table["vacuumtube"] = () => new Brains.VacuumTube(); table["offswitch"] = () => new Brains.OffSwitch(); table["offopen"] = () => new Brains.OffOpen(); table["offlamp"] = () => new Brains.OffLamp();
            // Noises: how they announce and do it is their own (sfx_pit_home.py), the rest is borrowed from whoever sounds most like them.
            Lend("dustbunny", "oddsock", "", ""); Lend("termite", "klepto", "", ""); Lend("sparkplug", "silverservice", "", ""); Lend("moth", "brollybat", "", "klepto_do_snatch"); Lend("remote", "baggagecase", "", ""); Lend("clip", "silverservice", "", "");
            Lend("vacuumtube", "mamahoard", "", ""); foreach (string who in new[] { "offswitch", "offopen", "offlamp" }) { foreach (string what in new[] { "_idle", "_move", "_spawn", "_die", "_tell", "_do" }) PitSound.Like[who + what] = ""; PitSound.Like[who + "_hurt"] = "armor_tink"; } PitSound.Like["offlamp_tell"] = "lamp_on"; PitSound.Like["offlamp_do"] = "lamp_out"; PitSound.Like["vacuumtube_move"] = PitSound.Like["vacuumtube_idle"] = "";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What is true in the whole room right now on this machine: which pedal is down, and whether the click has just been heard. The floor's script sets it, everybody reads it.</summary>
    internal static class HomeWorld
    {
        internal static bool Fuzz, Wah, Echo, Slices, /* the four silent beats */ Hole; internal static float HoleAt = -99f; /* place of a light that moths love */ internal static Vector3? Light;
        internal static void Clear() { Fuzz = Wah = Echo = Slices = Hole = false; HoleAt = -99f; Light = null; }
    }

    /// <summary>What HOME SWEET HOME throws.</summary>
    internal static class HomeShots
    {
        internal static readonly Color Dusty = new Color(.80f, .84f, 1f), Paper = new Color(1f, .96f, .86f), Volt = new Color(.45f, .95f, 1f), Red = new Color(1f, .35f, .22f), Mint = new Color(.49f, 1f, .81f), Violet = new Color(.62f, .42f, 1f), Gold = new Color(1f, .82f, .25f);
        internal static readonly PitShotKind Dust = new PitShotKind("dustball") { Speed = 9.5f, Fall = 2.5f, Damage = 6f, Radius = .2f, Life = 3.5f, Push = 1.2f, Ink = Dusty, Pain = PitPain.Bash, Spin = 420f, Sound = "shot_wall" };
        /// <summary>A strip of small print: straight, quick, and what it hits has to read it first.</summary>
        internal static readonly PitShotKind Print = new PitShotKind("smallprint") { Speed = 12f, Damage = 7f, Radius = .2f, Life = 3.5f, Push = 1f, Ink = Paper, Pain = PitPain.Cut, Spin = 260f, Sound = "paper_hit" };
        internal static readonly PitShotKind Fur = new PitShotKind("furwad") { Speed = 13f, Fall = 7f, Damage = 7f, Radius = .4f, Life = 5f, Splash = 2f, SplashDamage = 5f, Push = 3f, Ink = Dusty, Pain = PitPain.Goo, Spin = 200f, Stoppable = false, Sound = "thump" };
        internal static readonly PitShotKind Button = new PitShotKind("buttonshot") { Speed = 13f, Damage = 8f, Radius = .24f, Life = 4f, Push = 2f, Ink = Red, Pain = PitPain.Bash, Spin = 500f, Sound = "armor_tink" };
        /// <summary>A form to sign. It follows a little, and a blade cuts it in two.</summary>
        internal static readonly PitShotKind Form = new PitShotKind("formpaper") { Speed = 15f, Damage = 9f, Radius = .5f, Life = 7f, Homing = 16f, Push = 2f, Ink = Paper, Pain = PitPain.Cut, Spin = 120f, Tumble = false, HasTrail = false, Sound = "paper_hit" };
        internal static readonly PitShotKind Arrow = new PitShotKind("arrowshot") { Speed = 19f, Damage = 9f, Radius = .4f, Life = 6f, Push = 3f, Ink = Color.white, Pain = PitPain.Bash, Tumble = false, Spin = 0f, Sound = "armor_tink" };
        internal static readonly PitShotKind Ring = new PitShotKind("loadring") { Speed = 7.5f, Damage = 10f, Radius = 1.2f, Life = 9f, Homing = 14f, Push = 4f, Ink = Mint, Pain = PitPain.Noise, Tumble = false, Spin = 220f, Stoppable = false, HasTrail = false, Sound = "jelly_zap" };
    }

    /// <summary>What everybody on this floor shares: the four pedals change them all, and their aim is fixed a moment before the blow falls, so that a step to the side always helps.</summary>
    internal abstract class HomeBrain : BlockBrain
    {
        struct Later { public float At, Amount; public Vector3 Where; public int By; public PitPain Pain; } readonly List<Later> later = new List<Later>(); bool twice; float swing;
        internal sealed override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (HomeWorld.Echo && !twice && amount > 1f && by >= 0) later.Add(new Later { At = Run.Clock + .42f, Amount = amount * .6f, Where = at - Me.Pos, By = by, Pain = pain }); return Took(amount, pain, by, at); }
        protected virtual float Took(float amount, PitPain pain, int by, Vector3 at) { return amount; }
        /// <summary>Up where no way leads: in the air, on a cymbal. Somebody who only stands on a pedal is walked up to.</summary>
        protected bool Aloft(float by) { float left; return Up(by) && (!Run.Floor.Nav.Walkable(T.Feet, .6f) || Run.Floor.Nav.Way(Me.Pos, T.Feet, Me.Radius > .55f, out left).sqrMagnitude < .1f); }
        internal sealed override float Factor(int shape, PitPain pain, PitBody by) { return Worth_(shape, pain, by) * (HomeWorld.Fuzz ? 1.6f : 1f); }
        protected virtual float Worth_(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.3f : 1f; }
        protected bool Weak_(int shape) { return shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; }
        internal sealed override void Frame(float dt)
        {
            if (!Me.Dead)
            {
                for (int i = 0; i < later.Count; i++) { var l = later[i]; if (Run.Clock < l.At) continue; later.RemoveAt(i--); if (!Run.Host || Me.Dead) continue; twice = true; Me.Wound(l.Amount, Me.Pos + l.Where, Vector3.zero, l.Pain, l.By, 0f); twice = false; if (!Run.Quiet) { Fx.Pop(PitBit.Ring, Me.Pos + l.Where, .3f, 1.4f, .35f, HomeShots.Volt); Fx.Hit(Me.Pos + l.Where, .4f, HomeShots.Volt); } }
                swing = Mathf.MoveTowards(swing, HomeWorld.Wah ? 1f : 0f, dt * 2f); if (swing > 0f || Swung) { Roll = swing * 17f * Mathf.Sin((float)Beat * Mathf.PI + Me.Id); Lean = swing * 9f * Mathf.Cos((float)Beat * Mathf.PI * .5f + Me.Id); Swung = swing > 0f; }
                if (HomeWorld.Slices && Run.Host && !Big_) { if (((int)Math.Floor(Beat) & 1) == 0) Me.Cold = Mathf.Max(Me.Cold, .12f); }
            }
            Look(dt);
        }
        bool Swung; protected virtual bool Big_ { get { return false; } } protected virtual void Look(float dt) { }
        /// <summary>Under WAH nobody hits what he aims at.</summary>
        protected Vector3 Swayed(Vector3 at) { return !HomeWorld.Wah ? at : at + Vector3.Cross(Vector3.up, PitNav.Flat(at - Me.Pos).normalized) * (2.4f * (Chance(.5f) ? 1f : -1f)); }
        /// <summary>Like Timed, but the place it goes for is fixed so many seconds before the blow, at the moment of the glint.</summary>
        protected IEnumerator Locked(string tell, string clip, string e, float least, bool stoppable, string glint, Func<Vector3> aim, float early = .36f)
        {
            float hit = EventAt(clip, e, .2f), want = Mathf.Max(.5f, least * Run.Level.Tell) + (Watched ? 0f : .3f); if (HomeWorld.Wah) want *= 1.35f; double at = Next(1, want + hit); want = Mathf.Clamp(Until(at) - hit, .4f, 2.6f); int c = Me.Model.Clip(tell); if (c >= 0) Me.Act(tell, Mathf.Clamp(Me.Model.Clips[c].Seconds / want, .2f, 3f), true, T != null ? T.Chest : Me.Aim); Hold(PitMood.Hot, true); Me.Say("_tell"); Vector3 to = Me.Aim; bool set = false; float stop = Mathf.Max(.1f, want + hit - early);
            for (float t = 0f; t < want; t += Dt) { if (T != null && !set) Me.Face(T.Feet); if (!set && t >= stop) { set = true; to = Swayed(aim()); Run.Glint(Me, glint, stoppable); Fixed(to); } yield return null; }
            if (!set) { to = Swayed(aim()); Run.Glint(Me, glint, stoppable); } Hold(PitMood.Hot, false); Me.Say("_do", .9f); yield return Do(clip, 1f, to);
        }
        /// <summary>Host: the place is fixed.</summary>
        protected virtual void Fixed(Vector3 at) { }
        /// <summary>Somebody high up goes first; else whoever it likes.</summary>
        protected bool Up(float least) { var b = High9(least); if (b == null) return false; Me.Target = b.Index; return true; }
        /// <summary>A jagged flash between two places.</summary>
        protected void Bolt(Vector3 a, Vector3 b, float wide, Color ink) { if (Run.Quiet) return; var prior = a; int n = Mathf.Clamp((int)(Vector3.Distance(a, b) / 1.4f), 3, 12); for (int i = 1; i <= n; i++) { var p = Vector3.Lerp(a, b, i / (float)n) + (i == n ? Vector3.zero : Fx.Sphere() * (.22f + wide * 2f)); Fx.Line(prior, p, wide, .26f, ink); Fx.Line(prior, p, wide * .4f, .3f, Color.white); prior = p; } Fx.Hit(b, wide * 5f, ink); }
        /// <summary>A line that hurts: everybody on it, however high.</summary>
        protected void Shocked(Vector3 a, Vector3 b, float thick, float damage, float push, PitPain pain = PitPain.Shock) { foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing) continue; Vector3 on; if (body.Miss(a, b, out on) > thick + PitBody.Thick || !Run.Floor.Clear(a, body.Chest)) continue; body.Hurt(damage * Me.Might, a, pain, PitNav.Flat(b - a).normalized * push); } }
    }

    /// <summary>DUST BUNNY, allergic to himself. The question: how do you get rid of dust? The answer: at once and for good. Tickle him with small shots and there are two of him; his nose, a blade or a bang take all of him.</summary>
    internal sealed class DustBunny : HomeBrain
    {
        readonly PitBlow hop = new PitBlow { Damage = 8f, Push = 4f, Radius = .4f, Sound = "thump" }; int turn; bool split; internal override float Shy { get { return 2.8f; } } internal override bool Tumbles { get { return true; } } bool Small_ { get { return Me.Variant == 1 || Me.Variant == 2; } }
        internal override void Setup()
        {
            Guts = PitBit.Fluff; GutsInk = HomeShots.Dusty; GutsCount = 16; Me.Heft = Small_ ? .4f : .7f; Me.Scale = Me.Variant == 1 ? .72f : Me.Variant == 2 ? .52f : 1f; turn = Me.Id % 3; On("sneeze", "fire", () => { Shoot(HomeShots.Dust, "mouth", Me.Aim, HomeWorld.Fuzz ? 3 : 1, 22f); if (Me.Variant != 2 || Run.Quiet) return; Fx.Burst(PitBit.Fluff, Me.Middle, 5, 2f, .1f, .5f, GutsInk, 2f); }); On("split", "burst", Puff);
        }
        void Puff() { if (Run.Quiet) return; Fx.Burst(PitBit.Fluff, Me.Middle, 26, 4.2f, .2f, .9f, GutsInk, 2.5f); Fx.Pop(PitBit.Puff, Me.Middle, .5f, 1.8f, .4f, GutsInk); Run.Sound.Play("popstar_do_inflate", Me.Middle, .8f); }
        internal override void Began(string clip) { Contact = clip == "leap" || clip == "roll" ? hop : null; if (clip == "split") parts = true; } bool parts; /// <summary>Every machine: what has come apart does not lie there.</summary>
        internal override void Fell(Vector3 push) { if (parts) Me.Scale = .001f; }
        protected override IEnumerator Enter() { if (Small_) yield break; yield return Still(Rnd(0f, .35f)); yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; if (Aloft(1.9f) && SeesT) { yield return Locked("tell", "sneeze", "fire", .75f, true, "mouth", () => Ahead(HomeShots.Dust.Speed, .7f)); yield return Rest(Rnd(1f, 1.7f)); yield break; }
            if (Far > 12f && SeesT) { Me.Act("roll", 1f, true); yield return Approach(6f, 3.2f, 2.1f); Me.Rest(); } else if (Far > 7f || !SeesT) yield return Approach(6f, 3f, 1.15f); /* near, but something stands between: around it */ if (T == null) yield break; bool near = turn % 2 == 0; yield return Claim(near, 4.6f, 2.2f); if (!Turn || T == null) { Free(); yield break; }
            if (near && Far < 7.5f && SeesT) { yield return Wind("tellleap", .55f, true, true, "mouth"); if (T == null) { Free(); yield break; } var to = T.Feet + PitNav.Flat(T.Feet - Me.Pos).normalized * .7f; yield return Leap(to, .8f, Mathf.Clamp(Far / 11f, .35f, .62f), true, "leap"); Contact = null; Free(); yield return Lies("idle", .55f); Me.Rest(); }
            else { yield return Locked("tell", "sneeze", "fire", .65f, true, "mouth", () => Ahead(HomeShots.Dust.Speed, .55f)); Free(); }
            yield return Rest(Rnd(.7f, 1.3f));
        }
        float hit_; bool soft; protected override float Took(float amount, PitPain pain, int by, Vector3 at) { hit_ = amount; soft = pain == PitPain.Shot && amount < 34f; return amount; }
        /// <summary>Tickled to death: two of him.</summary>
        internal override bool LastStand(int by) { if (split || Small_ || !soft || by < 0 || Run.Alive > (Run.Level.Melee == 1 ? 5 : 8)) return false; split = true; Me.Hp = 1f; Hold(PitMood.Safe, true); Me.Rethink(Split(by)); return true; }
        IEnumerator Split(int by)
        {
            Me.Act("split", 1f, true); yield return Still(.3f); for (int i = -1; i <= 1; i += 2) { var side = Quaternion.Euler(0f, Me.Yaw + 90f * i, 0f) * Vector3.forward; Vector3 at = Me.Pos + side * .7f; if (!Run.Floor.Nav.Walkable(at)) at = Me.Pos; var f = Run.Spawn("dustbunny", at, Me.Yaw, i < 0 ? 1 : 2, Me.Room, i < 0 ? .6f : .4f, false); if (f != null) f.Push(side * 5f + Vector3.up * 2f); }
            Hold(PitMood.Hidden, true); yield return Still(.2f); Run.Kill(Me, by, Vector3.up);
        }
    }

    /// <summary>TERM MITE: eats the contract first and your cover afterwards. The question: where is he soft? The answer: behind. He bites whatever is in front of him; step aside, and his jaws are stuck in the floor and the red seal on his back lies open.</summary>
    internal sealed class TermMite : HomeBrain
    {
        int turn; bool bitten; internal override float Shy { get { return 2.6f; } } internal override bool Tumbles { get { return true; } }
        internal override void Setup() { Guts = PitBit.Confetti; GutsInk = HomeShots.Paper; GutsCount = 16; Me.Heft = 1f; Me.TurnRate = 330f; turn = Me.Id % 2; On("bite", new PitBlow { Damage = 10f, Reach = 1.65f, Arc = 42f, Push = 3.5f, Then = b => bitten = true }); On("read", "fire", () => Shoot(HomeShots.Print, "paper", Me.Aim, HomeWorld.Fuzz ? 3 : 1, 18f)); }
        internal override void Began(string clip) { if (clip == "bite") bitten = false; }
        protected override IEnumerator Enter() { yield return Still(Rnd(0f, .3f)); yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; bool high = Aloft(1.6f); if (high || turn % 3 == 0 && Far > 3.5f && Far < 17f && SeesT) { yield return Claim(false, 6f, 1.5f); if (Turn && T != null) yield return Locked("tellread", "read", "fire", .75f, true, "paper", () => Ahead(HomeShots.Print.Speed, .6f)); Free(); yield return Rest(Rnd(.8f, 1.4f)); if (high) yield break; }
            if (T == null) yield break; if (Far > 3f) yield return Approach(2.4f, 4f, 1.25f); yield return Claim(true, 3.4f, 2f); if (!Turn || T == null) { Free(); if (Chance(.3f)) { Me.Act("gnaw", 1f, true); yield return Still(.8f); Me.Rest(); } yield break; } if (Far > 2.2f) yield return Approach(1.8f, 1.6f, 1.6f); if (T == null || Far > 3f) { Free(); yield break; }
            yield return Timed("tell", "bite", "strike", .6f, true, "mouth"); Free(); if (!bitten && Far > 1.2f) { yield return Lies("stuck", 2f); Me.Rest(); yield return Do("free"); } else yield return Rest(Rnd(.7f, 1.2f));
        }
        protected override float Worth_(int shape, PitPain pain, PitBody by) { return Doing("stuck") ? 1.5f : 1f; } protected override void Look(float dt) { if (!Me.Dead && Doing("stuck")) Beacon(Me.Rig.Point("seal"), .35f, dt); }
    }

    /// <summary>SPARK PLUG walks on his own two wires. Everybody on one line with him is on the line. He has one weakness, and it is the weakness of the house: when the power goes, so does he. In the silence after the click he hangs there with his hair down.</summary>
    internal sealed class SparkPlug : HomeBrain
    {
        float sum, shortAt = -9f, tick; int turn; bool wasHole; internal override float Shy { get { return 4.2f; } } bool Out { get { return Doing("short") || Doing("shorted"); } }
        internal override void Setup() { Guts = PitBit.Bolt; GutsInk = HomeShots.Volt; GutsCount = 18; Stagger = 0f; Me.Heft = 1.6f; Me.TurnRate = 260f; turn = Me.Id % 2; On("zap", "fire", Zap); On("ground", "shock", () => { Run.Hazards.Ring(Me.Pos, 7f, 10f, 9f, 3f, HomeShots.Volt, PitPain.Shock); if (!Run.Quiet) { Fx.Sparks(Me.Pos + Vector3.up * .2f, Vector3.up, 16, HomeShots.Volt, 8f); Run.Sound.Play("jelly_zap", Me.Pos, 1f); } }); }
        void Zap()
        {
            Vector3 from = Me.Rig.Point("hand"), d = Me.Aim - from, to = from + d.normalized * Mathf.Min(26f, d.magnitude + 2.5f); RaycastHit wall; if (Physics.Linecast(from, to, out wall, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) to = wall.point; Shocked(from, to, .42f, 11f, 3f); Bolt(from, to, .12f, HomeShots.Volt); if (!Run.Quiet) Run.Sound.Play("jelly_zap", from, 1f);
            // Chain: from whoever it hit on to the next one who stands too near.
            PitBody first = null; foreach (var b in Run.Bodies) { Vector3 on; if (b.Standing && b.Miss(from, to, out on) < .42f + PitBody.Thick) { first = b; break; } } if (first == null) return; foreach (var b in Run.Bodies) if (b != first && b.Standing && Vector3.Distance(b.Chest, first.Chest) < 5f) { Bolt(first.Chest, b.Chest, .08f, HomeShots.Volt); if (b.Owned) b.Hurt(6f * Me.Might, first.Chest, PitPain.Shock, Vector3.zero); }
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; if (HomeWorld.Hole && Run.Host) { yield return Dead9(2.4f); yield break; } bool high = Up(1.9f); if (Far > 14f || !SeesT) yield return Approach(11f, 3f, 1.15f); if (T == null) yield break; yield return Claim(false, 6.5f, 2.6f); if (!Turn || T == null) { Free(); yield break; }
            if (!high && turn % 3 == 0 && Far < 8f) { yield return Wind("tellground", .75f, false, true, "cap"); yield return Do("ground"); } else yield return Locked("tell", "zap", "fire", .8f, false, "hand", () => T == null ? Me.Aim : T.Chest, .4f); Free(); yield return Rest(Rnd(1.1f, 1.8f)); if (T != null && Far < 3.2f) yield return BackOff(5.5f, 1.4f);
        }
        /// <summary>No power: he hangs there.</summary>
        IEnumerator Dead9(float seconds) { shortAt = Run.Clock; sum = 0f; Free(); yield return Do("short"); yield return Lies("shorted", seconds); Me.Rest(); yield return Do("recharge"); }
        protected override float Took(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && !Out && (sum += amount) > Me.Most * .42f && Run.Clock - shortAt > 5f) Me.Rethink(Dead9(2.4f)); return amount; }
        protected override float Worth_(int shape, PitPain pain, PitBody by) { return Out ? 1.5f : pain == PitPain.Shock ? .3f : 1f; }
        protected override void Look(float dt)
        {
            if (Me.Dead) return; if (Run.Host && HomeWorld.Hole && !wasHole && !Out) Me.Rethink(Dead9(2.6f)); wasHole = HomeWorld.Hole; if (Run.Quiet) return; if (Out) { Beacon(Me.Rig.Point("cap"), .4f, dt); return; } if (Me.Is(PitMood.Hot) && (tick -= dt) < 0f) { tick = .07f; var at = Me.Rig.Point("hand"); Fx.Line(at, at + Fx.Sphere() * .7f, .05f, .12f, HomeShots.Volt); }
        }
    }

    /// <summary>MOTH BALL: she ate your sweater, and now she comes for the light. Wings shut she is a ball that falls on your head; whoever steps aside has her on the floor with the lamp in her belly up.</summary>
    internal sealed class MothBall : HomeBrain
    {
        readonly PitBlow ball = new PitBlow { Damage = 9f, Push = 3.5f, Radius = .5f, High = 0f, Sound = "thump" }; int turn; float tick; internal override float Shy { get { return 3.4f; } }
        internal override void Setup() { Me.Flying = true; Me.TurnRate = 480f; Stagger = 0f; Me.Heft = .5f; Guts = PitBit.Fluff; GutsInk = new Color(1f, .75f, .5f); GutsCount = 12; turn = Me.Id % 3; On("puff", "burst", Cloud); for (int i = 0; i < Me.Model.Hits.Length; i++) { var s = Me.ShapeCollider(i) as SphereCollider; if (s != null) s.radius *= 1.35f; } }
        internal override void Began(string clip) { Contact = clip == "ball" ? ball : null; }
        void Cloud() { var at = Me.Middle; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, at) < 2.3f) { b.Hurt(5f * Me.Might, at, PitPain.Goo, Vector3.zero); b.InkFor = Mathf.Max(b.InkFor, .9f); } if (Run.Quiet) return; Fx.Burst(PitBit.Puff, at, 16, 3.4f, .5f, 1.1f, new Color(.95f, .85f, .7f, .75f), .4f); Run.Sound.Play("popstar_do_inflate", at, .7f); }
        protected override IEnumerator Enter() { yield return Still(Rnd(0f, .3f)); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; if (HomeWorld.Light.HasValue && Chance(.5f)) { yield return FlyTo(() => HomeWorld.Light ?? Me.Pos, .8f, 2.5f, 1.2f, false); yield return Lies("dazzled", 1.8f); Me.Rest(); yield break; }
            bool air = High(T); yield return Hover(Few ? 4f : 5.6f, air ? .6f : 2.5f, Rnd(.8f, 1.6f), 1.15f); if (T == null) yield break; yield return Claim2(); if (!Turn || T == null) { Free(); yield break; }
            if (turn % 3 == 2) { yield return FlyTo(() => T == null ? Me.Pos : T.Chest + (Me.Pos - T.Chest).normalized * 1.7f + Vector3.up * .3f, .5f, 2f, 1.6f); if (T == null || Vector3.Distance(Me.Pos, T.Chest) > 3.4f) { Free(); yield break; } yield return Wind("tellpuff", .7f, false, true, "belly"); yield return Do("puff"); Free(); yield return Hover(5f, 2.4f, 1f, 1f); yield break; }
            // Above you, wings shut, and down.
            var up = T.Chest + PitNav.Flat(Me.Pos - T.Chest).normalized * (air ? 5f : 3.2f) + Vector3.up * (air ? 1.4f : 3f); yield return FlyTo(() => up, .7f, 1.6f, 1.7f); if (T == null) { Free(); yield break; } yield return Wind("tell", .7f, true, true, "belly"); if (T == null) { Free(); yield break; }
            var to = Swayed(T.Chest + PitNav.Flat(T.Velocity) * (.2f * Run.Level.Lead)); var way = (to - Me.Pos).normalized; Me.Act("ball", 1f, true, to); Hold(PitMood.Hot, true); float far = Vector3.Distance(to, Me.Pos) + 1.6f; Me.Bumped = false; for (float t = 0f; t < far / 11f && !Me.Bumped; t += Dt) { Me.Go(way * 11f * Mathf.Min(1f, .4f + t * 3f)); yield return null; } Hold(PitMood.Hot, false); Free(); bool floor = Me.Bumped; Me.Bumped = false; if (floor) yield return Do("bounce"); yield return Lies("dazzled", floor ? 1.7f : 1f); Me.Rest(); yield return Do("open");
        }
        IEnumerator Claim2() { Turn = false; for (float t = 0f; t < 3f && T != null; t += .3f) { if (Run.Tokens.Take(Me, Me.Target, true)) { Turn = true; yield break; } yield return Hover(5.4f, 2.4f, .3f, .8f); } }
        bool High(PitBody b) { float y; return b != null && (!Run.Floor.Nav.Floor(b.Feet, out y) || b.Feet.y - y > 1.6f); }
        protected override float Worth_(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : 1f; }
        protected override void Look(float dt) { if (Me.Dead) return; Found(dt); if (Run.Quiet) return; if (Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("belly"), .35f, dt); else if ((tick -= dt) < 0f) { tick = .3f; Fx.Burst(PitBit.Fluff, Me.Middle, 1, .4f, .06f, .9f, GutsInk, .8f); } }
    }

    /// <summary>REMOTE CONTROLLER, a remote on four legs with six buttons on his back. The question: which one? The answer: the one that lights up. Hit it before he presses it, and he turns himself off, over and onto his back; batteries are held by nothing but hope.</summary>
    internal sealed class RemoteController : HomeBrain
    {
        static readonly Color[] Lights = { new Color(.4f, .7f, 1f), new Color(.8f, .4f, 1f), new Color(1f, .85f, .25f), new Color(.4f, 1f, .6f), new Color(1f, .5f, .2f), new Color(1f, .25f, .35f) };
        int button, turn; float hurt, jamAt = -9f; internal override float Shy { get { return 5.5f; } } bool Down { get { return Doing("flip") || Doing("flipped"); } } protected override bool Big_ { get { return true; } }
        internal override void Setup() { Guts = PitBit.Confetti; GutsInk = HomeShots.Red; GutsCount = 26; Stagger = 0f; Me.Heft = 6f; Me.TurnRate = 170f; turn = Me.Id; for (int i = 1; i <= 6; i++) { int k = i; On("press" + i, "fire", () => Press(k)); } On("stomp", "shock", () => { Run.Hazards.Ring(Me.Pos, 6.5f, 11f, 10f, 4f, HomeShots.Gold); if (!Run.Quiet) { Run.Shake(Me.Pos, 1f); Fx.Dust(Me.Pos, 1.8f, new Color(.8f, .7f, .6f, .7f)); Run.Sound.Play("thump", Me.Pos, 1f); } }); On("flip", "land", () => { if (!Run.Quiet) { Run.Shake(Me.Pos, 1.2f); Fx.Dust(Me.Pos, 1.8f, new Color(.8f, .7f, .6f, .7f)); Run.Sound.Play("thump", Me.Pos, 1f); } }); }
        int Lit_ { get { var a = Me.Rig.Action; return a != null && a.Length == 5 && a.StartsWith("tell", StringComparison.Ordinal) && a[4] >= '1' && a[4] <= '6' ? a[4] - '0' : 0; } }
        /// <summary>1 slow, 2 so quiet that you cannot hear them, 3 back where you came from, 4 another picture, 5 out with you, 6 fast.</summary>
        void Press(int k)
        {
            var from = Me.Rig.Point("mouth"); for (int i = -1; i <= 1; i++) { if (i != 0 && !HomeWorld.Fuzz && Run.Level.Melee < 2) continue; var way = Quaternion.Euler(0f, i * 11f, 0f) * (Me.Aim - from).normalized; var s = Run.Shots.Fire(HomeShots.Button, from, way * HomeShots.Button.Speed, Me, Me.Target); s.Power = Me.Might; }
            if (!Run.Quiet) { Fx.Pop(PitBit.Ring, from, .3f, 2.6f, .35f, Lights[k - 1]); Fx.Hit(from, .9f, Lights[k - 1]); } Vector3 on; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && b.Miss(from, from + (Me.Aim - from).normalized * 9f, out on) < 1.1f) { if (k == 1) b.Slow(1.8f, .5f); else if (k == 3 || k == 5) b.Hurt(1f, from, PitPain.Bash, PitNav.Flat(b.Feet - Me.Pos).normalized * 7f); else if (k == 4) b.InkFor = Mathf.Max(b.InkFor, 1.4f); }
            if (Run.Host && k == 6) foreach (var f in Run.Foes) if (!f.Dead && f != Me && Vector3.Distance(f.Pos, Me.Pos) < 16f) { f.Set(PitMood.Fast, true); quick.Add(f); quickFor = 4f; }
        }
        readonly List<PitFoe> quick = new List<PitFoe>(); float quickFor; void Calm() { foreach (var f in quick) f.Set(PitMood.Fast, false); quick.Clear(); } internal override void Died(int by) { Calm(); }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; bool high = Up(2.4f); if (Far > 15f || !SeesT) yield return Approach(10f, 3f, 1f); if (T == null) yield break; yield return Claim(false, 7f, 2f); if (!Turn || T == null) { Free(); yield break; }
            if (!high && Far < 5.5f && turn % 2 == 0) { yield return Wind("tellstomp", .85f, false, true, "mouth"); yield return Do("stomp"); } else { button = 1 + turn % 6; hurt = 0f; yield return Locked("tell" + button, "press" + button, "fire", 1.05f, true, "button" + button, () => Ahead(HomeShots.Button.Speed, .6f)); } Free(); yield return Rest(Rnd(1f, 1.7f)); if (T != null && Far < 3.5f) yield return BackOff(6f, 1.6f);
        }
        protected override float Took(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Doing("flipped") || amount <= 0f || Down || Run.Clock - jamAt < 4f) return amount; int lit = Lit_; if (lit == 0) return amount; hurt += amount; bool on = Vector3.Distance(at, Me.Rig.Point("button" + lit)) < .8f || Fake9(by); if (!on && hurt < Me.Most * .16f) return amount; jamAt = Run.Clock; Free(); Me.Rethink(Jam()); return amount;
        }
        /// <summary>Test players hit the right one now and then.</summary>
        bool Fake9(int by) { return by >= 0 && by < Run.Bodies.Count && Run.Bodies[by] is PitPuppet && (luck += .06f) > 1f && (luck = 0f) == 0f; } float luck;
        IEnumerator Jam() { yield return Do("jam"); yield return Do("flip"); yield return Lies("flipped", 3.2f); Me.Rest(); yield return Do("unflip"); }
        protected override PitHitKind Hide(int shape, PitHitKind kind) { base.Hide(shape, kind); if (shape == 6) return Doing("flipped") ? PitHitKind.Weak : PitHitKind.Body; if (shape >= 0 && shape < 6) return shape + 1 == Lit_ ? PitHitKind.Weak : PitHitKind.Body; return kind; }
        protected override float Worth_(int shape, PitPain pain, PitBody by) { return Doing("flipped") ? 1.6f : .85f; }
        protected override void Look(float dt) { if (Me.Dead) return; if (Run.Host && quickFor > 0f && (quickFor -= dt) <= 0f) Calm(); int lit = Lit_; if (lit > 0) { if (Run.Host && !Me.Is(PitMood.Open)) Hold(PitMood.Open, true); Beacon(Me.Rig.Point("button" + lit), .4f, dt); } else if (Doing("flipped")) Beacon(Me.Rig.Point("battery"), .55f, dt); else if (Run.Host && Me.Is(PitMood.Open)) Hold(PitMood.Open, false); }
    }

    /// <summary>PAPER CLIPPER: one piece of wire, three animals, and he never helps. A crab for whoever is near, a snake for whoever runs, a crane for whoever stands high. While he bends he is neither: hit him then, and he is a knot.</summary>
    internal sealed class PaperClipper : HomeBrain
    {
        enum Form { Crab, Snake, Crane } Form form; int turn; float knotAt = -9f; internal override float Shy { get { return 4f; } } bool Bends { get { return Doing("crabsnake") || Doing("snakecrane") || Doing("cranecrab"); } } bool Knot { get { return Doing("tangle") || Doing("knot"); } }
        internal override void Setup() { Guts = PitBit.Spark; GutsInk = HomeShots.Red; GutsCount = 22; Stagger = 0f; Me.Heft = 2.4f; Me.TurnRate = 300f; On("pinch", new PitBlow { Damage = 11f, Reach = 2.2f, Arc = 45f, Push = 4f }); On("lunge", new PitBlow { Damage = 11f, Reach = 3.6f, Arc = 20f, Push = 5f, High = 1.6f }); On("peck", new PitBlow { Damage = 12f, Point = "mouth", Radius = 1f, Push = 4f, Low = 0f, High = 4.4f }); }
        string Stand_ { get { return form == Form.Crab ? "idle" : form == Form.Snake ? "snake" : "crane"; } } string Goes { get { return form == Form.Crab ? "move" : form == Form.Snake ? "snakemove" : "cranewalk"; } }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        IEnumerator Near_(float near, float most, float pace) { for (float t = 0f; t < most && T != null && (Far > near || !SeesT); t += Dt) { Me.Walk(Goal, pace); Loop3(Goes); yield return null; } Me.Act(Stand_, 1f, true); }
        /// <summary>Bends into the next animal: glows, and can be hit while he does it.</summary>
        IEnumerator Bend() { string clip = form == Form.Crab ? "crabsnake" : form == Form.Snake ? "snakecrane" : "cranecrab"; Hold(PitMood.Open, true); yield return Do(clip, .8f); Hold(PitMood.Open, false); form = (Form)(((int)form + 1) % 3); Me.Act(Stand_, 1f, true); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; bool high = Up(1.7f); Form want = high ? Form.Crane : Far > 6f ? Form.Snake : turn % 3 == 0 ? (Form)(((int)form + 1) % 3) : form; for (int i = 0; i < 2 && form != want; i++) yield return Bend(); if (T == null) yield break; float reach = form == Form.Crab ? 1.9f : form == Form.Snake ? 3.1f : 2.1f; yield return Near_(reach + 2f, 3.5f, form == Form.Snake ? 1.4f : 1.1f); yield return Claim(true, 4.2f, 2f); if (!Turn || T == null) { Free(); yield break; } yield return Near_(reach, 1.8f, 1.5f); if (T == null || Far > reach + 1.6f && !high) { Free(); yield break; }
            if (form == Form.Crab) yield return Timed("tellpinch", "pinch", "strike", .65f, true, "mouth"); else if (form == Form.Snake) yield return Timed("telllunge", "lunge", "strike", .75f, true, "mouth"); else yield return Timed("tellpeck", "peck", "strike", .8f, true, "mouth"); Free(); Me.Act(Stand_, 1f, true); for (float t = 0f, m = Rnd(.8f, 1.4f); t < m; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } if (Chance(.45f)) yield return Bend();
        }
        protected override float Took(float amount, PitPain pain, int by, Vector3 at) { if (amount > 6f && by >= 0 && Bends && Run.Clock - knotAt > 4f) { knotAt = Run.Clock; Free(); Me.Rethink(Knotted()); } return amount; }
        IEnumerator Knotted() { yield return Do("tangle"); yield return Lies("knot", 2.6f); Me.Rest(); yield return Do("untangle"); form = Form.Crab; }
        protected override float Worth_(int shape, PitPain pain, PitBody by) { return Knot ? 1.7f : Bends ? 1.2f : .9f; } protected override void Look(float dt) { if (Me.Dead) return; if (Knot || Bends) Beacon(Me.Rig.Point("pin"), .4f, dt); }
    }

    /// <summary>What is left of the big one: a tiny red lamp on two wires. Nobody fights it.</summary>
    internal sealed class OffLamp : HomeBrain
    {
        internal override bool Thing { get { return true; } } internal override void Setup() { Rooted = Fireproof = true; Stagger = 0f; Me.Set(PitMood.Safe, true); } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } protected override float Took(float amount, PitPain pain, int by, Vector3 at) { return 0f; }
    }
}
#endif
