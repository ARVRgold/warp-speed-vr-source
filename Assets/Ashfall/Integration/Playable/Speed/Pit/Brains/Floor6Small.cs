#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor6(Dictionary<string, Func<PitBrain>> table)
        {
            table["ufo"] = () => new Brains.Ufo(); table["cosmonaught"] = () => new Brains.CosmoNaught(); table["moonwalker"] = () => new Brains.MoonWalker(); table["cometbro"] = () => new Brains.CometBro(); table["masshysteria"] = () => new Brains.MassHysteria(); table["rover"] = () => new Brains.Rover();
            table["ringmaster"] = () => new Brains.RingMaster(); table["supernova"] = () => new Brains.SuperNova(); table["redgiant"] = () => new Brains.RedGiant(); table["whitedwarf"] = () => new Brains.WhiteDwarf();
            table["lever_big"] = () => new Brains.GravityLever(); table["moon"] = table["waterball"] = () => new Brains.Adrift(); foreach (string rock in new[] { "rock_a", "rock_b", "rock_c" }) table[rock] = () => new Brains.SpaceRock(); foreach (string toy in new[] { "songflower", "gramophone", "bumper", "dartboard", "mirrorball", "drink", "drinkball" }) table[toy] = () => new Brains.Toy();
            // Noises: borrowed from whoever sounds most like them. What makes each of them special has its own (sfx_pit_space.py).
            Lend("ufo", "sunnyside", "ufo_beam", "ufo_spit"); Lend("cosmonaught", "popper", "glass_clink", "bar_slide"); Lend("moonwalker", "stompers", "stompers_tell_kick", "stompers_do_kick"); Lend("cometbro", "hothead", "hothead_tell_tail", "comet_dash"); Lend("masshysteria", "groupie", "hysteria_pull", "hysteria_scream"); Lend("rover", "subwoofer", "rover_bark", "subwoofer_do_bite");
            Lend("ringmaster", "coatcheck", "coatcheck_tell_whip", "record_throw"); Lend("supernova", "popstar", "nova_sing", "popstar_do_inflate"); Lend("redgiant", "mamahoard", "nova_swell", "mamahoard_do_sweep"); Lend("whitedwarf", "oddsock", "dwarf_squeak", "dwarf_squeak"); PitSound.Like["whitedwarf_idle"] = "dwarf_squeak"; PitSound.Like["redgiant_move"] = PitSound.Like["supernova_move"] = PitSound.Like["masshysteria_move"] = PitSound.Like["moonwalker_move"] = "";
            foreach (string thing in new[] { "lever", "moon", "waterball", "rock", "songflower", "gramophone", "bumper", "dartboard", "mirrorball", "drink", "drinkball" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[(thing == "lever" ? "lever_big" : thing) + what] = ""; foreach (string rock in new[] { "rock_a", "rock_b", "rock_c" }) { foreach (string what in new[] { "_idle", "_move", "_spawn", "_tell", "_do" }) PitSound.Like[rock + what] = ""; PitSound.Like[rock + "_hurt"] = "shot_wall"; PitSound.Like[rock + "_die"] = "rock_crack"; } PitSound.Like["waterball_die"] = "swim_splash"; PitSound.Like["masshysteria_gulp"] = "angler_gulp"; PitSound.Like["moon_hurt"] = "thump"; /* three that others own, loaded with him */ PitSound.Like["ringmaster_slam"] = "bouncer_do_slam"; PitSound.Like["ringmaster_crack"] = "coatcheck_do_whip"; PitSound.Like["ringmaster_goo"] = "wobble_stick";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What SPACE BAR throws.</summary>
    internal static class StarShots
    {
        internal static readonly Color Orange = new Color(1f, .60f, .18f), Cream = new Color(1f, .93f, .78f), Hot = new Color(1f, .24f, .16f), Pink = new Color(1f, .36f, .62f), Mint = new Color(.55f, 1f, .80f), Violet = new Color(.72f, .45f, 1f), Water = new Color(.62f, .92f, 1f), Gold = new Color(1f, .84f, .30f);
        internal static readonly PitShotKind Oil = new PitShotKind("oil") { Speed = 7.5f, Damage = 7f, Radius = .15f, Life = 2.6f, Push = 1f, Ink = Orange, Pain = PitPain.Fire, Tumble = true, Spin = 90f, Sound = "shot_wall" };
        internal static readonly PitShotKind Drink = new PitShotKind("drink") { Speed = 9.5f, Damage = 10f, Radius = .2f, Life = 2.4f, Fall = 2.2f, Push = 2f, Ink = Pink, Pain = PitPain.Bash, Tumble = true, Spin = 160f, Sound = "glass_crack", Landed = Smashed };
        internal static readonly PitShotKind DrinkBall = new PitShotKind("drinkball") { Speed = 8f, Damage = 6f, Radius = .24f, Life = 3.4f, Fall = 5f, Push = 1f, Ink = Mint, Pain = PitPain.Goo, Tumble = false, Spin = 40f, Sound = "wobble_stick" };
        internal static readonly PitShotKind Flare = new PitShotKind("flare") { Speed = 8f, Damage = 9f, Radius = .26f, Life = 5f, Homing = 16f, Push = 2f, Ink = Orange, Pain = PitPain.Fire, Tumble = false, Spin = 200f, Sound = "shot_wall" };
        internal static readonly PitShotKind Scream = new PitShotKind("bubblering") { Speed = 6f, Damage = 11f, Radius = .5f, Life = 2.8f, Push = 4f, Ink = Mint, Pain = PitPain.Noise, Tumble = false, Spin = 0f, Stoppable = false, Sound = "shot_wall" };
        internal static readonly PitShotKind MoonBall = new PitShotKind("moon") { Speed = 7f, Damage = 12f, Radius = .5f, Life = 6f, Bounces = 3, Push = 4f, Ink = Cream, Pain = PitPain.Bash, Spin = 200f, Size = .62f, Sound = "thump" };
        internal static readonly PitShotKind Crumb = new PitShotKind("flare") { Speed = 11f, Damage = 10f, Radius = .4f, Life = 6f, Homing = 20f, Push = 3f, Ink = Hot, Pain = PitPain.Fire, Tumble = false, Ghost = true, Spin = 200f, Size = 1.6f, Sound = "shot_wall" };
        static void Smashed(PitRun run, PitShot shot, PitBody b) { if (run.Quiet) return; run.Fx.Burst(PitBit.Star, shot.At, 9, 3.5f, .07f, .6f, StarShots.Cream, run.Water.Space ? 0f : 6f); run.Fx.Burst(PitBit.Drop, shot.At, 8, 2.6f, .09f, .5f, Pink, run.Water.Space ? 0f : 7f); }
    }

    /// <summary>Something that sucks (a choir, a red giant). All of them and the wind of the room together are the stream everybody floats in; whoever holds on does not feel it.</summary>
    internal interface IPull { Vector3 Pull(Vector3 at); }
    internal static class StarWind
    {
        /// <summary>The gust of the room (set by the show of the floor), and who is sheltered from it (a test player at a rail: its hands are not real).</summary>
        internal static Func<Vector3, Vector3> Gust; internal static Func<Vector3, bool> Sheltered; static PitRun of; static readonly Func<Vector3, Vector3> all = At; internal static Func<Vector3, Vector3> For(PitRun run) { of = run; return all; }
        static Vector3 At(Vector3 at) { if (of == null || Sheltered != null && Sheltered(at)) return Vector3.zero; var sum = Gust == null ? Vector3.zero : Gust(at); foreach (var f in of.Foes) if (!f.Dead && f.Brain is IPull p) sum += p.Pull(at); return Vector3.ClampMagnitude(sum, 4f); }
        internal static void Reset() { Gust = null; Sheltered = null; }
    }

    /// <summary>What the regulars share: they float while there is no gravity, and when it comes back whoever hangs in the air falls, hard.</summary>
    internal abstract class StarBrain : SeaBrain
    {
        internal static int By = -1; /* who turned it on: the bill goes to them */ internal static int Slammed; bool knew, light; protected bool Falling; protected bool Zero { get { return Run.Water.Space; } }
        /// <summary>Where the target will be; without gravity also up and down.</summary>
        protected new Vector3 Ahead(float speed, float share = 1f) { var at = base.Ahead(speed, share); var t = T; if (t == null || !Zero) return at; at.y += t.Velocity.y * (Vector3.Distance(Me.Middle, t.Chest) / Mathf.Max(1f, speed)) * share * Run.Level.Lead; return at; }
        protected virtual void Turned(bool space) { }
        // ---- room 05: the lever is a weapon. Up: they are swept off their feet and hang there, helpless, glowing, for some seconds. After that they come sailing, but down only slowly: nobody follows a fling. Down: all of them drop.
        /// <summary>Host: this is the room with the levers. Many: how many the last pull has caught (more of them, more harm for each).</summary>
        internal static bool Levers; internal static int Many; internal const float HangFor = 7.5f, Softly = .9f; float hung = -1f, sink, sway; /// <summary>Every machine: it hangs in the air and can do nothing.</summary>
        internal bool Hanging { get { return Zero && Me.Is(PitMood.Stunned) && Me.Is(PitMood.Air); } } /// <summary>One after the other, never all at once: whoever is slow back to the lever meets one of them, not six.</summary>
        bool fresh; /* it came in while everything floats: nobody swept it off its feet, it only has to look round first */ protected float HangTime { get { return (fresh ? 2.6f : HangFor + Me.Id * 7 % 5 * 1.1f) * Mathf.Clamp(Run.Level.Tell, .8f, 1.3f); } }
        /// <summary>The floor far below (PitRun.OnFloor looks only twelve meters down).</summary>
        float Deep(Vector3 at) { RaycastHit hit; return Physics.Raycast(at + Vector3.up * .4f, Vector3.down, out hit, 40f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.point.y : at.y; } internal float High { get { return Me.Pos.y - Deep(Me.Pos); } }
        /// <summary>Called by everybody's Frame.</summary>
        protected void Gravity(float dt)
        {
            bool now = Zero; if (now && Run.Water.Flow == null) Run.Water.Flow = StarWind.For(Run); if (!knew) { knew = true; fresh = now; light = now; Turned(now); sink = Me.Pos.y; if (now && Levers && Run.Host && !Me.Dead) Me.Rethink(Hang()); return; } if (now != light) { light = now; fresh = false; Turned(now); if (Run.Host && !Me.Dead) { if (now && Levers) { Me.Rethink(null); Me.Rethink(Hang()); } else if (!now && High > .9f) { Me.Rethink(null); Me.Rethink(Crash()); } } }
            if (Run.Host && Levers && now && !Me.Is(PitMood.Air) && Me.Pos.y < sink - Softly * dt) Me.Pos.y = sink - Softly * dt; sink = Me.Pos.y; Dangle(dt);
        }
        /// <summary>Host: up it goes, turning over, a different height for each, and there it hangs until it has found its balance.</summary>
        IEnumerator Hang()
        {
            Free(); Falling = false; Hold(PitMood.Open, false); Hold(PitMood.Hot, false); Hold(PitMood.Stunned, true); Hold(PitMood.Air, true); Me.Rest(); var from = Me.Pos; var room = Run.Floor.Rooms[Mathf.Max(0, Me.Room)]; float foot = Deep(from), top = Mathf.Max(from.y, foot + 4.4f + Me.Id * 37 % 100 * .026f); top = Mathf.Min(top, foot + 7.6f); var aside = new Vector3(Rnd(-.7f, .7f), 0f, Rnd(-.7f, .7f)); if (!Run.Quiet && Me.Id % 2 == 0) Me.Say("_hurt", .7f);
            for (float t = 0f, most = HangTime; t < most; t += Dt) { float k = 1f - Mathf.Exp(-1.7f * t); var to = new Vector3(from.x, Mathf.Lerp(from.y, top, k) + .14f * Mathf.Sin(t * 1.4f + Me.Id), from.z) + aside * k; to = Run.Floor.Inside(to, Me.Room, Me.Radius, Me.Tall); Me.Vel = Me.Want = Vector3.zero; if (!Physics.CheckSphere(to + (Me.Keel ? Vector3.zero : Vector3.up * (Me.Tall * .5f)), .25f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) Me.Pos = to; yield return null; }
            Hold(PitMood.Air, false); Hold(PitMood.Stunned, false); Me.Rest(); sink = Me.Pos.y;
        }
        /// <summary>Every machine: what hanging looks like. It turns head over heels, shines, and the arrows below it say what comes next; it flickers before it has itself back.</summary>
        void Dangle(float dt)
        {
            if (!Hanging) { if (hung >= 0f) { hung = -1f; Me.Lit = 0f; Me.Rig.Glow = 1f; } if (sway != 0f) { sway = Mathf.MoveTowards(sway, 0f, dt * 3f); Pose(sway); } return; }
            hung = hung < 0f ? 0f : hung + dt; sway = Mathf.MoveTowards(sway, 1f, dt * 1.6f); Pose(sway); bool ends = hung > HangTime - 1.6f; float beat = .5f + .5f * Mathf.Sin(hung * (ends ? 22f : 5f)); Me.Lit = ends ? 1.8f * beat : 1f + .35f * beat; Me.Rig.Glow = ends ? 1f + 1.6f * beat : 1.7f + .3f * beat; if (Run.Quiet || (halo -= dt) > 0f) return; halo = .3f; var at = Me.Middle; Fx.Pop(PitBit.Ring, at, Me.Radius * 1.3f, Me.Radius * 2.3f, .55f, Fade(ends ? StarShots.Hot : StarShots.Gold, .75f));
            for (int i = 0; i < 2; i++) { var a = at + Vector3.down * (Me.Tall * .55f + .3f + .5f * i); Fx.Line(a, a + Vector3.down * .45f, .1f, .34f, Fade(StarShots.Gold, .8f)); }
        }
        float halo; void Pose(float k) { float a = (hung < 0f ? 0f : hung) * 1.3f + Me.Id; if (Me.Keel) { Roll = Mathf.DeltaAngle(0f, k * hung * (Me.Id % 2 == 0 ? 95f : -80f)); if (hung < 0f) Roll = 0f; } else { Roll = 34f * k * Mathf.Sin(a); Lean = 26f * k * Mathf.Sin(a * .8f + 1f); } }
        IEnumerator Crash()
        {
            Falling = true; Free(); Hold(PitMood.Stunned, false); Hold(PitMood.Open, false); Hold(PitMood.Air, true); if (Me.Model.Has("stun")) Me.Act("stun", 1f, true); float half = Me.Keel ? Me.Tall * .35f : 0f, foot = Deep(Me.Pos) + half, high = Me.Pos.y - foot, v = 0f; for (float t = 0f; t < 1.6f && Me.Pos.y > foot + .01f; t += Dt) { v += 20f * Dt; Me.Vel = Me.Want = Vector3.zero; Me.Pos = new Vector3(Me.Pos.x, Mathf.Max(foot, Me.Pos.y - v * Dt), Me.Pos.z); yield return null; }
            Hold(PitMood.Air, false); Falling = false; Run.Script?.Tell("slammed", Me.Id, Mathf.RoundToInt(high * 100f), Me.Pos); Slammed++; Me.Wound(Mathf.Clamp(Levers ? 24f * high : 38f * high, 60f, Levers ? 165f : 230f) * (Levers ? Many > 2 ? 1.5f : Many > 1 ? 1.25f : 1f : 1f), Me.Middle, Vector3.down, PitPain.Bash, By, 0f); if (Me.Dead) yield break; Hold(PitMood.Open, true); yield return Reel(2.2f); Hold(PitMood.Open, false); Me.Rest();
        }
        /// <summary>Host: a light, a song or a loud lily: it does nothing for a while, and everything hurts it more.</summary>
        internal void Daze(float seconds) { if (!Run.Host || Me.Dead || Falling || Hanging || Dozes) return; Me.Rethink(Dazed(seconds)); }
        IEnumerator Dazed(float seconds) { Free(); Hold(PitMood.Hot, false); Hold(PitMood.Open, true); if (Me.Model.Has("stun")) Me.Act("stun", 1f, true); else Me.Rest(); for (float t = 0f; t < seconds; t += Dt) { Me.Go(Vector3.zero); yield return null; } Hold(PitMood.Open, false); Me.Rest(); }
        /// <summary>Round the target on a slanted path, always looking at it.</summary>
        protected IEnumerator Orbit(float radius, float up, float seconds, float pace = .8f) { if (T == null) { yield return .3f; yield break; } if (Zero && Me.Age > 12f && Me.SinceHurt > 9f) { radius = Mathf.Min(radius, 2.1f); up = Mathf.Min(up, .5f); } /* nobody has touched it for a while: it gets bold and comes within reach of a fist */ float side = Chance(.5f) ? 1f : -1f, a = Bearing(T); for (float t = 0f; t < seconds && T != null; t += Dt) { a += side * 34f * Dt; if (Me.Bumped) { Me.Bumped = false; side = -side; } var goal = Round(T, a, radius, up + .5f * Mathf.Sin(Me.Age * 1.3f + Me.Id)); Me.Go(Vector3.ClampMagnitude((goal - Me.Pos) * 1.8f, Me.Speed * pace)); Me.Face(T.Feet); yield return null; } }
        /// <summary>Its turn to attack: true in Turn. Hovers about while it waits.</summary>
        protected IEnumerator Queue(float radius, float up, float most = 3f, bool melee = false) { Turn = false; for (float t = 0f; t < most && T != null; t += .35f) { if (Run.Tokens.Take(Me, Me.Target, melee)) { Turn = true; yield break; } yield return Orbit(radius, up, .35f); } }
        /// <summary>One movement for warning and deed: it winds up slowly with the first half of the clip, then the whole clip comes quickly, its event .3 s after the glint and with the last aim (friends get both).</summary>
        protected IEnumerator Windup(string clip, string e, float warn, bool stoppable = true, string glint = null, float lead = 0f, bool follow = true)
        {
            const float snap = .32f; int c = Me.Model.Clip(clip); if (c < 0 || T == null) yield break; float at = EventAt(clip, e, .4f), want = Mathf.Max(.25f, warn * Run.Level.Tell - snap) + (Watched ? 0f : .35f); Me.Say("_tell"); Me.Act(clip, Mathf.Clamp(at * .45f / want, .06f, 2f), true, T.Chest); if (Contact == null) Hold(PitMood.Hot, true); for (float t = 0f; t < want; t += Dt) { if (T != null && follow) Me.Face(T.Feet); yield return null; }
            Run.Glint(Me, glint, stoppable); if (T != null) Me.Act(clip, Mathf.Clamp(at / snap, .3f, 5f), true, lead > 0f ? Ahead(lead, .8f) : T.Chest); yield return Still(snap + .05f); if (Contact == null) Hold(PitMood.Hot, false);
        }
        internal override void Frame(float dt) { if (!Me.Dead) Gravity(dt); }
        internal override bool Tumbles { get { return Me.Model.Size < 2.4f; } }
        /// <summary>Is somebody's shot weapon a thing that was thrown (a bottle, a record), not a bullet?</summary>
        protected static bool Thrown(PitShot s) { return s.Friendly && !s.Gone && s.Kind.Prop != null; }
    }

    /// <summary>UNIDENTIFIED FRYING OBJECT: a pan with a fried egg at the wheel. The question: where is it soft? The answer: from below; hit the red plate and it flips.</summary>
    internal sealed class Ufo : StarBrain
    {
        const int WordTook = 100; int turns; internal override float Shy { get { return 3.4f; } }
        internal override void Setup() { Afloat(300f); Stagger = 0f; GutsInk = StarShots.Orange; Guts = PitBit.Drop; On("spit", "fire", () => { Me.Say("_do"); Shoot(StarShots.Oil, "mouth", Me.Aim, 3, 20f); }); On("beam", "grab", Take); }
        /// <summary>On every machine, for its own bodies: whoever still stands under it when the light goes off loses what they hold.</summary>
        void Take()
        {
            if (Me.Loot != null) return; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = b.Chest - Me.Pos; if (PitNav.Flat(d).magnitude > 1.15f || d.y > .4f || d.y < -4f) continue; int n = Floor1Brain.Steal(b); b.Hurt(4f, Me.Pos, PitPain.Shock, PitNav.Flat(d).normalized * 1f); if (n < 0) continue; Me.Loot = Floor1Brain.Goods[n]; if (Run.Host) Heard(WordTook + n, b); else Run.Net?.Word(Me, WordTook + n); return; }
        }
        internal override void Heard(int word, PitBody from) { if (word < WordTook || word - WordTook >= Floor1Brain.Goods.Length) return; Me.Loot = Floor1Brain.Goods[word - WordTook]; Run.Net?.Tell("loot", Me.Id, 0, Vector3.zero, Me.Loot); if (from == null) return; robbed = from.Index; keeps = 0f; Run.Script?.Tell("robbed", Me.Id, robbed, Me.Pos, Me.Loot); }
        /* 0.5.1: nothing a UFO takes is ever gone. It says so, one sees what it carries, and it comes back to whoever it belonged to: when the UFO is beaten, or by itself after a while. */
        const float Keeps = 14f; int robbed = -1; float keeps, shine; PitRig prize; string prizeOf;
        /// <summary>Host: the thing goes back to where its owner can reach it.</summary>
        void Return()
        {
            string what = Me.Loot; if (!Run.Host || what == null || robbed < 0 || robbed >= Run.Bodies.Count) return; var b = Run.Bodies[robbed]; if (!b.Standing) { if (Me.Dead) robbed = -1; return; } robbed = -1; Me.Loot = null; Run.Net?.Tell("loot", Me.Id, 0, Vector3.zero, "");
            var way = PitNav.Flat(b.Look); way = way.sqrMagnitude < .01f ? Vector3.forward : way.normalized; var at = b.Chest + way * 1.1f; if (!Run.Floor.Clear(b.Chest, at + way * .3f)) at = b.Chest + way * .3f; if (Zero) at += Vector3.down * .5f; else { var foot = Run.OnFloor(at); at = foot.y < b.Feet.y - 1f ? b.Feet : foot; } Run.Items.Put(what, at, 0f, false); Run.Script?.Tell("returned", b.Index, 0, at + Vector3.up * .35f, what);
        }
        internal override void Died(int by) { Return(); }
        /// <summary>Every machine: what it carries hangs below it, with a light nobody can miss.</summary>
        void Prize(float dt)
        {
            if (Me.Loot != null && Me.Loot.Length == 0) Me.Loot = null; if (Run.Host && Me.Loot != null && robbed >= 0 && (keeps += dt) > Keeps) Return(); if (Run.Quiet) return; if (prizeOf != Me.Loot) { prizeOf = Me.Loot; prize?.Dispose(); prize = null; var m = prizeOf == null ? null : Run.Prop(PitWear.Plain(prizeOf)); if (m != null) prize = new PitRig(m, Run.Stage, "Prize"); } if (Me.Loot == null) return;
            var at = Me.Pos + Vector3.down * .75f; if (prize != null) { prize.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, Me.Age * 90f, 20f)); prize.Light = Color.white; prize.Step(dt); } if ((shine -= dt) > 0f) return; shine = .25f; Fx.Pop(PitBit.Ring, at, .25f, .8f, .45f, StarShots.Gold); Fx.Line(Me.Pos, at, .05f, .28f, Fade(StarShots.Gold, .8f));
        }
        internal override void Gone() { prize?.Dispose(); prize = null; }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } yield return Orbit(Few ? 3.6f : 4.6f, Zero ? .5f : 1f, Rnd(.7f, 1.4f)); yield return Queue(4.4f, .8f); if (!Turn || T == null) { Free(); yield break; } turns++;
            bool alone = true; foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Kind == "ufo" && f.Loot != null) alone = false; if (turns % 3 == 0 && Me.Loot == null && alone)
            {
                yield return FlyTo(() => T == null ? Me.Pos : T.Head + Vector3.up * 1.5f, .45f, 2.6f, 1.5f); if (T == null || PitNav.Flat(T.Feet - Me.Pos).magnitude > 1.4f) { Free(); yield break; } yield return Windup("beam", "grab", 1.25f, false, null, 0f, false); yield return Still(.35f); Me.Rest(); Free(); yield return FlyTo(() => T == null ? Me.Pos : Round(T, Bearing(T), 5f, 1.4f), .8f, 1.6f, 1.3f); yield break;
            }
            yield return Windup("spit", "fire", .95f, true, "mouth", 7.5f); yield return Still(.3f); Me.Rest(); Free(); yield return Orbit(4.8f, 1.2f, Rnd(.8f, 1.6f));
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.4f : Hanging ? 1.25f : 1f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && !Me.Is(PitMood.Open) && !Falling && !Hanging && (OnWeak(at) || pain != PitPain.Shot && at.y < Me.Pos.y - .05f) && Me.Hp - amount > 0f) Me.Rethink(Flip()); return amount; }
        IEnumerator Flip() { Hold(PitMood.Open, true); Me.Act("flip", 1f, true); yield return Still(2.1f); Hold(PitMood.Open, false); Me.Rest(); }
        float puff; internal override void Frame(float dt)
        {
            base.Frame(dt); if (Me.Dead) return; Tilt(dt, 24f, 4f); Prize(dt); if (!Falling && !Hanging && !Me.Is(PitMood.Hot)) Lost(dt); if (Run.Quiet) return; if (Doing("beam") && Me.Rig.ActionTime < .75f && (puff -= dt) < 0f) { puff = .04f; for (int i = 0; i < 2; i++) { float a = Run.Fx.R(0f, 6.28f), r = 1.05f * Mathf.Sqrt(Run.Fx.R(0f, 1f)); var foot = new Vector3(Me.Pos.x + Mathf.Cos(a) * r, Me.Pos.y - Run.Fx.R(1.6f, 2.9f), Me.Pos.z + Mathf.Sin(a) * r); Fx.Line(Me.Pos + Vector3.down * .15f, foot, .05f, .16f, new Color(1f, .9f, .35f, .5f)); } }
        }
    }

    /// <summary>COSMO-NAUGHT: a cocktail glass in moon boots. The question: when? The answer: he laughs at his own shots; when he leans back, break the glass.</summary>
    internal sealed class CosmoNaught : StarBrain
    {
        sealed class Glass { public Vector3 From, Edge, Aim; public float At, For; public PitRig Rig; } readonly List<Glass> sliding = new List<Glass>(); int shots; Vector3 a, b, home; bool bar; internal override float Shy { get { return 3.2f; } }
        internal override void Setup() { Tough(1.3f); Stagger = .7f; ReelSeconds = 1.3f; Me.TurnRate = 300f; GutsInk = StarShots.Pink; Guts = PitBit.Drop; Vector3 behind; float y; bar = Run.Floor.Mark(Me.Room, "slide1", out a, out y) & Run.Floor.Mark(Me.Room, "slide2", out b, out y) & Run.Floor.Mark(Me.Room, "bar1", out behind, out y) && Mathf.Abs(Me.Pos.x - behind.x) < 1.4f; home = Me.Pos; On("slide", "throw", Slide); On("lob", "fire", () => Shoot(StarShots.DrinkBall, "handR", Me.Aim, 3, 26f)); }
        /// <summary>Every machine for itself, from the same aim: the glass runs along the counter until it is level with you, and then comes over.</summary>
        void Slide()
        {
            Me.Say("_do"); if (!bar) { Shoot(StarShots.Drink, "handR", Me.Aim); return; } float x = (a.x + b.x) * .5f, y = Mathf.Max(a.y, b.y) + .12f; var edge = new Vector3(x + .42f, y, Mathf.Clamp(Me.Aim.z, Mathf.Min(a.z, b.z), Mathf.Max(a.z, b.z))); var from = new Vector3(x, y, Me.Pos.z); var g = new Glass { From = from, Edge = edge, Aim = Me.Aim, For = Mathf.Max(.25f, Vector3.Distance(from, edge) / 8f) }; if (!Run.Quiet) { var m = Run.Prop("drink"); if (m != null) { g.Rig = new PitRig(m, Run.Stage, "Drink"); g.Rig.Light = Run.Floor.LightAt(from); } } sliding.Add(g);
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } var spot = bar ? new Vector3(home.x, Me.Pos.y, Mathf.Clamp(T.Feet.z + Rnd(-3.5f, 3.5f), Mathf.Min(a.z, b.z) + .8f, Mathf.Max(a.z, b.z) - .8f)) : Vector3.zero;
            if (bar) yield return WalkTo(spot, .5f, 2.2f, 1.2f); else if (Far > 8f || !SeesT) yield return Approach(6.5f, 3f, 1.3f); else yield return Circle(5f, Rnd(.6f, 1.2f), .8f); yield return Rest(.2f); for (float t = 0f; t < 2.5f && !Run.Tokens.Take(Me, Me.Target, false); t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } if (T == null) { Free(); yield break; }
            bool lob = shots % 3 == 2 || !bar && Chance(.4f); yield return Windup(lob ? "lob" : "slide", lob ? "fire" : "throw", .95f, true, "handR", lob ? 8f : 8.5f); yield return Still(.4f); Free(); shots++; if (shots % 2 == 0) { Hold(PitMood.Open, true); Me.Act("laugh", .8f, true); Run.Script?.Tell("sound", 90, 0, Me.Middle, "glass_clink"); yield return Still(1.9f); Hold(PitMood.Open, false); Me.Rest(); } else { Me.Rest(); yield return Rest(Rnd(.3f, .8f)); }
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : 1f; } bool cracked;
        internal override void Frame(float dt)
        {
            base.Frame(dt); for (int i = sliding.Count - 1; i >= 0; i--) { var g = sliding[i]; g.At += dt; float k = Mathf.Clamp01(g.At / g.For); var at = Vector3.Lerp(g.From, g.Edge, k); if (g.Rig != null) { g.Rig.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, g.At * 220f, 0f)); g.Rig.Step(dt); if ((int)(g.At * 14f) != (int)((g.At - dt) * 14f)) Fx.Burst(PitBit.Drop, at + Vector3.up * .2f, 1, .8f, .05f, .3f, StarShots.Pink, 4f); } if (k < 1f && !Me.Dead) continue; if (!Me.Dead) { var who = T; if (who != null) g.Aim = Vector3.Lerp(g.Aim, who.Chest + who.Velocity * (Vector3.Distance(at, who.Chest) / StarShots.Drink.Speed * Run.Level.Lead), .8f); /* it looks once more when it leaves the counter */ Run.Shots.Fire(StarShots.Drink, at + Vector3.up * .1f, PitShots.Lob(at, g.Aim, StarShots.Drink.Speed, StarShots.Drink.Fall), Me, Me.Target); } g.Rig?.Dispose(); sliding.RemoveAt(i); }
            if (!cracked && Me.Share < .5f && !Me.Dead) { cracked = true; if (!Run.Quiet) { Run.Sound.Play("glass_crack", Me.Middle, .9f); Fx.Burst(PitBit.Star, Me.Middle, 8, 3f, .08f, .6f, StarShots.Cream, 6f); } }
        }
        internal override void Fell(Vector3 push) { if (!Run.Quiet) { Run.Sound.Play("glass_burst", Me.Middle, .8f); Fx.Burst(PitBit.Star, Me.Middle, 18, 4.5f, .1f, .9f, StarShots.Cream, Zero ? 0f : 7f); Fx.Burst(PitBit.Drop, Me.Middle, 16, 3.5f, .12f, .8f, StarShots.Pink, Zero ? 0f : 7f); } } internal override void Gone() { foreach (var g in sliding) g.Rig?.Dispose(); sliding.Clear(); }
    }

    /// <summary>MOONWALKER: a moon that comes at you backwards, ever so smooth, and shows you only its rock. The question: when does he show his face? The answer: at the end, he turns to kick.</summary>
    internal sealed class MoonWalker : StarBrain
    {
        bool faces; internal override float Shy { get { return 2.6f; } } internal override bool Worth { get { return faces || Me.Is(PitMood.Open) || Me.Is(PitMood.Stunned) || T != null && Vector3.Distance(T.Chest, Me.Middle) > 4f; } } /* from afar his back can be shot as well, he only takes more while he looks */ readonly PitBlow kick = new PitBlow { Damage = 13f, Reach = 1.9f, Arc = 75f, Low = 0f, High = 1.8f, Push = 6f, Sound = "thump" };
        internal override void Setup() { Me.TurnRate = 620f; Stagger = .8f; ReelSeconds = 1.6f; Guts = PitBit.Puff; GutsInk = StarShots.Cream; Me.Heft = 2f; On("kick", "strike", () => { if (T == null || SeesT) Swing(kick); }); } protected override void Turned(bool space) { Me.Flying = space; }
        /* the spin clip ends turned by half a circle: the moment the next clip begins, the foe itself is turned instead, without a blend, so nobody sees the seam */ bool cut; internal override float Blend { get { return cut ? 0f : .1f; } }
        internal override void Began(string clip) { cut = clip == "kick" && Doing("spin"); if (cut) { Me.FaceNow(Me.Yaw + 180f); Me.NetYaw = Me.Yaw; } if (clip == "kick") Me.Say("_do"); }
        void Back(Vector3 at) { var d = Me.Pos - at; if (PitNav.Flat(d).sqrMagnitude > .01f) Me.Face(Me.Pos + d); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } faces = false; Me.Act("glide", 1f, true); float wave = Rnd(0f, 6f), pace = Few ? 1.25f : 1.05f; for (float t = 0f; t < 7f && T != null; t += Dt)
            {
                if (!SeesT) { Me.Walk(T.Feet, pace); Back(T.Feet); yield return null; continue; } /* never through a wall: round by the door */
                var goal = Zero ? T.Chest + Vector3.down * (Me.Tall * .55f) : T.Feet; var d = goal - Me.Pos; if (!Zero) d.y = 0f; float far = d.magnitude; if (far < 1.75f && Run.Tokens.Take(Me, Me.Target, true)) break; var side = Vector3.Cross(Vector3.up, d.normalized) * (.45f * Mathf.Sin(t * 1.9f + wave)); if (far > 1.6f) { if (Zero) Me.Go((d.normalized + side).normalized * Me.Speed * pace); else { Me.Walk(Me.Pos + (d.normalized + side) * Mathf.Min(far, 2.2f), pace); if (Me.Bumped) { Me.Bumped = false; Me.Walk(T.Feet, pace); } } } Back(T.Feet); yield return null;
            }
            if (T == null || !SeesT) { Free(); yield return .2f; yield break; } faces = true; Me.Say("_tell"); float want = Mathf.Max(.7f, .95f * Run.Level.Tell) + (Watched ? 0f : .3f); int c = Me.Model.Clip("spin"); Me.Act("spin", c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T.Chest); Hold(PitMood.Hot, true); bool shown = false; for (float t = 0f; t < want; t += Dt) { if (T != null) Back(T.Feet); if (!shown && t > want - .33f) { shown = true; Run.Glint(Me, "face", true); } yield return null; }
            yield return Do("kick", 1f, T == null ? Me.Aim : T.Chest); Hold(PitMood.Hot, false); Free(); Hold(PitMood.Open, true); Me.Act("bow", 1f, true); for (float t = 0f; t < 1.9f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Hold(PitMood.Open, false); faces = false; Me.Rest(); /* off again, a little way; on EASY far enough to breathe */ for (float t = 0f, most = Run.Level.Tell > 1f ? 2.6f : .8f; t < most && T != null; t += Dt) { var away = Me.Pos - T.Feet; if (!Zero) away.y = 0f; Me.Go(away.normalized * Me.Speed * .9f); Back(T.Feet); yield return null; }
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Hanging ? 1.3f : Me.Is(PitMood.Open) || faces ? 1.35f : 1f; } /// <summary>Hanging head down he cannot keep his back turned: all of him is soft.</summary>
        internal override PitHitKind Skin(int shape, PitHitKind kind) { return Hanging && kind == PitHitKind.Armor ? PitHitKind.Body : base.Skin(shape, kind); }
        internal override void Frame(float dt) { base.Frame(dt); if (Me.Dead || Falling || Hanging) return; if (Zero) Lost(dt); if (!Run.Quiet && Zero && (dust -= dt) < 0f) { dust = .25f; Fx.Burst(PitBit.Puff, Me.Pos + Vector3.up * .1f, 1, .2f, .1f, .8f, new Color(.95f, .92f, .8f, .4f), 0f); } } float dust;
    }

    /// <summary>COMET ME BRO: a comet with a gym body. The question: which way? The answer: he flexes at you, three dashes like a pinball; step aside, and hit him when he is out of breath.</summary>
    internal sealed class CometBro : StarBrain
    {
        readonly PitBlow slam = new PitBlow { Damage = 11f, Push = 5f, Pain = PitPain.Fire, Sound = "thump" }; Vector3 way; float smoke; internal override float Shy { get { return 4f; } } internal override bool Worth { get { return !Doing("dash"); } }
        internal override void Setup() { Afloat(500f); Tough(1.25f); Stagger = 0f; GutsInk = StarShots.Orange; Guts = PitBit.Star; }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } yield return Orbit(5.6f, .4f, Rnd(.5f, 1.2f), 1f); yield return Queue(5.6f, .5f); if (!Turn || T == null) { Free(); yield break; } float want = Mathf.Max(.7f, 1f * Run.Level.Tell) + (Watched ? 0f : .35f); Me.Say("_tell"); int c = Me.Model.Clip("flex"); Me.Act("flex", c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T.Chest); for (float t = 0f; t < want; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; }
            for (int n = 0; n < 3 && T != null; n++)
            {
                var goal = n == 0 ? T.Chest : Ahead(12.5f, n == 1 ? .8f : .5f); /* the later ones go where you are heading: whoever only keeps circling is hit, whoever turns when the line shows is not */ way = (goal - Me.Pos).normalized; float reach = Mathf.Min(Vector3.Distance(goal, Me.Pos) + 4.5f, 15f); Run.Script?.Tell("dashline", Me.Id, 0, Me.Pos + way * reach); Hold(PitMood.Hot, true); Run.Glint(Me, null, true); for (float t = 0f; t < (n == 0 ? .5f : .42f) * Mathf.Max(.8f, Run.Level.Tell); t += Dt) { Me.Face(Me.Pos + way); Me.Go(-way * .6f); yield return null; }
                swept = 0; Me.Act("dash", 1f, true, Me.Pos + way * reach); for (float gone = 0f; gone < reach; gone += 12.5f * Dt) { Me.Bumped = false; Me.Go(way * 12.5f); Me.Face(Me.Pos + way); yield return null; if (Me.Bumped && gone > 1.2f) break; } Hold(PitMood.Hot, false); Me.Act("bounce", 1.4f); Run.Script?.Tell("sound", 70, 0, Me.Pos, "thump"); for (float t = 0f; t < .32f; t += Dt) { Me.Go(-way * 2f); yield return null; }
            }
            Free(); Hold(PitMood.Open, true); Me.Act("puff", 1f, true); for (float t = 0f; t < 2.6f; t += Dt) { if (T != null) { Me.Face(T.Feet); float far = Vector3.Distance(T.Chest, Me.Pos); if (far > 5f) Me.Go((T.Chest - Me.Pos).normalized * 1.6f); } yield return null; } Hold(PitMood.Open, false); Me.Rest();
        }
        internal override void Began(string clip) { if (clip == "dash") { swept = 0; Me.Say("_do"); was = Me.Pos; } } Vector3 was; internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : 1f; }
        internal override void Frame(float dt) { base.Frame(dt); if (Me.Dead) return; if (Doing("dash")) Sweep(was, Me.Pos, .5f, slam); was = Me.Pos; Tilt(dt, 40f); if (!Falling && !Me.Is(PitMood.Hot)) Lost(dt, 8f); if (Run.Quiet || (smoke -= dt) > 0f) return; smoke = Doing("dash") ? .02f : .09f; Fx.Burst(PitBit.Star, Me.Pos - Me.Vel.normalized * .35f, 1, .4f, Doing("dash") ? .3f : .16f, .5f, Doing("dash") ? StarShots.Hot : StarShots.Orange, 0f, -Me.Vel * .1f); }
    }

    /// <summary>MASS HYSTERIA: five little planets screaming round nothing. The question: what does it eat? The answer: everything. It pulls you in and screams you out; let it swallow something heavy, and it chokes.</summary>
    internal sealed class MassHysteria : StarBrain, IPull, IGulp
    {
        int eaten, turns; float streak, snore; /// <summary>Every machine (the script tells "sleeps"): it hangs there and snores until somebody is too loud.</summary>
        internal bool Asleep; internal override bool Dozes { get { return Asleep; } } internal override bool Worth { get { return !Asleep && base.Worth; } } internal override float Shy { get { return 4.5f; } } float pulling; bool Pulls { get { return pulling > .5f && !Me.Dead; } }
        internal override void Setup() { Afloat(140f); Tough(1.75f); Stagger = 0f; Me.Heft = 4f; GutsInk = StarShots.Mint; Guts = PitBit.Ring; On("scream", "burst", Out); }
        void Out() { Me.Say("_do"); int n = 9; for (int i = 0; i < n; i++) { float a = Me.Yaw + i * 360f / n, up = i % 3 == 0 ? 24f : i % 3 == 1 ? -20f : 2f; var way = Quaternion.Euler(-up, a, 0) * Vector3.forward; if ((i == 0 || i == 1 || i == n - 1) && (Me.Aim - Me.Pos).sqrMagnitude > .5f) way = Quaternion.LookRotation(Me.Aim - Me.Pos) * Quaternion.Euler(0f, i == 0 ? 0f : i == 1 ? 13f : -13f, 0f) * Vector3.forward; /* three of them are meant for you */ Run.Shots.Fire(StarShots.Scream, Me.Pos, way * StarShots.Scream.Speed, Me, Me.Target); } foreach (var b in Run.Bodies) if (b.Owned && b.Standing) { var d = b.Chest - Me.Pos; if (d.magnitude < 3.2f) b.Hurt(12f, Me.Pos, PitPain.Noise, d.normalized * 6f); } if (!Run.Quiet) { Fx.Pop(PitBit.Ring, Me.Pos, 1f, 7f, .5f, StarShots.Mint); Fx.Pop(PitBit.Star, Me.Pos, 1f, 3.4f, .2f, Color.white); } }
        public Vector3 Pull(Vector3 at) { if (!Pulls) return Vector3.zero; var d = Me.Pos - at; float far = d.magnitude; return far < .6f || far > 14f ? Vector3.zero : d / far * Mathf.Lerp(2.7f, .8f, far / 14f); } public bool Gulps(Vector3 at) { return Pulls && Vector3.Distance(at, Me.Pos) < 1.5f; } public void Gulp(PitFoe what) { eaten++; }
        protected override IEnumerator Life()
        {
            if (Asleep) { Me.Go(Vector3.zero); yield return .2f; yield break; } if (T == null) { yield return .3f; yield break; } yield return Orbit(5.5f, .2f, turns == 0 ? .8f : Rnd(1f, 2f), .9f); yield return Queue(5.5f, .2f, 4f); if (!Turn || T == null) { Free(); yield break; } if (turns++ % 2 == 0) { yield return Loud(); if (Me.Share < .5f) yield return Loud(); /* hurt, it sings the line twice */ Free(); Me.Rest(); yield break; } /* first a song for you, then the thirst */ eaten = 0; Me.Say("_tell"); Run.Glint(Me, "middle", false); Me.Act("pull", 1f, true, T.Chest); Hold(PitMood.Hot, true); for (float t = 0f; t < 4.6f; t += Dt) { if (T != null) Me.Face(T.Feet); Me.Go(Vector3.zero); if (eaten > 0) { Hold(PitMood.Hot, false); Free(); yield return Choke(); yield break; } yield return null; }
            yield return Loud(); Free(); Me.Rest(); yield return Orbit(5f, .6f, 1.4f, .6f);
        }
        IEnumerator Choke() { Me.Act("full", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "masshysteria_gulp"); Me.Wound(Me.Most * .34f, Me.Pos, Vector3.zero, PitPain.Bash, -1, 0f); if (Me.Dead) yield break; Hold(PitMood.Open, true); if (Me.Model.Has("stun")) Me.Act("stun", 1f, true); yield return Still(3.6f); Hold(PitMood.Open, false); yield return Loud(); /* and out it comes again */ Me.Rest(); }
        IEnumerator Loud() { Me.Say("_tell"); Hold(PitMood.Hot, true); Me.Act("full", 1f, true, T == null ? Me.Aim : T.Chest); Run.Glint(Me, "middle", false); for (float t = 0f, most = Mathf.Max(.6f, .85f * Run.Level.Tell) + (Watched ? 0f : .3f); t < most; t += Dt) { if (T != null) Me.Face(T.Feet); Me.Go(Vector3.zero); yield return null; } yield return Do("scream", 1f, T == null ? (Vector3?)null : Ahead(6f, 1f)); Hold(PitMood.Hot, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : 1f; }
        internal override void Frame(float dt) { base.Frame(dt); if (Me.Dead) return; if (Asleep) { Snore(dt); return; } pulling = Doing("pull") ? pulling + dt : 0f; if (!Falling && !Me.Is(PitMood.Hot)) Lost(dt, 8f); if (Run.Quiet || !Pulls || (streak -= dt) > 0f) return; streak = .03f; var at = Me.Pos + Run.Fx.Sphere() * Run.Fx.R(3f, 7f); Fx.Line(at, at + (Me.Pos - at).normalized * 1.2f, .03f, .35f, Fade(StarShots.Mint, .55f)); }
        /// <summary>A bubble grows and shrinks at its mouth, slowly; little rings rise from it.</summary>
        void Snore(float dt) { Me.Rig.Glow = .55f; if (Run.Quiet) return; float k = .5f + .5f * Mathf.Sin(Me.Age * 1.5f); var at = Me.Rig.Point("mouth") + Me.Front * (.25f + .2f * k); Fx.Pop(PitBit.Disc, at, .10f + .30f * k, .10f + .30f * k, dt + .012f, Fade(StarShots.Water, .55f)); Fx.Pop(PitBit.Ring, at, .11f + .32f * k, .11f + .32f * k, dt + .012f, Color.white); if ((snore -= dt) > 0f) return; snore = 1.1f; Fx.Burst(PitBit.Swirl, at + Vector3.up * .3f, 1, .35f, .16f, 2.2f, Fade(StarShots.Cream, .8f), -.5f); }
        internal void Wake() { Asleep = false; Me.Rig.Glow = 1f; if (!Run.Quiet) { Fx.Pop(PitBit.Star, Me.Pos, 1f, 5f, .25f, Color.white); Me.Say("_do"); } }
    }
    /// <summary>Whoever can swallow a moon or a ball of water that drifts into its middle (host).</summary>
    internal interface IGulp { bool Gulps(Vector3 at); void Gulp(PitFoe what); }

    /// <summary>ROVER: a planet rover that is a dog. The question: how do I get behind it? The answer: throw anything, it has to fetch it; the battery sits at its back.</summary>
    internal sealed class Rover : StarBrain
    {
        readonly PitBlow bite = new PitBlow { Damage = 11f, Reach = 1.25f, Arc = 70f, Low = 0f, High = 1.5f, Push = 3f, Sound = "hit" }, ram = new PitBlow { Damage = 9f, Push = 5f, Sound = "thump" }; PitShot ball; Vector3 thrown; float bored; bool fetching; internal static int Fetched; internal override float Shy { get { return 3f; } }
        internal override void Setup() { Me.TurnRate = 330f; Stagger = .6f; ReelSeconds = 1.4f; Me.Heft = 2.4f; Guts = PitBit.Spark; GutsInk = StarShots.Water; On("snatch", bite); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Me.Loot == null && Chance(.35f)) { Me.Act("bark", 1f); Me.Say("_tell"); yield return Rest(.7f); } yield return Claim(true, 3.4f, 3f); if (!Turn || T == null) { Free(); yield break; }
            if (Far > 3.4f && Chance(.6f))
            {   // The red dot: it wanders over your chest, stays, and then he comes.
                float want = Mathf.Max(.8f, 1.05f * Run.Level.Tell) + (Watched ? 0f : .35f); int c = Me.Model.Clip("aim"); Me.Act("aim", c < 0 ? 1f : Me.Model.Clips[c].Seconds / want, true, T.Chest); bool shown = false; for (float t = 0f; t < want; t += Dt) { if (T != null && t < want - .25f) { Me.Face(T.Feet); Me.Aim = T.Chest; } if (!shown && t > want - .33f) { shown = true; Run.Glint(Me, "eye", true); } yield return null; }
                swept = 0; yield return Charge(7.5f, 1.5f, 40f, "run", 2.5f); Free(); if (Crashed) { Hold(PitMood.Open, true); Me.Act("stagger", 1f, true); yield return Still(1.8f); Hold(PitMood.Open, false); } Me.Rest(); yield return Rest(.5f); yield break;
            }
            yield return Approach(1.35f, 2.6f, 1.25f); if (Far < 1.9f) { yield return Windup("snatch", "strike", .7f, true, "mouth"); yield return Still(.25f); } Me.Rest(); Free(); yield return Circle(3.6f, Rnd(.5f, 1.1f), 1f);
        }
        /// <summary>He sees something fly. He cannot help it.</summary>
        IEnumerator Fetch()
        {
            fetching = true; Fetched++; Run.Script?.Tell("rover", Me.Id); Me.Say("_tell"); Hold(PitMood.Open, true); Hold(PitMood.Hot, false); Me.Act("fetch", 1f, true); for (float t = 0f; t < 3.2f && PitNav.Flat(thrown - Me.Pos).magnitude > .8f; t += Dt) { if (ball != null && !ball.Gone) thrown = Run.Floor.Inside(ball.At, Me.Room, .5f, 1f); Me.Walk(thrown, 2f); Me.Face(thrown); yield return null; }
            Me.Act("sit", 1f, true); var away = T == null ? Me.Front : PitNav.Flat(Me.Pos - T.Feet).normalized; for (float t = 0f; t < 2.6f; t += Dt) { Me.Face(Me.Pos + away); yield return null; } Hold(PitMood.Open, false); Me.Rest(); fetching = false; bored = 6f;
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.4f : 1f; }
        internal override void Began(string clip) { if (clip == "run") { swept = 0; was = Me.Pos; } if (clip == "snatch") Me.Say("_do", .8f); } Vector3 was; float dot;
        internal override void Frame(float dt)
        {
            base.Frame(dt); if (Me.Dead) return; if (Doing("run")) Sweep(was + Vector3.up * .6f, Me.Pos + Vector3.up * .6f, .5f, ram); was = Me.Pos; bored -= dt; if (Run.Host && !fetching && bored < 0f && !Falling && !Me.Is(PitMood.Stunned)) foreach (var s in Run.Shots.Live) if (Thrown(s) && s.Age < .7f && !s.Back && Vector3.Distance(s.At, Me.Pos) < 14f) { ball = s; thrown = Run.OnFloor(Run.Floor.Inside(s.At + s.V.normalized * 5f, Me.Room, .8f, 1f)); Me.Rethink(Fetch()); break; }
            if (!fetching && Me.Is(PitMood.Open) && Doing("idle")) Hold(PitMood.Open, false); if (Run.Quiet) return; if (Doing("aim")) { var eye = Me.Rig.Point("eye"); var to = Me.Aim; Fx.Line(eye, to, .025f, .06f, new Color(1f, .12f, .1f, .8f)); Fx.Pop(PitBit.Disc, to, .09f, .07f, .07f, new Color(1f, .1f, .1f, 1f)); } if (Me.Is(PitMood.Open) && (dot -= dt) < 0f) { dot = .22f; Beacon(Me.Rig.Point("battery"), .26f, .3f); }
        }
        internal override bool Tumbles { get { return false; } }
    }

    /// <summary>
    /// The yellow levers of room 05, both things to grab and things to hit. All of them move together: down is gravity, and whoever hangs in the air falls; up, and everything floats.
    /// After a pull all of them rest for a moment; the gold ring and the little bell say when they work again. One of them hangs head down from the ceiling.
    /// </summary>
    internal sealed class GravityLever : PitBrain
    {
        internal override bool Thing { get { return true; } }
        internal const int WordPull = 40; internal const float Pause = 2.2f, Near = .55f; /// <summary>Host: the script says what it does.</summary>
        internal static Action<int> Pulled; /// <summary>The time (Run.Clock) from which they can be pulled again, on every machine.</summary>
        internal static float Again; /* every machine sets it again when gravity turns */ internal static void Slip() { Pulled?.Invoke(-1); } float tick; bool down, rang; internal override float Shy { get { return .5f; } } internal override bool Worth { get { return false; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; Guts = PitBit.Star; GutsInk = StarShots.Gold; Me.Hp = Me.Most = 1e6f; Again = 0f; if (!Physics.Raycast(Me.Pos + Vector3.up * .3f, Vector3.down, 3f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) Roll = 180f; /* no floor below: it hangs from the ceiling */ } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } internal override void Drive(float dt) { }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f) Use(by); return 0f; } internal override void Heard(int word, PitBody from) { if (word == WordPull) Use(from == null ? -1 : from.Index); }
        internal bool Ready { get { return Run.Clock >= Again; } } internal Vector3 Grip { get { return Me.Rig == null ? Me.Middle : Me.Rig.Point("grip"); } } internal bool Overhead { get { return Roll != 0f; } } internal void Use(int by) { if (!Ready || !Run.Host || Pulled == null) return; Again = Run.Clock + Pause; Pulled(by); }
        // A hand has to close at the lever, or just before: a fist that only drifts past pulls nothing.
        static readonly float[] shut = new float[2]; static int stamp = -1; static void Fists(PitSelf you, float dt) { if (stamp == Time.frameCount) return; stamp = Time.frameCount; for (int h = 0; h < 2; h++) shut[h] = you.Hands[h].Grip > .55f ? shut[h] + dt : 0f; }
        internal override void Frame(float dt)
        {
            bool now = !Run.Water.Space; if (now != down || Me.Age < .1f) { if (Me.Age >= .1f) { Again = Mathf.Max(Again, Run.Clock + Pause); rang = false; } down = now; Me.Rig.Play(down ? "down" : "up", 1f, true); } var grip = Me.Rig.Point("grip"); bool ready = Ready; Me.Lit = ready ? .7f : 0f; foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you == null) continue; Fists(you, dt); if (!ready || !b.Standing) continue; for (int h = 0; h < 2; h++) if (shut[h] > 0f && shut[h] < .45f && Vector3.Distance(you.Hands[h].At, grip) < Near) { shut[h] = 9f; PitSelf.Buzz(h, 1f, .15f); if (Run.Host) Use(b.Index); else { Again = Run.Clock + .5f; Run.Net?.Word(Me, WordPull); } return; } }
            if (Run.Quiet) return; if (ready && !rang) { rang = true; if (Me.Age > 1f) { Run.Sound.Play("weak_ping", grip, .5f); Fx.Pop(PitBit.Star, grip, .3f, 1.3f, .3f, StarShots.Gold); } } if ((tick -= dt) > 0f) return; tick = ready ? .5f : .2f; if (ready) Fx.Pop(PitBit.Ring, grip, .2f, 1f, .6f, StarShots.Gold); else { float k = Mathf.Clamp01((Again - Run.Clock) / Pause); Fx.Pop(PitBit.Ring, grip, .15f + .7f * k, .12f + .7f * k, .2f, new Color(1f, .4f, .25f, .6f)); }
        }
        internal override bool LastStand(int by) { Me.Hp = Me.Most; return true; }
    }

    /// <summary>A little moon or a ball of water that hangs about. Push it, hit it, or let something suck it in: down the wrong throat it does a lot.</summary>
    internal sealed class Adrift : PitBrain
    {
        internal override bool Thing { get { return true; } }
        internal const int WordPush = 32; Vector3 home, v; internal bool Loose; /// <summary>Host: something throws it (a loud lily, a bumper).</summary>
        internal void Blow(Vector3 push) { Off(); v = Aim(push.normalized) * push.magnitude; } float touched, tick, taken; bool Moon { get { return Me.Kind == "moon"; } } internal override float Shy { get { return 2f; } } internal override bool Worth { get { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is IPull p && p.Pull(Me.Pos).sqrMagnitude > .1f) return !Loose; return false; } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; home = Me.Pos; Guts = Moon ? PitBit.Puff : PitBit.Drop; GutsInk = Moon ? StarShots.Cream : StarShots.Water; GutsCount = 22; Me.Hp = Me.Most = 1e5f; } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; }
        void Off() { if (Loose) return; Loose = true; if (Moon) Run.Script?.Tell("sound", 90, 0, Me.Pos, "thump"); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount <= 0f) return 0f; Off(); var b = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; var way = b == null ? (Me.Pos - at).normalized : (Me.Pos - b.Chest).normalized; taken += amount; v += Aim(way) * Mathf.Clamp(amount * .035f, .5f, 2.6f); if (!Moon && taken > 200f) Run.Kill(Me, -1, Vector3.zero); return 0f; }
        internal override void Heard(int word, PitBody from) { if (word != WordPush || from == null) return; Off(); v = Aim(from.Look.normalized) * 4.5f; }
        /// <summary>A little help: roughly toward whoever swallows is toward them.</summary>
        Vector3 Aim(Vector3 way) { foreach (var f in Run.Foes) { if (f.Dead || !(f.Brain is IGulp)) continue; var d = f.Rig.Point("mouth") - Me.Pos; if (Vector3.Angle(way, d) < 50f) return Vector3.Slerp(way, d.normalized, .8f); } return way; }
        internal override void Drive(float dt)
        {
            Vector3 pull = Vector3.zero; IGulp mouth = null; foreach (var f in Run.Foes) { if (f.Dead) continue; if (f.Brain is IPull p) pull += p.Pull(Me.Pos); if (f.Brain is IGulp g && g.Gulps(Me.Pos)) mouth = g; } if (mouth != null && (Loose || !Moon)) { mouth.Gulp(Me); Run.Kill(Me, -1, Vector3.zero); return; }
            if (!Loose && pull.sqrMagnitude > .3f && !Moon) Off(); if (!Loose) { Me.Pos = home + new Vector3(Mathf.Sin(Me.Age * .5f + Me.Id) * .2f, Mathf.Sin(Me.Age * .7f + Me.Id * 2f) * .25f, 0f); return; }
            v *= Mathf.Exp(-.4f * dt); if (pull.sqrMagnitude > .04f) v = Vector3.Lerp(v, pull.normalized * (Moon ? 7.5f : 5f), 1f - Mathf.Exp(-1.8f * dt)); v = Vector3.ClampMagnitude(v, 9f); var step = v * dt; RaycastHit hit; float wide = Mathf.Max(.2f, Me.Radius * .8f); if (step.sqrMagnitude > 1e-7f && Physics.SphereCast(Me.Pos, wide, step.normalized, out hit, step.magnitude + .05f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) v = Vector3.Reflect(v, hit.normal) * .55f + hit.normal * .3f; else Me.Pos += step; var inside = Run.Floor.Inside(Me.Pos, Me.Room, .5f, .8f); if ((inside - Me.Pos).sqrMagnitude > .001f) { Me.Pos = inside; v *= -.4f; } Me.FaceNow(Me.Yaw + v.magnitude * 24f * dt);
        }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; touched -= dt; if (touched < 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; float wide = Me.Radius + .3f; Vector3 on; bool near = b.Miss(Me.Pos, Me.Pos, out on) < Me.Radius + .1f; if (you != null) for (int h = 0; h < 2; h++) near |= Vector3.Distance(you.Hands[h].At, Me.Pos) < wide; if (!near) continue; touched = .6f; if (you != null) { PitSelf.Buzz(0, .5f, .08f); PitSelf.Buzz(1, .5f, .08f); } if (Run.Host) Heard(WordPush, b); else Run.Net?.Word(Me, WordPush); break; }
            if (!Run.Quiet) { float room = (Vector3.Distance(Run.Eye, Me.Pos) - .14f) / (Me.Model.Size * Me.Scale * .62f); if (room < 1f) Me.Rig.Root.localScale = Vector3.one * (Me.Scale * Mathf.Max(.04f, room)); } /* nobody ever looks at it from inside: it makes itself small in front of a face */
            if (Run.Quiet || !Moon || (tick -= dt) > 0f) return; tick = .55f; Fx.Pop(PitBit.Ring, Me.Pos, Me.Radius * .9f, Me.Radius * 2.2f, .5f, Fade(StarShots.Gold, .7f));
        }
        static Color Fade(Color c, float a) { c.a = a; return c; }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; if (!Moon) Run.Sound.Play("swim_splash", Me.Pos, .8f); Fx.Burst(Moon ? PitBit.Puff : PitBit.Drop, Me.Pos, 24, 4f, .16f, 1f, Moon ? StarShots.Cream : StarShots.Water, 0f); }
    }

    /// <summary>Room 08: a rock (some are guitars, some are amplifiers) that comes at the van. Shoot it before it is here.</summary>
    internal sealed class SpaceRock : PitBrain
    {
        internal static Vector3 Van; internal static float Pace = 1f; internal static Action<PitFoe> Crash; Vector3 way; float speed, spin; internal override float Shy { get { return 0f; } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; Guts = PitBit.Puff; GutsInk = new Color(.75f, .68f, .62f); GutsCount = 26; Me.Hp = Me.Most = (Me.Kind == "rock_a" ? 150f : 205f) * Run.Level.Health * (1f + .1f * (Run.Players - 1)); speed = (7.5f + (Me.Id % 5) * .6f) * Pace; spin = 20f + Me.Id * 37 % 50; }
        protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; }
        internal override void Drive(float dt)
        {
            var goal = Van + new Vector3((Me.Id * 7 % 5 - 2) * .5f, .9f, .6f); var d = goal - Me.Pos; if (way == Vector3.zero) way = d.normalized; way = Vector3.RotateTowards(way, d.normalized, .5f * dt, 0f); Me.Pos += way * speed * dt; Me.FaceNow(Me.Yaw + spin * dt); if (d.magnitude < 2.6f || Vector3.Dot(way, d) < 0f) { Crash?.Invoke(Me); Run.Kill(Me, -1, Vector3.zero); }
        }
        float tick; internal override void Frame(float dt) { Lean = Me.Age * spin * .7f; if (Me.Dead || Run.Quiet || (tick -= dt) > 0f) return; tick = .3f; if (Vector3.Distance(Me.Pos, Van) < 24f) { Fx.Pop(PitBit.Ring, Me.Pos, 1.4f, 2.6f, .3f, Fade(StarShots.Hot, .8f)); } } static Color Fade(Color c, float a) { c.a = a; return c; }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; Run.Sound.Play("rock_crack", Me.Pos, 1f); Fx.Burst(PitBit.Puff, Me.Pos, 22, 6f, .8f, .9f, new Color(.75f, .7f, .65f, .7f), 0f); Fx.Burst(PitBit.Star, Me.Pos, 12, 9f, .3f, .7f, StarShots.Gold, 0f); Fx.Pop(PitBit.Star, Me.Pos, 1f, 5f, .2f, Color.white); }
    }
}
#endif
