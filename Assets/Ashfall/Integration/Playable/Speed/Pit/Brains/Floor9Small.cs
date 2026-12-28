#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor9(Dictionary<string, Func<PitBrain>> table)
        {
            table["taxidermy"] = () => new Brains.Taxidermy(); table["jaywalker"] = () => new Brains.Jaywalker(); table["alleygator"] = () => new Brains.AlleyGator(); table["firehydra"] = () => new Brains.FireHydra(); table["watch"] = () => new Brains.NightWatch(); table["skyscraper"] = () => new Brains.SkyScraper(); table["trafficjam"] = () => new Brains.TrafficJam(); table["kingconga"] = () => new Brains.KingConga(); table["trafficlight"] = () => new Brains.GreenLight(); table["washer"] = () => new Brains.Washer(); table["speakerbox"] = () => new Brains.SkyThing();
            // Noises: borrowed from whoever sounds most like them, until they have their own.
            Lend("taxidermy", "baggagecase", "baggagecase_tell_charge", "baggagecase_do_charge"); Lend("jaywalker", "oddsock", "oddsock_tell_leap", "oddsock_do_leap"); Lend("alleygator", "binbelly", "binbelly_tell_belly", "baggagecase_do_chomp"); Lend("firehydra", "wobble", "popstar_tell_inflate", "swim_splash"); Lend("watch", "mrtick", "mrtick_tell_strike", "mrtick_do_strike"); Lend("skyscraper", "klepto", "klepto_tell_snatch", "swim_splash"); Lend("trafficjam", "mamahoard", "mamahoard_tell_slamL", "mamahoard_do_slamL"); Lend("kingconga", "mamahoard", "headliner_tell", "boom");
            PitSound.Like["kingconga_idle"] = PitSound.Like["kingconga_move"] = PitSound.Like["trafficjam_move"] = PitSound.Like["taxidermy_idle"] = ""; foreach (string thing in new[] { "trafficlight", "washer" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[thing + what] = ""; PitSound.Like["trafficlight_hurt"] = "weak_ping"; PitSound.Like["washer_hurt"] = "armor_tink";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What BLOCK PARTY throws.</summary>
    internal static class BlockShots
    {
        internal static readonly Color Taxi = new Color(1f, .80f, .18f), Jam = new Color(.86f, .10f, .24f), Water = new Color(.55f, .85f, 1f), Pink = new Color(1f, .30f, .72f), Mint = new Color(.45f, 1f, .78f), Warm = new Color(1f, .74f, .36f);
        /// <summary>Soap: a slow round blob one can sidestep; in the eyes it stays for a moment.</summary>
        internal static readonly PitShotKind Soap = new PitShotKind("soapblob") { Prop = "", Speed = 9f, Fall = 7f, Damage = 4f, Radius = .24f, Life = 4f, Splash = .9f, SplashDamage = 3f, Push = 1f, Ink = new Color(.9f, .97f, 1f), Pain = PitPain.Goo, Trail = PitBit.Ring, Sound = "swim_splash", Landed = Soaped };
        /// <summary>A car out of the jar.</summary>
        internal static readonly PitShotKind Car = new PitShotKind("spitcar") { Prop = "car1", Speed = 12f, Fall = 9f, Damage = 4f, Radius = .45f, Life = 5f, Splash = 1.8f, SplashDamage = 3f, Push = 5f, Ink = Jam, Pain = PitPain.Bash, Spin = 200f, Size = .4f, Stoppable = false, Sound = "thump", Landed = Dented };
        /// <summary>The round door of a washing machine: it flies at whoever stands before it, and that is not you.</summary>
        internal static readonly PitShotKind Lid = new PitShotKind("washerdoor") { Speed = 14f, Damage = 55f, Radius = .5f, Life = 1.6f, Push = 6f, Ink = Mint, Pain = PitPain.Bash, Spin = 700f, Sound = "armor_tink", Pierce = true };
        /// <summary>A hubcap: for whoever thinks nobody can reach them up there. One can shoot it out of the air.</summary>
        internal static readonly PitShotKind Cap = new PitShotKind("hubcap") { Prop = "disc", Speed = 15f, Damage = 9f, Radius = .2f, Push = 2f, Life = 4f, Spin = 900f, Ink = Taxi, Pain = PitPain.Bash, Sound = "armor_tink" };
        /// <summary>An empty can, kicked over the street: for whoever keeps away from sneakers.</summary>
        internal static readonly PitShotKind Can = new PitShotKind("kickedcan") { Prop = "drink", Speed = 12f, Fall = 3f, Damage = 7f, Radius = .17f, Push = 1.5f, Life = 4f, Spin = 620f, Ink = Mint, Pain = PitPain.Bash, Sound = "armor_tink" };
        /// <summary>A ticket for standing still, from a helicopter.</summary>
        internal static readonly PitShotKind Ticket = new PitShotKind("ticketshot") { Prop = "ticket", Speed = 11f, Damage = 7f, Radius = .16f, Push = 1f, Life = 5f, Spin = 300f, Ink = Pink, Pain = PitPain.Cut, Sound = "paper_hit" };
        static void Soaped(PitRun run, PitShot shot, PitBody b) { if (b != null && b.Owned) b.InkFor = Mathf.Max(b.InkFor, 1.1f); if (!run.Quiet) run.Fx.Burst(PitBit.Ring, shot.At, 14, 2.6f, .16f, 1.1f, new Color(.95f, .98f, 1f, .8f), -.6f); }
        static void Dented(PitRun run, PitShot shot, PitBody b) { if (run.Quiet) return; run.Sound.Play("armor_tink", shot.At, 1f); run.Fx.Sparks(shot.At, Vector3.up, 12, Warmth); run.Fx.Burst(PitBit.Drop, shot.At, 12, 4f, .16f, .8f, Jam, 7f); } static Color Warmth { get { return new Color(1f, .8f, .35f); } }
    }

    /// <summary>What everybody on this floor shares: their blows fall on the beat of the music, a hook of the grapple finds its place on them, a crash can stop them.</summary>
    internal abstract class BlockBrain : SkyBrain, IPitHooked
    {
        /// <summary>Winds up so that the deed's event falls exactly on a beat, at least so many seconds away: whoever hears the music knows when.</summary>
        protected IEnumerator Timed(string tell, string clip, string e, float least, bool stoppable, string glint = null, Func<Vector3> aim = null, float follow = .3f)
        {
            float hit = EventAt(clip, e, .25f), want = Mathf.Max(.45f, least * Run.Level.Tell) + (Watched ? 0f : .3f); double at = Next(1, want + hit); want = Mathf.Clamp(Until(at) - hit, .35f, 2.4f); int c = Me.Model.Clip(tell); if (c >= 0) Me.Act(tell, Mathf.Clamp(Me.Model.Clips[c].Seconds / want, .2f, 3f), true, T != null ? T.Chest : Me.Aim); Hold(PitMood.Hot, true); bool shown = false; Me.Say("_tell");
            for (float t = 0f; t < want; t += Dt) { if (T != null && t < want - follow) Me.Face(T.Feet); if (!shown && t > want - .32f) { shown = true; Run.Glint(Me, glint, stoppable); } yield return null; } Hold(PitMood.Hot, false); Me.Say("_do", .9f); yield return Do(clip, 1f, aim != null ? aim() : T != null ? T.Chest : Me.Aim);
        }
        protected bool At(Vector3 hit, string point, float near) { Vector3 at; return Me.Rig.TryPoint(point, out at) && (hit - at).sqrMagnitude < near * near * Me.Scale * Me.Scale; }
        protected void Loop3(string clip) { if (!Doing(clip)) Me.Act(clip, 1f, true); }
        /// <summary>Lies open for so long.</summary>
        protected IEnumerator Lies(string clip, float seconds) { Hold(PitMood.Open, true); Me.Act(clip, 1f, true); yield return Still(seconds); Hold(PitMood.Open, false); }
        protected static bool Fake(PitBody b) { return b is PitPuppet || PitTest.Driving; }
        protected static void Shove(PitBody b, Vector3 v) { if (b is PitSelf) SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); else { var p = b as PitPuppet; if (p != null) p.Push += v; } }
        /// <summary>Where a hook would hold now; false: nothing to hook.</summary>
        public virtual bool Hook(out Vector3 at) { at = Vector3.zero; return false; } public virtual void Hooked(PitBody by) { }
        /// <summary>A small one comes along on the rope: lands stunned one step before whoever pulls.</summary>
        protected IEnumerator Reeled(PitBody by) { if (by == null) yield break; Hold(PitMood.Open, true); var to = by.Feet + PitNav.Flat(Me.Pos - by.Feet).normalized * 1.5f; yield return Leap(to, .8f, Mathf.Clamp(Vector3.Distance(Me.Pos, to) / 13f, .25f, .8f), false); Hold(PitMood.Open, false); yield return Reel(1.6f); }
        internal override void Began(string clip) { }
        /// <summary>Somebody who stands high or flies: what crawls on the ground has to have an answer for them.</summary>
        protected PitBody High9(float least) { PitBody best = null; float most = least; foreach (var b in Run.Bodies) { if (!b.Standing || Vector3.Distance(b.Feet, Me.Pos) > 34f) continue; float h = b.Feet.y - Me.Pos.y; if (h > most && Run.Floor.Clear(Me.Middle, b.Chest)) { most = h; best = b; } } return best; }
    }

    /// <summary>TAXIDERMY, a taxi stuffed like a moose. The question: how do you turn a taxi? The answer: by its door. Hook the yellow ring, he spins half round and shows the meter on his rump. Without a hook: step aside, he needs a wall to stop.</summary>
    internal sealed class Taxidermy : BlockBrain
    {
        readonly PitBlow ram = new PitBlow { Damage = 13f, Push = 7f, Radius = 1.1f, High = 1.5f, Stoppable = false, Sound = "thump" }; int turn; float spunAt = -9f, tick; bool Dizzy { get { return Doing("hooked") || Doing("spun"); } } internal override float Shy { get { return 5f; } }
        internal override void Setup()
        {
            Me.Heft = 9f; Me.TurnRate = 260f; Stagger = 0f; Guts = PitBit.Fluff; GutsInk = BlockShots.Taxi; GutsCount = 30; ContactEvery = 1.2f; On("park", new PitBlow { Damage = 12f, Reach = 2.1f, Arc = 180f, High = 1.5f, Push = 4f, Stoppable = false, Then = b => b.Slow(1.2f, .5f) }, "land"); On("park", "land", () => { if (Run.Quiet) return; Run.Shake(Me.Pos, .9f); Run.Fx.Dust(Me.Pos, 1.4f, new Color(.7f, .65f, .75f, .7f)); Run.Sound.Play("thump", Me.Pos, 1f); }); On("crash", "land", () => { if (!Run.Quiet) Run.Fx.Sparks(Me.Rig.Point("mouth"), -Me.Front, 14, BlockShots.Taxi); });
        }
        internal override void Began(string clip) { Contact = clip == "charge" ? ram : null; if (clip == "charge") Me.Say("_do"); if (clip == "rear" && Me.Aim.y > Me.Pos.y + 2.4f) { var from = Me.Rig.Point("mouth") + Vector3.up * .6f; Run.Shots.Fire(BlockShots.Cap, from, (Me.Aim - from).normalized * BlockShots.Cap.Speed, Me, Me.Target); Me.Say("_do"); } }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (High9(1.8f) != null) { yield return Cap9(); yield return Rest(Rnd(1f, 1.6f)); yield break; } turn++; if (Far > 13f) yield return Approach(11f, 3f, 1f); yield return Claim(true, 6.5f, 3.5f); if (!Turn || T == null) { Free(); yield break; }
            if (Far < 4.2f || turn % 3 == 0 && Far < 7f) { yield return Wind("rear", .75f, false, true, "mouth"); if (T == null) { Free(); yield break; } var to = Me.Pos + Vector3.ClampMagnitude(PitNav.Flat(T.Feet - Me.Pos), 4.5f); yield return Leap(to, .9f, .44f, false, "park"); yield return Lies("parked", 1.7f); Me.Rest(); yield return Do("getup"); }
            else { yield return Wind("tell", .85f, false, true, "mouth"); Me.TurnRate = 60f; yield return Charge(8.2f, 3f, 20f, "charge", 5.5f); Me.TurnRate = 260f; if (Crashed) { yield return Do("crash"); yield return Lies("spun", 1.4f); Me.Rest(); } }
            Free(); yield return Rest(Rnd(.9f, 1.5f));
        }
        /// <summary>He rears, and the cap comes off his fore wheel, on a beat.</summary>
        IEnumerator Cap9() { var b = High9(1.8f); if (b == null) yield break; Me.Target = b.Index; yield return Wind("tell", .8f, true, true, "mouth"); if (T == null) yield break; double at = Next(1, .1f); while (Until(at) > .02f) { Me.Face(T.Feet); yield return null; } yield return Do("rear", 1.6f, Ahead(BlockShots.Cap.Speed, .7f)); Me.Rest(); }
        public override bool Hook(out Vector3 at) { at = Vector3.zero; if (Me.Dead || Dizzy || Run.Clock - spunAt < 4f) return false; Vector3 l = Me.Rig.Point("doorL"), r = Me.Rig.Point("doorR"); at = (l - Run.Eye).sqrMagnitude < (r - Run.Eye).sqrMagnitude ? l : r; return true; }
        /// <summary>Host: the door flies open, and he turns as if it were a sail.</summary>
        public override void Hooked(PitBody by) { if (Me.Dead || Dizzy) return; spunAt = Run.Clock; Free(); Me.Rethink(Spin(by)); }
        IEnumerator Spin(PitBody by)
        {
            Hold(PitMood.Air, false); Me.Act("hooked", 1f, true); float to = by == null ? Me.Yaw + 180f : Mathf.Atan2(Me.Pos.x - by.Feet.x, Me.Pos.z - by.Feet.z) * Mathf.Rad2Deg, from = Me.Yaw, by2 = Mathf.DeltaAngle(from, to); if (Mathf.Abs(by2) < 60f) by2 += by2 < 0f ? -360f : 360f; for (float t = 0f; t < .72f; t += Dt) { Me.FaceNow(from + by2 * Mathf.SmoothStep(0f, 1f, (t - .16f) / .5f)); yield return null; } Me.FaceNow(from + by2); Me.Set(PitMood.Open, true); Me.Act("spun", 1f, true); for (float t = 0f; t < 2.7f; t += Dt) { Me.FaceNow(from + by2); yield return null; } Me.Set(PitMood.Open, false); Me.Rest();
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool weak = shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; return weak ? 1.15f : Me.Is(PitMood.Open) ? 1f : pain == PitPain.Shot ? .65f : .9f; }
        internal override void Frame(float dt) { if (Me.Dead || Run.Quiet) return; if (Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("meter"), .5f, dt); else if ((tick -= dt) < 0f && Run.Near(Me.Pos)) { tick = BeatSeconds; Fx.Pop(PitBit.Star, Me.Rig.Point("meter"), .1f, .3f, .15f, BlockShots.Pink); } if (Doing("charge")) for (int i = 0; i < 1; i++) Fx.Dust(Me.Pos - Me.Front * 1.2f, .5f, new Color(.6f, .55f, .7f, .5f)); }
    }

    /// <summary>JAYWALKER: a blue jay with sneakers and headphones. He walks through everything, one step a beat, right through your line of fire, and kicks whoever stands in his way. The answer: let him walk into the others.</summary>
    internal sealed class Jaywalker : BlockBrain
    {
        Vector3 to; float stuck; int cans; internal override float Shy { get { return 2.6f; } } internal override bool Tumbles { get { return true; } }
        internal override void Setup() { Guts = PitBit.Feather; GutsInk = new Color(.35f, .55f, 1f); GutsCount = 16; Me.Heft = .8f; On("kick", new PitBlow { Damage = 11f, Reach = 1.7f, Arc = 55f, Push = 6f, Lift = .4f }); On("kick", "strike", () => { if (PitNav.Flat(Me.Aim - Me.Pos).magnitude < 3f) return; var from = Me.Pos + Vector3.up * .45f + Me.Front * .6f; Run.Shots.Fire(BlockShots.Can, from, PitShots.Lob(from, Me.Aim, BlockShots.Can.Speed, BlockShots.Can.Fall), Me, Me.Target); if (!Run.Quiet) Run.Sound.Play("armor_tink", from, .8f); }); cans = Me.Id % 3; }
        protected override IEnumerator Enter() { yield return Still(Rnd(0f, .4f)); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (cans++ % 2 == 1 && Far > 4.5f && Far < 17f && SeesT) { /* something lies there, and he has sneakers */ yield return Claim(false, 5f, .6f); if (Turn && T != null) { yield return Timed("tell", "kick", "strike", .7f, true, null, () => Ahead(BlockShots.Can.Speed, .5f)); Free(); yield return Rest(Rnd(.3f, .7f)); if (T == null) yield break; } else Free(); } var way = PitNav.Flat(T.Feet - Me.Pos); var side = Vector3.Cross(Vector3.up, way.normalized) * (Me.Id % 2 == 0 ? .9f : -.9f); to = T.Feet + (Few && way.magnitude > 9f ? Vector3.zero : way.normalized * Rnd(3.5f, 6f)) + side; int n = Run.Floor.Nav.Nearest(to, 5f); if (n >= 0) to = Run.Floor.Nav.Place(n); stuck = 0f;
            for (float t = 0f; t < 8f && PitNav.Flat(to - Me.Pos).magnitude > .9f && T != null; t += Dt)
            {
                Me.Walk(to, Few ? 1.25f : 1f); var other = Into(); if (other != null) { yield return Bump(other); yield break; } if (Far < 1.9f && Mathf.Abs(T.Feet.y - Me.Pos.y) < 1.4f && SeesT && Run.Tokens.Take(Me, Me.Target, true)) { yield return Timed("tell", "kick", "strike", .5f, true); Free(); yield return Rest(Rnd(.5f, .9f)); yield break; }
                stuck = Me.Vel.magnitude < .25f ? stuck + Dt : 0f; if (stuck > .8f) { if (Chance(.5f) && Me.Model.Has("bump")) yield return Do("bump"); break; } yield return null;
            }
            if (Me.Model.Has("look")) yield return Do("look");
        }
        PitFoe Into() { foreach (var f in Run.Foes) if (f != Me && !f.Dead && !f.Flying && f.Targetable && PitNav.Flat(f.Pos - Me.Pos).magnitude < f.Radius + Me.Radius + .12f && Mathf.Abs(f.Pos.y - Me.Pos.y) < 1f && Vector3.Dot(PitNav.Flat(f.Pos - Me.Pos), Me.Front) > .1f && Run.Clock - bumped > 6f) return f; return null; } float bumped = -9f;
        /// <summary>He did not look. Now both lie there.</summary>
        IEnumerator Bump(PitFoe f) { bumped = Run.Clock; if (f.Brain is Jaywalker j) j.bumped = Run.Clock; yield return Do("bump"); if (!f.Dead && f.Model.Size < 2.4f && !f.Is(PitMood.Safe)) f.Stun(1.3f); Hold(PitMood.Open, true); yield return Do("tripped"); Hold(PitMood.Open, false); }
        public override bool Hook(out Vector3 at) { at = Me.Middle; return !Me.Dead && !Me.Is(PitMood.Stunned | PitMood.Air); } public override void Hooked(PitBody by) { if (!Me.Dead) { Free(); Me.Rethink(Reeled(by)); } }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.4f : 1f; }
    }

    /// <summary>ALLEY GATOR, who lives in a trash can. The question: what does he eat? The answer: anything. Throw something down his throat while it is open, and his belly swells out over the rim. The lid keeps off bullets, but a hook takes it with it.</summary>
    internal sealed class AlleyGator : BlockBrain
    {
        const int WordFed = 41; bool lidless; int turn; float sat; internal override float Shy { get { return 3.2f; } } internal override bool Worth { get { return !Doing("hidden"); } } bool Shut { get { return Doing("hidden") || Doing("peek"); } }
        internal override void Setup()
        {
            Stagger = 0f; Me.Heft = 7f; Me.TurnRate = 300f; Guts = PitBit.Confetti; GutsInk = new Color(.45f, .85f, .35f); GutsCount = 20; On("bite", new PitBlow { Damage = 11f, Reach = 2.3f, Arc = 38f, Push = 4f, High = 2.4f }); On("bite", "strike", () => { if (Me.Aim.y < Me.Pos.y + 2.6f) return; var from = Me.Rig.Point("mouth"); Run.Shots.Fire(BlockShots.Cap, from, (Me.Aim - from).normalized * BlockShots.Cap.Speed, Me, Me.Target); }); On("sweep", new PitBlow { Damage = 9f, Reach = 2.5f, Arc = 180f, High = .8f, Push = 6f, Stoppable = false }); On("pop", "burst", () => { if (!Run.Quiet) { Run.Sound.Play("armor_tink", Me.Middle, 1f); Fx.Burst(PitBit.Confetti, Me.Middle + Vector3.up * .5f, 14, 5f, .16f, .9f, GutsInk, 7f); } });
            On("munch", "gulp", () => { if (!Run.Quiet) { Run.Sound.Play("alleygator_do", Me.Rig.Point("mouth"), 1f); Fx.Pop(PitBit.Star, Me.Rig.Point("mouth"), .3f, 1.5f, .25f, BlockShots.Pink); } }); On("burp", "shock", () => { Run.Hazards.Ring(Me.Pos, 5f, 5f, 0f, 3f, new Color(.6f, 1f, .4f), PitPain.Noise); if (!Run.Quiet) Fx.Burst(PitBit.Puff, Me.Rig.Point("mouth"), 12, 3f, .5f, 1f, new Color(.6f, .9f, .4f, .6f), -.4f, Me.Front); });
        }
        protected override IEnumerator Enter() { Me.Act("hidden", 1f, true); Hold(PitMood.Safe, true); for (float t = 0f; t < 2.5f && Far > 5.5f; t += Dt) yield return null; if (Me.Model.Has("peek")) yield return Do("peek"); yield return Pop(); }
        IEnumerator Pop() { yield return Do("pop"); Hold(PitMood.Safe, false); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; if (High9(1.8f) != null) { fed = false; var b = High9(1.8f); Me.Target = b.Index; yield return Timed("tell", "bite", "strike", .85f, true, "mouth", () => Ahead(BlockShots.Cap.Speed, .7f)); yield return Rest(Rnd(1f, 1.6f)); yield break; } bool high = Mathf.Abs(T.Feet.y - Me.Pos.y) > 1.8f; if (Far > 3f && !high)
            {
                // Lid on, and the can comes sliding.
                if (!lidless) { yield return Do("duck"); Hold(PitMood.Safe, true); Me.Act("hidden", 1f, true); } for (float t = 0f; t < 4f && T != null && Far > 1.9f; t += Dt) { Me.Walk(Goal, lidless ? 1.3f : 1.9f); if (!lidless) Loop3("hidden"); yield return null; } if (!lidless) { yield return Still(.25f); yield return Pop(); } if (T == null) yield break;
            }
            yield return Claim(true, 2.6f, 2.5f); if (!Turn || T == null) { Free(); yield break; } if (turn % 3 == 0 && Far < 3f) yield return Timed("tellsweep", "sweep", "strike", .75f, false, "tail"); else { fed = false; yield return Timed("tell", "bite", "strike", .85f, true, "mouth"); }
            Free(); yield return Rest(Rnd(1f, 1.7f));
        }
        bool fed;
        /// <summary>Something that was thrown (or a fist, or the hook) meets his open mouth.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return amount; if (Doing("tell") && !fed && (pain != PitPain.Shot && at.y > Me.Pos.y + 1f && At(at, "mouth", .95f) || Swallows(by, pain))) { fed = true; Free(); Me.Rethink(Full()); return amount * .3f; } return amount;
        }
        /// <summary>Test players throw well now and then.</summary>
        bool Swallows(int by, PitPain pain) { return by >= 0 && by < Run.Bodies.Count && Run.Bodies[by] is PitPuppet && (gulps += .02f) > 1f && (gulps = 0f) == 0f; } float gulps;
        IEnumerator Full() { yield return Do("munch"); yield return Lies("full", 2.8f); Me.Rest(); yield return Do("burp"); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Doing("full") ? 1.3f : pain == PitPain.Shot ? .8f : 1f; }
        public override bool Hook(out Vector3 at) { at = Me.Rig.Point("lid"); return !Me.Dead && !lidless; }
        /// <summary>Host: the lid is gone, and it stays gone.</summary>
        public override void Hooked(PitBody by) { if (Me.Dead || lidless) return; lidless = true; Free(); Hold(PitMood.Safe, false); if (!Run.Quiet) Fx.Sparks(Me.Rig.Point("lid"), Vector3.up, 12, BlockShots.Warm); Me.Rethink(Surprised()); } IEnumerator Surprised() { if (Shut) yield return Do("pop"); yield return Reel(1.5f); }
        internal override void Frame(float dt) { if (Me.Dead || Run.Quiet) return; if (Doing("full")) Beacon(Me.Rig.Point("belly"), .5f, dt); else if (Doing("tell")) { if ((sat -= dt) < 0f) { sat = .2f; Fx.Pop(PitBit.Ring, Me.Rig.Point("mouth"), .8f, .3f, .2f, BlockShots.Taxi); } } }
    }

    /// <summary>FIRE HYDRA, a hydrant with three heads. The question: how do you stop three jets? The answer: with one knot. Hook a head and it goes round the others; then the cap on his skull swells.</summary>
    internal sealed class FireHydra : BlockBrain
    {
        const float Long = 9f; Action<PitFx> water; readonly float[] wet = new float[8]; float splash, tiedAt = -9f, sum; internal override float Shy { get { return 6f; } } static readonly string[] Mouth = { "mouth1", "mouth2", "mouth3" }; bool Jet { get { return Doing("jet"); } }
        internal override void Setup() { Stagger = 0f; Me.Heft = 14f; Me.TurnRate = 200f; Fireproof = true; Guts = PitBit.Drop; GutsInk = BlockShots.Water; GutsCount = 40; On("spawn", "land", () => { if (!Run.Quiet) { Run.Shake(Me.Pos, 1.2f); Run.Fx.Dust(Me.Pos, 1.6f, new Color(.7f, .65f, .75f, .8f)); } }); if (!Run.Quiet) { water = Draw; Fx.Extra += water; } } internal override void Gone() { if (water != null) Run.Fx.Extra -= water; }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Far > 7f || !SeesT) yield return Approach(5.5f, 2.5f, 1f); if (T == null) yield break; yield return Claim(false, 5f, 2f); if (T == null) yield break; yield return Wind("tell", .95f, false, true, "mouth2"); Me.TurnRate = 34f; Me.Act("jet", 1f, true); Me.Say("_do"); Hold(PitMood.Hot, true); for (float t = 0f; t < 2.2f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } Hold(PitMood.Hot, false); Me.TurnRate = 200f; Free(); yield return Do("after"); yield return Rest(Rnd(.9f, 1.4f)); if (T != null && Far < 3f) yield return BackOff(4.5f, 1.4f);
        }
        public override bool Hook(out Vector3 at) { at = Me.Rig.Point("head2"); if (Me.Dead || Doing("knot") || Doing("tied") || Run.Clock - tiedAt < 5.5f) return false; float least = 1e9f; for (int i = 1; i <= 3; i++) { var p = Me.Rig.Point(i == 1 ? "head1" : i == 2 ? "head2" : "head3"); float d = (p - Run.Eye).sqrMagnitude; if (d < least) { least = d; at = p; } } return true; }
        public override void Hooked(PitBody by) { if (Me.Dead || Doing("knot") || Doing("tied")) return; Knot(); } void Knot() { tiedAt = Run.Clock; Free(); Hold(PitMood.Hot, false); Me.TurnRate = 200f; Me.Rethink(Tied()); }
        IEnumerator Tied() { yield return Do("knot"); yield return Lies("tied", 3.2f); Me.Rest(); yield return Do("untie"); }
        /// <summary>Without a hook: enough on the heads while they spray, and they tie themselves.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && Jet && (sum += amount) > Me.Most * .16f && Run.Clock - tiedAt > 5.5f) { sum = 0f; Knot(); } return amount; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.1f : .7f; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; if (!Jet) { if (!Run.Quiet && Doing("tied")) Beacon(Me.Rig.Point("cap"), .45f, dt); return; }
            var from = Me.Rig.Point("mouth2"); foreach (var b in Run.Bodies) { if (b.Index < wet.Length) wet[b.Index] -= dt; if (!b.Owned || !b.Standing) continue; var d = b.Chest - from; var flat = PitNav.Flat(d); if (flat.magnitude > Long || Vector3.Angle(Me.Front, flat) > Mathf.Lerp(30f, 11f, flat.magnitude / 5f) || Mathf.Abs(d.y) > 2f || !Run.Floor.Clear(from, b.Chest)) continue; Shove(b, flat.normalized * (b is PitSelf ? 12f : 6f) * dt); if (b.Index < wet.Length && wet[b.Index] <= 0f) { wet[b.Index] = .5f; b.Hurt(5f, from, PitPain.Bash, Vector3.zero); } }
            if (Run.Quiet || (splash -= dt) > 0f) return; splash = .04f; foreach (string m in Mouth) { var p = Me.Rig.Point(m); Fx.Burst(PitBit.Drop, p, 1, 1f, .16f, .6f, new Color(.8f, .95f, 1f, .8f), 6f, Me.Front * 13f, .1f); } var end = Run.OnFloor(from + Me.Front * (Long * .8f)); Fx.Burst(PitBit.Puff, end, 1, 2f, .5f, .5f, new Color(.85f, .95f, 1f, .5f), -.5f);
        }
        void Draw(PitFx fx) { if (Me.Dead || !Jet) return; float on = Mathf.Clamp01(Me.Rig.ActionTime * 6f + .3f); for (int i = 0; i < 3; i++) { var a = Me.Rig.Point(Mouth[i]); var way = (Me.Front + Quaternion.Euler(0, (i - 1) * 9f, 0) * Me.Front).normalized; var prior = a; for (int k = 1; k <= 7; k++) { float s = k / 7f; var p = a + way * (Long * s * on) + Vector3.down * (1.1f * s * s) + Vector3.up * (.05f * Mathf.Sin(Me.Age * 30f + k * 2f + i)); fx.Cord(prior, p, .07f + .16f * s, new Color(.72f, .92f, 1f, .75f - .4f * s), Run.Eye); fx.Cord(prior, p, .03f + .06f * s, new Color(1f, 1f, 1f, .8f - .4f * s), Run.Eye); prior = p; } } }
    }

    /// <summary>NEIGHBORHOOD WATCH, a wrist watch on two legs. His light calls everybody else, always on time. Hit him on the beat and his hands run backward: he walks back where he came from and has never seen you.</summary>
    internal sealed class NightWatch : BlockBrain
    {
        internal const int WordBack = 42; float again, seen; Action<PitFx> lamp; internal static int Rewound; internal override float Shy { get { return 5f; } } readonly PitBlow run = new PitBlow { Damage = 10f, Push = 5f, Radius = .5f, Sound = "thump" };
        internal override void Setup() { Me.Heft = 1.4f; Guts = PitBit.Star; GutsInk = BlockShots.Warm; GutsCount = 16; if (Copter) { Me.Flying = Drives = Fireproof = true; Stagger = 0f; Me.TurnRate = 200f; Me.Heft = 9f; On("call", "alarm", Tickets); } else On("call", "alarm", Alarm); if (!Run.Quiet) { lamp = Draw; Fx.Extra += lamp; } } internal override void Gone() { if (lamp != null) Run.Fx.Extra -= lamp; }
        internal override void Began(string clip) { Contact = clip == "dash" ? run : null; }
        // ---- the helicopter of the neighborhood: he holds on to his own hands, and they go round
        bool Copter { get { return Me.Variant == 2; } } Vector3[] way; int at_; bool leaves; float speed9, hum;
        internal void Fly(Vector3[] w) { way = w; at_ = 1; } internal void Leave() { leaves = true; }
        internal override void Drive(float dt)
        {
            if (!Copter || way == null || way.Length == 0 || Me.Dead) return; bool busy = Doing("tell") || Doing("call"); speed9 = Mathf.MoveTowards(speed9, leaves ? 13f : busy ? 1.2f : 5.5f, dt * 6f); var to = leaves ? Me.Pos + Vector3.up * 20f + (way[0] - way[way.Length / 2]).normalized * 30f : way[at_ % way.Length]; var d = to - Me.Pos; if (!leaves && d.magnitude < 1.2f) at_++; vel9 = Vector3.Lerp(vel9, d.normalized * speed9, 1f - Mathf.Exp(-2.5f * dt)); Me.Pos += vel9 * dt; if (leaves && (gone9 += dt) > 5f) Run.Kill(Me, -1, Vector3.up);
        }
        Vector3 vel9; float gone9;
        IEnumerator Beat9() { if (T == null || leaves || way == null) { yield return .3f; yield break; } for (float t = 0f; t < Rnd(1.6f, 2.6f); t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } if (T == null || leaves || !SeesT) yield break; yield return Timed("tell", "call", "alarm", .8f, true, "lamp", () => Ahead(BlockShots.Ticket.Speed, .5f)); Me.Rest(); }
        void Tickets() { var from = Me.Rig.Point("lamp"); var d = Me.Aim - from; for (int i = -1; i <= 1; i++) Run.Shots.Fire(BlockShots.Ticket, from, Quaternion.Euler(0f, i * 9f, 0f) * d.normalized * BlockShots.Ticket.Speed, Me, Me.Target); if (!Run.Quiet) Fx.Burst(PitBit.Confetti, from, 8, 3f, .12f, .6f, Color.white, 3f, d.normalized); }
        void Alarm() { var at = Me.Rig.Point("mouth"); if (!Run.Quiet) { Fx.Pop(PitBit.Ring, at, .5f, 9f, .6f, BlockShots.Pink); Fx.Pop(PitBit.Ring, at, .3f, 6f, .5f, Color.white); Run.Sound.Play("bell_ring", at, 1f); } if (!Run.Host) return; foreach (var f in Run.Foes) if (!f.Dead && f != Me && !f.Brain.Thing && Vector3.Distance(f.Pos, Me.Pos) < 20f) { f.Target = Me.Target; f.Brain.Retarget = 6f; f.Set(PitMood.Fast, true); fast.Add(f); } fastFor = 6f; }
        readonly List<PitFoe> fast = new List<PitFoe>(); float fastFor; void Slow() { foreach (var f in fast) f.Set(PitMood.Fast, false); fast.Clear(); } internal override void Died(int by) { Slow(); }
        protected override IEnumerator Life()
        {
            if (Copter) { yield return Beat9(); yield break; }
            if (T == null) { yield return .3f; yield break; } if (seen <= 0f)
            {
                // He strolls and lights the corners; one can hit first.
                Me.Act("search", 1f, true); for (float t = 0f; t < 3.2f && T != null; t += Dt) { if (Far > 6f) Me.Walk(Goal, .7f); else Me.Face(T.Feet); if (t > .7f && Far < 11f && SeesT && (t > 2f || Me.SinceHurt < .5f)) break; yield return null; } if (T == null || !SeesT) yield break;
            }
            seen = 5f; yield return Wind("tell", .7f, true, true, "lamp"); if (T == null) yield break; Me.Act("light", 1f, true); float on = 0f; for (float t = 0f; t < 1.7f && T != null; t += Dt) { Me.Face(T.Feet); if (SeesT) on += Dt; yield return null; } if (on > .9f && fast.Count == 0 && Run.Alive > 1) { double at = Next(1, .32f); while (Until(at) > .31f) yield return null; yield return Do("call"); }
            // Then he comes himself, a step a beat.
            yield return Claim(true, 4f, 1.5f); if (Turn && T != null) { Me.Rest(); Run.Glint(Me, "lamp", true); yield return Still(.35f); yield return Charge(6.2f, 1.6f, 60f, "dash", 1.6f); } Free(); yield return Rest(Rnd(.8f, 1.3f));
        }
        /// <summary>Runs on the machine of whoever strikes: that one knows what it heard.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (!Copter && by != null && by.Owned && Run.OnBeat && Run.Clock > again) { again = Run.Clock + 1.5f; if (Run.Host) Heard(WordBack, by); else Run.Net?.Word(Me, WordBack); } return Doing("rewind") || Doing("forget") ? 1.4f : 1f; }
        internal override void Heard(int word, PitBody from) { if (word != WordBack || Me.Dead || Doing("rewind") || Doing("forget") || Run.Clock < hostAgain) return; hostAgain = Run.Clock + 6f; Free(); Rewound++; Slow(); Me.Rethink(Back()); } float hostAgain;
        IEnumerator Back() { seen = 0f; Me.Act("rewind", 1f, true); Hold(PitMood.Open, true); var from = Me.Pos; float yaw = Me.Yaw; for (float t = 0f; t < 1.8f; t += Dt) { var next = Me.Pos - Me.Front * .7f; if (Run.Floor.Nav.Walkable(next)) Me.Go(-Me.Front * 1.7f); Me.FaceNow(yaw); yield return null; } yield return Do("forget"); Hold(PitMood.Open, false); }
        public override bool Hook(out Vector3 at) { at = Me.Middle; return !Copter && !Me.Dead && !Me.Is(PitMood.Stunned | PitMood.Air); } public override void Hooked(PitBody by) { if (!Me.Dead) { Free(); Slow(); Me.Rethink(Reeled(by)); } }
        internal override void Frame(float dt) { seen -= dt; if (Run.Host && fastFor > 0f && (fastFor -= dt) <= 0f) Slow(); if (Me.Dead || Run.Quiet || !Doing("rewind")) return; if ((turnTick -= dt) < 0f) { turnTick = .12f; Fx.Pop(PitBit.Ring, Me.Middle, 1.6f, .3f, .3f, BlockShots.Mint); } } float turnTick;
        /// <summary>Four blades over his cap, each a hand of a clock.</summary>
        void Rotor(PitFx fx)
        {
            var top = Me.Pos + Vector3.up * (2.45f * Me.Scale); fx.Cord(Me.Pos + Vector3.up * (1.8f * Me.Scale), top, .07f, new Color(.9f, .75f, .3f), Run.Eye); float spin = Run.Clock * 1300f; for (int i = 0; i < 4; i++) { var d = Quaternion.Euler(0f, spin + i * 90f, 0f) * Vector3.forward; var s = Vector3.Cross(Vector3.up, d) * .11f; fx.Fill(top - s, top + d * 1.9f - s * .4f, top + d * 1.9f + s * .4f, top + s, i % 2 == 0 ? new Color(1f, .82f, .3f, .95f) : new Color(.95f, .95f, 1f, .95f)); } fx.Quad(top + new Vector3(-1.9f, .02f, -1.9f), top + new Vector3(-1.9f, .02f, 1.9f), top + new Vector3(1.9f, .02f, 1.9f), top + new Vector3(1.9f, .02f, -1.9f), PitBit.Disc, new Color(1f, .95f, .8f, .10f)); if ((hum -= Time.deltaTime) < 0f) { hum = .55f; Run.Sound.Play("copter_loop", top, .5f); }
        }
        void Draw(PitFx fx)
        {
            if (Copter && !Me.Dead) Rotor(fx); if (Me.Dead || Me.Is(PitMood.Stunned) || Doing("rewind") || Doing("forget")) return; bool hot = Doing("light") || Doing("tell"); var from = Me.Rig.Point("lamp"); var way = hot && T != null ? (T.Chest - from).normalized : (Me.Front + Quaternion.Euler(0, 40f * Mathf.Sin(Me.Age * 2.1f), 0) * Me.Front * 1.6f + Vector3.down * .25f).normalized; float far = Copter ? 20f : hot ? 11f : 7f; RaycastHit hit; if (Physics.Raycast(from, way, out hit, far, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) far = hit.distance; var end = from + way * far; var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .01f) s = Run.Gaze * Vector3.right; s.Normalize(); float w = far * .16f; var ink = hot ? new Color(1f, .55f, .8f, .26f) : new Color(1f, .93f, .66f, .17f); fx.Fill(from - s * .06f, end - s * w, end + s * w, from + s * .06f, ink); fx.Fill(from - s * .04f, end - s * w * .5f, end + s * w * .5f, from + s * .04f, ink);
        }
    }

    /// <summary>SKY SCRAPER, the window cleaner with four arms. He hangs on a rope that nobody has ever seen the other end of. The answer is the rope: shoot the glowing knot and he comes down faster than he went up.</summary>
    internal sealed class SkyScraper : BlockBrain
    {
        const float Rope = 9f; Vector3 home; float sway, knot; int side = 1, turn; bool down; Action<PitFx> rope; internal override float Shy { get { return 6f; } } internal override bool Roosts { get { return true; } }
        internal override void Setup()
        {
            Me.Flying = true; Drives = true; Me.TurnRate = 160f; Me.Heft = 1.2f; Stagger = 0f; home = Me.Pos; Guts = PitBit.Ring; GutsInk = new Color(.85f, .97f, 1f); GutsCount = 24; for (int i = 0; i < Me.Model.Hits.Length; i++) if (Me.Model.Hits[i].Kind == PitHitKind.Weak) { var c = Me.ShapeCollider(i) as SphereCollider; if (c != null) c.radius = Mathf.Max(c.radius, .24f); }
            On("soap", BlockShots.Soap, "hand3"); On("splat", "land", () => { if (!Run.Quiet) { Run.Sound.Play("thump", Me.Pos, 1f); Run.Fx.Dust(Me.Pos, .9f, new Color(.8f, .85f, 1f, .7f)); Fx.Burst(PitBit.Ring, Me.Middle, 20, 4f, .16f, 1f, GutsInk, 1f); } }); if (!Run.Quiet) { rope = Draw; Fx.Extra += rope; }
        }
        internal override void Gone() { if (rope != null) Run.Fx.Extra -= rope; }
        /// <summary>He slides along the wall he cleans, a hand's breadth up and down.</summary>
        internal override void Drive(float dt)
        {
            if (down) return; /* nobody has to look for him: he climbs or lets himself down until he sees somebody */ if (T != null && set) { bool far9 = Vector3.Distance(T.Chest, Me.Middle) > 26f && T.Chest.y > home.y + 6f; /* somebody hangs high on the giant: he comes up after them */ blind = SeesT && !far9 ? 0f : blind + dt; if (blind > 2f) { float to = T.Chest.y + 2.4f; home.y = Mathf.MoveTowards(home.y, Mathf.Clamp(to, first9 - 20f, first9 + (T.Chest.y > first9 + 11f ? 22f : 9f)), (far9 ? 3.6f : 1.6f) * dt); } else { /* and nobody has to stare straight up: he comes down to a talking distance */ if ((sound9 -= dt) < 0f) { sound9 = .5f; var under = Run.OnFloor(home); low9 = under.y < home.y - .01f ? under.y + 3f : -9999f; } float to = Mathf.Max(T.Chest.y + 4.2f, low9); if (home.y > to) home.y = Mathf.MoveTowards(home.y, to, 3.4f * dt); } } sway = Mathf.MoveTowards(sway, side * 2.4f, dt * (Doing("tell") || Doing("soap") || Doing("clean") ? 0f : 1.1f * Pace)); if (Mathf.Abs(sway - side * 2.4f) < .05f) side = -side; var r = Quaternion.Euler(0, homeYaw, 0) * Vector3.right; var at = home + r * sway + Vector3.up * (.5f * Mathf.Sin(Me.Age * .8f + Me.Id)); Me.Pos = Vector3.MoveTowards(Me.Pos, at, 4f * dt);
        }
        float homeYaw, Pace = 1f, blind, first9, sound9, low9 = -9999f; bool set; protected override IEnumerator Enter() { homeYaw = Me.Yaw; set = true; first9 = home.y; var up = Vector3.up * 6f; Me.Pos = home + up; yield return Still(.05f); for (float t = 0f; t < 1.4f; t += Dt) { yield return null; } }
        protected override IEnumerator Life()
        {
            if (!set) { homeYaw = Me.Yaw; first9 = home.y; set = true; } if (T == null) { yield return .4f; yield break; } if (turn++ % 3 == 1 && Me.Model.Has("clean")) { Me.Act("clean", 1f, true); yield return Still(1.4f); Me.Rest(); } else yield return Rest(Rnd(1.3f, 2.4f)); if (T == null || !SeesT || Vector3.Distance(T.Chest, Me.Middle) > 34f) yield break; yield return Claim(false, 5f, .1f); if (!Turn || T == null) { Free(); yield break; } yield return Timed("tell", "soap", "fire", .8f, true, "hand3", () => Ahead(BlockShots.Soap.Speed, .5f)); Free();
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && !down && amount < Me.Hp && (OnWeak(at) || At(at, "rope", .4f) || by >= 0 && by < Run.Bodies.Count && Run.Bodies[by] is PitPuppet && Chance(.12f)) && (knot += amount) > 30f) { Free(); Me.Rethink(Drop(by)); } return amount; }
        /// <summary>Down he goes. Over a street that is far; over a roof he lies there for a while and climbs up again.</summary>
        IEnumerator Drop(int by)
        {
            down = true; knot = 0f; Hold(PitMood.Open, true); Me.Act("drop", 1f, true); yield return Still(.35f); Me.Act("falling", 1f, true); float v = 0f, floor; RaycastHit hit; floor = Physics.Raycast(Me.Pos + Vector3.up * .3f, Vector3.down, out hit, 26f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.point.y : -9999f; for (float t = 0f; t < 1.6f && Me.Pos.y > floor + .05f; t += Dt) { v += 15f * Dt; Me.Pos.y = Mathf.Max(floor, Me.Pos.y - v * Dt); yield return null; }
            if (Me.Pos.y > floor + .1f) { Run.Kill(Me, by, Vector3.down); yield break; } Me.Act("splat", 1f, true); yield return Still(.1f); Me.Wound(Me.Most * .6f, Me.Middle, Vector3.zero, PitPain.Fall, by, 0f); if (Me.Dead) yield break; yield return Still(2.4f); Hold(PitMood.Open, false); Me.Rest(); down = false;
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.3f : 1f; }
        public override bool Hook(out Vector3 at) { at = Me.Rig.Point("rope"); return !Me.Dead && !down; } public override void Hooked(PitBody by) { if (Me.Dead || down) return; Free(); Me.Rethink(Drop(by == null ? -1 : by.Index)); }
        internal override void Frame(float dt) { if (!Me.Dead && !Run.Quiet && !Doing("splat") && !Doing("falling")) Beacon(Me.Rig.Point("rope"), .28f, dt); }
        void Draw(PitFx fx) { if (Me.Dead || Doing("falling") || Doing("splat")) return; var a = Me.Rig.Point("rope"); var b = a + Vector3.up * (Rope * .5f); fx.Cord(a, b, .03f, new Color(1f, .86f, .3f, 1f), Run.Eye); fx.Cord(b, b + Vector3.up * (Rope * .5f), .025f, new Color(1f, .86f, .3f, .45f), Run.Eye); }
    }
}
#endif
