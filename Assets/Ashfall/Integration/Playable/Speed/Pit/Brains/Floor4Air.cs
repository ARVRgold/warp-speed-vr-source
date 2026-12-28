#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor4(Dictionary<string, Func<PitBrain>> table)
        {
            table["pigeon"] = () => new Brains.Pigeon(); table["spotter"] = () => new Brains.Spotter(); table["dish"] = () => new Brains.DishCold(); table["cableguy"] = () => new Brains.CableGuy(); table["hotair"] = () => new Brains.HotAir(); table["headliner"] = () => new Brains.Headliner(); table["balloon"] = () => new Brains.SkyThing(); table["lamp_red"] = () => new Brains.SkyThing(); table["bottle"] = () => new Brains.SkyThing(); table["redbutton"] = () => new Brains.SkyThing(); table["smashbox"] = () => new Brains.SkyThing();
            // Noises: these six borrow from whoever sounds most like them, until they have their own.
            Lend("pigeon", "brollybat", "klepto_tell_snatch", "klepto_do_snatch"); Lend("spotter", "brollybat", "lamp_on", "lamp_out"); Lend("dish", "silverservice", "silverservice_tell_peck", "silverservice_do_peck"); Lend("cableguy", "tapeworm", "tapeworm_tell_web", "tapeworm_do_web"); Lend("hotair", "popstar", "popstar_tell_inflate", "popstar_do_inflate"); Lend("headliner", "mamahoard", "mamahoard_tell_sweep", "mamahoard_do_slamL");
            PitSound.Like["headliner_boom"] = "subwoofer_do_bark"; PitSound.Like["hotair_hail"] = "coldsnap_do_cubes";
            foreach (string thing in new[] { "balloon", "lamp_red", "redbutton", "bottle", "smashbox" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[thing + what] = "";
        }
        static void Lend(string who, string from, string tell, string act) { foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die" }) PitSound.Like[who + what] = from + what; PitSound.Like[who + "_tell"] = tell; PitSound.Like[who + "_do"] = act; }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What ON AIR throws.</summary>
    internal static class SkyShots
    {
        internal static readonly Color Red = new Color(1f, .22f, .16f), Yellow = new Color(1f, .84f, .2f), Sky = new Color(.45f, .85f, 1f), Paper = new Color(.86f, .7f, .48f), Sand = new Color(.9f, .74f, .45f), Light = new Color(1f, .95f, .72f), Bass = new Color(1f, .3f, .75f);
        internal static readonly PitShotKind Bag = new PitShotKind("paperbag") { Speed = 6f, Fall = 7f, Damage = 5f, Radius = .22f, Life = 4f, Splash = 1f, SplashDamage = 4f, Push = 1.2f, Ink = Paper, Pain = PitPain.Bash, Spin = 160f, Size = 1.3f, Sound = "shot_wall" };
        internal static readonly PitShotKind Beam = new PitShotKind("ringbeam") { Speed = 6.2f, Damage = 10f, Radius = .62f, Life = 4.2f, Homing = 12f, Push = 3.4f, Ink = Sky, Pain = PitPain.Noise, Tumble = false, Spin = 0f, Stoppable = false, HasTrail = false, Sound = "shot_wall" };
        internal static readonly PitShotKind Hail = new PitShotKind("hailball") { Speed = 12f, Damage = 5f, Radius = .16f, Life = 2.6f, Push = 1.6f, Ink = new Color(.8f, .95f, 1f), Pain = PitPain.Ice, Spin = 400f, Sound = "shot_wall" };
        internal static readonly PitShotKind Sack = new PitShotKind("sandbag") { Speed = 9f, Fall = 9f, Damage = 9f, Radius = .3f, Life = 5f, Splash = 1.7f, SplashDamage = 9f, Push = 3f, Ink = Sand, Pain = PitPain.Bash, Spin = 120f, Size = 1.2f, Stoppable = false, Sound = "thump" };
        internal static readonly PitShotKind Paper2 = new PitShotKind("confettishell") { Prop = "", Speed = 11f, Fall = 6f, Damage = 9f, Radius = .24f, Life = 4f, Splash = 1.6f, SplashDamage = 9f, Push = 2.5f, Ink = Bass, Pain = PitPain.Noise, Stoppable = false, Sound = "boom" };
    }

    /// <summary>What the crew of the transmitter shares: plain clip names (no tell_ and do_), a warning that friends and test players see, which spot was hit.</summary>
    internal abstract class SkyBrain : DeadBrain
    {
        /// <summary>Winds up with any clip for some seconds; follow: keeps turning to the target until just before the end. The warning counts as hot, so test players (and arrows) see it.</summary>
        protected IEnumerator Wind(string clip, float seconds, bool stoppable = false, bool follow = true, string glint = null)
        {
            float want = Mathf.Max(.45f, seconds * Run.Level.Tell) + (Watched ? 0f : .3f); int c = Me.Model.Clip(clip); if (c >= 0) Me.Act(clip, Mathf.Clamp(Me.Model.Clips[c].Seconds / want, .2f, 3f), true, T != null ? T.Chest : Me.Aim); if (Contact == null) Hold(PitMood.Hot, true); bool shown = false; Me.Say("_tell");
            for (float t = 0f; t < want; t += Dt) { if (follow && T != null && t < want - .28f) Me.Face(T.Feet); if (!shown && t > want - .32f) { shown = true; Run.Glint(Me, glint, stoppable); } yield return null; } if (Contact == null) Hold(PitMood.Hot, false);
        }
        /// <summary>The noise of the deed itself, on every machine.</summary>
        protected void Noise(string clip) { if (!Run.Quiet && (clip == "dive" || clip == "drop" || clip == "fire" || clip == "whip" || clip == "zap" || clip == "ram" || clip == "confetti" || clip == "smash")) Me.Say("_do", .9f); else if (!Run.Quiet && clip == "whistle") Me.Say("_whistle"); } internal override void Began(string clip) { Noise(clip); }
        /// <summary>Host: a flyer that hangs behind or on top of something for five seconds, where its target cannot see it, comes round the corner.</summary>
        protected void Found(float dt)
        {
            var t = T; if (!Run.Host || Me.Dead || t == null || SeesT || Me.Is(PitMood.Hot)) { away = 0f; return; } if ((away += dt) < 5f) return; away = 3f;
            for (int i = 0; i < 12; i++) { var p = t.Chest + Quaternion.Euler(0, Me.Id * 77f + i * 150f, 0) * Vector3.forward * 6.5f + Vector3.up * 2.2f; if (!Run.Floor.In(Me.Room, p) || !Run.Floor.Clear(t.Chest, p) || !Run.Floor.Clear(p, p + Vector3.up * .8f)) continue; Me.Pos = p; Me.Rethink(null); away = 0f; return; }
        }
        float away;
        protected int Struck = -1; protected float StruckAt = -9f; protected override PitHitKind Hide(int shape, PitHitKind kind) { Struck = shape; StruckAt = Run.Clock; return kind; }
        /// <summary>The shape that is being hit now: the striker's machine knows it, for friends the nearest one to the place counts.</summary>
        protected int ShapeAt(Vector3 at, float reach = .5f) { if (Mathf.Abs(Run.Clock - StruckAt) < .001f && Struck >= 0) return Struck; int best = -1; float least = reach * reach; for (int i = 0; i < Me.Model.Hits.Length; i++) { if (Me.Model.Hits[i].Kind != PitHitKind.Weak) continue; var c = Me.ShapeCollider(i); if (c == null || !c.enabled) continue; float d = (c.ClosestPoint(at) - at).sqrMagnitude; if (d < least) { least = d; best = i; } } return best; }
        protected float Deck { get { var t = T; float y; return t != null && Run.Floor.Nav.Floor(t.Feet, out y) && Mathf.Abs(y - t.Feet.y) < 6f ? y : Run.OnFloor(t != null ? t.Feet : Me.Pos).y; } }
        /// <summary>The last two of a fight do not wait to be found: they come nearer and lower.</summary>
        protected bool Few { get { return Run.Alive <= 2; } }
        float redTick; /// <summary>A red star that beats on whatever has to be hit.</summary>
        protected void Beacon(Vector3 at, float size, float dt) { if (Run.Quiet || (redTick -= dt) > 0f) return; redTick = .16f; Fx.Pop(PitBit.Star, at, size * 1.3f, size * .5f, .2f, Fade(SkyShots.Red, .85f)); Fx.Pop(PitBit.Ring, at, size * .5f, size * 1.7f, .34f, Fade(SkyShots.Red, .6f)); }
    }

    /// <summary>Not a foe at all: a balloon, a red button, a bottle, a box that only something you swing can break. It hangs where it was put and can be hit by whatever hits foes. Balloon and button need no blow, a hand is enough.</summary>
    internal sealed class SkyThing : PitBrain
    {
        internal override float Shy { get { return 2f; } } bool Balloon { get { return Me.Kind == "balloon"; } } Vector3 home; internal override void Setup() { Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; home = Me.Pos; Guts = Balloon ? PitBit.Confetti : PitBit.Star; GutsInk = Kind == "smashbox" ? SkyShots.Paper : Kind == "bottle" ? new Color(.5f, 1f, .7f) : SkyShots.Red; if (Kind == "bottle") Guts = PitBit.Spark; GutsCount = 18; if (Me.Kind == "lamp_red") Me.Scale = Me.Variant == 3 ? 2.8f : Me.Variant == 1 ? 1.15f : 1.7f; } string Kind { get { return Me.Kind; } } bool Button { get { return Me.Kind == "lamp_red" || Me.Kind == "redbutton"; } }
        /// <summary>The box is there for the axe: bullets only ring on it.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Kind == "smashbox" && pain == PitPain.Shot && !Run.Quiet ? 0f : 1f; }
        protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return amount > 0f ? 9999f : 0f; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; if (Balloon) Me.Pos = home + new Vector3(Mathf.Sin(Me.Age * .9f + Me.Id) * .15f, Mathf.Sin(Me.Age * 1.4f + Me.Id * 2f) * .2f, 0f); else Me.Pos = home; if (Balloon || Button) { foreach (var b in Run.Bodies) if (b.Owned && b.Standing && !done && Touches(b)) { done = true; Run.Strike(Me, -1, 50f, Me.Middle, Vector3.up, b); break; } } if (!Run.Quiet && (tick -= dt) < 0f) { tick = Balloon ? .5f : Button ? .3f : .8f; Fx.Pop(PitBit.Ring, Me.Middle, .4f, Balloon ? 1.1f : Button ? 1f : .8f, .45f, Button || Balloon ? new Color(1f, .3f, .2f, .7f) : new Color(1f, .82f, .25f, .7f)); }
        }
        bool done; float tick; bool Touches(PitBody b) { var you = b as PitSelf; if (Button) { if (you == null || Me.Age < 1.5f) return false; for (int i = 0; i < 2; i++) if ((you.Hands[i].At - Me.Middle).magnitude < .24f) return true; return false; } if (you != null) for (int i = 0; i < 2; i++) if ((you.Hands[i].At - Me.Middle).magnitude < .55f) return true; Vector3 on; return b.Miss(Me.Middle, Me.Middle, out on) < .75f; }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; Run.Sound.Play(Balloon ? "shirtgun_burst" : Button ? "amp_wake" : Kind == "bottle" ? "glass_burst" : "board_rip", Me.Middle, 1f); Fx.Pop(PitBit.Star, Me.Middle, .4f, 2f, .2f, Color.white); }
    }

    /// <summary>CARRIER PIGEON: a flight in a V that drops paper bags as it passes over. The question: which one? The answer: the fat one in front; without it the others flutter about and are easy prey.</summary>
    internal sealed class Pigeon : SkyBrain
    {
        const float Cruise = 3.1f, Wide = 7.5f, Fast = 1.55f; int pass; bool passing, dropped; Vector3 way; float lost; internal override float Shy { get { return 3f; } }
        internal override void Setup() { Me.Flying = true; Me.TurnRate = 520f; Stagger = 0f; Guts = PitBit.Feather; GutsInk = new Color(.75f, .78f, .86f); GutsCount = 10; Linger = .1f; Me.Heft = .5f; Me.Scale = 1.25f; Contact = new PitBlow { Damage = 6f, Radius = .4f, Push = 2.5f, Sound = "thump" }; On("dive", Contact, "none"); On("drop", "fire", Drop); for (int i = 0; i < Me.Model.Hits.Length; i++) { var ball = Me.ShapeCollider(i) as SphereCollider; if (ball != null) ball.radius *= 2.1f; } /* small, quick birds are easy to hit */ }
        /// <summary>Whoever is oldest in the flight leads. Every machine counts the same.</summary>
        Pigeon Leader { get { Pigeon best = null; foreach (var f in Run.Foes) { var p = f.Brain as Pigeon; if (p == null || f.Dead || f.Room != Me.Room || f.Variant != Me.Variant) continue; if (best == null || f.Id < best.Me.Id) best = p; } return best ?? this; } }
        int Rank { get { int n = 0; foreach (var f in Run.Foes) if (f.Brain is Pigeon && !f.Dead && f.Room == Me.Room && f.Variant == Me.Variant && f.Id < Me.Id) n++; return n; } }
        void Drop() { var at = Me.Rig.Point("bag"); var to = Me.Aim; var v = PitNav.Flat(to - at); Run.Shots.Fire(SkyShots.Bag, at, Vector3.ClampMagnitude(v, 3.2f) + Vector3.down * .5f, Me, Me.Target); if (!Run.Quiet) Fx.Warn(Run.OnFloor(to), .95f, 1.1f, SkyShots.Red); }
        protected override IEnumerator Enter() { yield return Still(Rnd(0f, .3f)); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (lost > 0f) { yield return Flutter(lost); lost = 0f; yield break; } var lead = Leader; if (lead == this) yield return Lead(); else yield return Follow(lead);
        }
        IEnumerator Lead()
        {
            yield return Hover(Few ? 5f : Wide, Few ? 2.6f : Cruise, pass == 0 ? .6f : Rnd(.8f, 1.4f), 1.1f); if (T == null || lost > 0f) yield break; bool dive = pass++ % 2 == 1 || Few; if (dive) { yield return Dive(); yield break; }
            way = PitNav.Flat(T.Feet - Me.Pos).normalized; passing = true; dropped = false; Run.Glint(Me, "mouth", true); Me.Say("_tell"); var end = T.Feet + way * 6.5f + Vector3.up * Cruise; for (float t = 0f; t < 3.4f && Vector3.Distance(Me.Pos, end) > .8f; t += Dt) { Me.Go((end - Me.Pos).normalized * Me.Speed * Fast); Me.Face(Me.Pos + way); Over(); yield return null; } passing = false;
        }
        /// <summary>Lets its bag go a little before it is above somebody.</summary>
        void Over() { if (dropped || T == null) return; var to = T.Feet + PitNav.Flat(T.Velocity) * (.5f * Run.Level.Lead); if (PitNav.Flat(to - Me.Pos).magnitude > 1.7f) return; dropped = true; if (Run.Tokens.Take(Me, Me.Target, false)) { Me.Act("drop", 1.2f, false, to); Run.Tokens.Free(Me); } }
        IEnumerator Follow(Pigeon lead)
        {
            for (float t = 0f; t < 6f && !lead.Me.Dead && lost <= 0f; t += Dt)
            {
                int n = Rank; float side = n % 2 == 1 ? -1f : 1f, back = (n + 1) / 2; var dir = lead.Me.Vel.sqrMagnitude > 1f ? PitNav.Flat(lead.Me.Vel).normalized : lead.Me.Front; var at = lead.Me.Pos - dir * back * 1.05f + Vector3.Cross(Vector3.up, dir) * side * back * 1f + Vector3.up * .12f * back; Me.Go(Vector3.ClampMagnitude((at - Me.Pos) * 3f, Me.Speed * 2f)); Me.Face(Me.Pos + dir);
                if (lead.passing) Over(); else dropped = false; if (!lead.passing && n >= 1 && t > 2f + n * .8f && Chance(.6f * Dt) && Run.Tokens.Take(Me, Me.Target, true)) { yield return Dive(); yield break; } yield return null;
            }
        }
        /// <summary>Stops in the air before somebody, tucks its head in and comes; then it has to catch its breath at arm's length.</summary>
        IEnumerator Dive()
        {
            if (!Run.Tokens.Take(Me, Me.Target, true)) { yield return Hover(5f, Cruise, .8f); yield break; }
            yield return FlyTo(() => T == null ? Me.Pos : T.Chest + PitNav.Flat(Me.Pos - T.Chest).normalized * 4.2f + Vector3.up * .9f, .7f, 2f, 1.3f); if (T == null) { Free(); yield break; } Me.Say("_tell"); float want = .62f * Run.Level.Tell + (Watched ? 0f : .35f); bool shown = false; for (float t = 0f; t < want; t += Dt) { Me.Go(-Me.Front * .7f + Vector3.up * .5f); Me.Face(T.Feet); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, "mouth", true); } yield return null; }
            var to = T.Chest + PitNav.Flat(T.Velocity) * (.25f * Run.Level.Lead); var d = (to - Me.Middle).normalized; Me.Act("dive", 1f, true, to); Hold(PitMood.Hot, true); float far = Vector3.Distance(to, Me.Middle) + 1.2f; for (float t = 0f; t < far / 8.5f && !Me.Bumped; t += Dt) { Me.Go(d * 8.5f * Mathf.Min(1f, .45f + t * 3f)); Me.Face(Me.Pos + d); yield return null; } Me.Bumped = false; Hold(PitMood.Hot, false); Me.Rest(); Free();
            Hold(PitMood.Open, true); yield return FlyTo(() => T == null ? Me.Pos : T.Chest + PitNav.Flat(Me.Pos - T.Chest).normalized * 1.5f - Vector3.up * .25f, .3f, 1.5f, .8f); Hold(PitMood.Open, false);
        }
        IEnumerator Flutter(float seconds) { Hold(PitMood.Open, true); Me.Act("scatter", 1f, true); var d = Quaternion.Euler(0, Rnd(0f, 360f), 0) * Vector3.forward; for (float t = 0f; t < seconds && T != null; t += Dt) { var goal = T.Chest + Quaternion.Euler(0, t * 70f, 0) * d * 3.2f + Vector3.up * (.5f + .5f * Mathf.Sin(t * 7f + Me.Id)); Me.Go(Vector3.ClampMagnitude((goal - Me.Pos) * 1.4f, Me.Speed * .55f)); Me.Face(goal); yield return null; } Me.Rest(); Hold(PitMood.Open, false); }
        internal void Lose() { if (Me.Dead) return; lost = Rnd(2.6f, 3.4f); passing = false; Hold(PitMood.Hot, false); Me.Rethink(null); }
        internal override void Died(int by) { foreach (var f in Run.Foes) { var p = f.Brain as Pigeon; if (p == null || p == this || f.Dead || f.Room != Me.Room || f.Variant != Me.Variant || f.Id < Me.Id) continue; if (Rank == 0) p.Lose(); } }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.6f : 1f; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; Found(dt); bool lead = Leader == this && Run.Alive > 1; Me.Scale = Mathf.MoveTowards(Me.Scale, lead ? 1.75f : 1.25f, dt); Roll = Mathf.Lerp(Roll, Mathf.Clamp(-Vector3.Dot(Vector3.Cross(Vector3.up, Me.Front), Me.Vel) * 5f, -30f, 30f), 1f - Mathf.Exp(-6f * dt)); if (lead) Beacon(Me.Middle + Vector3.up * .45f, .16f, dt);
        }
        internal override void Fell(Vector3 push) { if (!Run.Quiet) Fx.Burst(PitBit.Feather, Me.Middle, 12, 3f, .16f, 1.1f, new Color(.85f, .88f, .95f), 1.2f); }
    }

    /// <summary>SPOTTER: hangs in the air and looks for you with a light. The question: am I in it? The answer: out of the light, it burns and makes everybody else quicker; or straight at the lamp.</summary>
    internal sealed class Spotter : SkyBrain
    {
        const float Search = 2.1f, Chase = 2.9f, Wide = .85f, Burn = 3f, Every = .75f; Vector3 spot; bool placed; float lit, tick, dark, weak, lockAge; Action<PitFx> cone; internal override float Shy { get { return 5f; } }
        internal override void Setup() { Me.Flying = true; Me.TurnRate = 200f; Stagger = 0f; Guts = PitBit.Spark; GutsInk = SkyShots.Light; if (!Run.Quiet) { cone = Draw; Fx.Extra += cone; } }
        internal override void Gone() { if (cone != null) Run.Fx.Extra -= cone; }
        bool Locked { get { return Doing("lock"); } } bool Out { get { return Doing("lampout") || Me.Is(PitMood.Stunned); } }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } Me.Act("search", 1f, true); yield return Hover(Few ? 4.5f : 6.5f, Few ? 1.7f : 2.9f, Rnd(1.3f, 2.1f), 1f); if (T == null) yield break; yield return Claim2(1.5f); if (!Turn || !SeesT) { Free(); yield break; }
            Run.Glint(Me, "lamp", false); Me.Say("_tell"); Me.Act("lock", 1f, true, T.Chest); for (float t = 0f; t < 3.4f && T != null; t += Dt) { var p = Goal + PitNav.Flat(Me.Pos - Goal).normalized * (Few ? 4.2f : 5.6f) + Vector3.up * 2.4f; Me.Go(Vector3.ClampMagnitude((p - Me.Pos) * 1.5f, Me.Speed * .6f)); Me.Face(T.Feet); if (lit > .25f) foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Room == Me.Room && !(f.Brain is Spotter) && f.Kind != "hotair" && f.Kind != "headliner") { f.Set(PitMood.Fast, true); hurried = Run.Clock; } yield return null; }
            Me.Rest(); Free(); Hold(PitMood.Open, true); yield return FlyTo(() => T == null ? Me.Pos : T.Chest + PitNav.Flat(Me.Pos - T.Chest).normalized * 3f + Vector3.up * .1f, .5f, 1.7f, .9f); Hold(PitMood.Open, false);
        }
        float hurried = -9f; IEnumerator Claim2(float most) { Turn = false; for (float t = 0f; t < most; t += .4f) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } yield return Hover(6.5f, 2.9f, .4f, 1f); } }
        IEnumerator Blind() { dark = 3.4f; Hold(PitMood.Open, true); Me.Act("lampout", 1f, true); yield return FlyTo(() => T == null ? Me.Pos : T.Chest + PitNav.Flat(Me.Pos - T.Chest).normalized * 2.2f - Vector3.up * .3f, .3f, dark, .45f); Me.Rest(); Hold(PitMood.Open, false); weak = 0f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && amount < Me.Hp && OnWeak(at) && !Out) { weak += amount; if (weak > Me.Most * .3f) Me.Rethink(Blind()); } return amount; }
        internal override void Died(int by) { foreach (var f in Run.Foes) if (f != Me && !f.Dead) f.Set(PitMood.Fast, false); }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; Found(dt); if (Run.Host && hurried > 0f && Run.Clock - hurried > .8f) { hurried = -9f; foreach (var f in Run.Foes) if (f != Me && !f.Dead) f.Set(PitMood.Fast, false); }
            var t = T; if (t == null || Out) { placed = false; lit = 0f; return; } var goal = t.Chest; if (!placed) { placed = true; spot = Vector3.Lerp(Run.OnFloor(Me.Pos + Me.Front * 2f), goal, .4f); } bool on = Locked; lockAge = on ? lockAge + dt : 0f; var want = on ? goal : goal + new Vector3(Mathf.Sin(Me.Age * 1.3f + Me.Id) * 2.6f, -.6f, Mathf.Cos(Me.Age * 1.1f) * 2.6f); spot = Vector3.MoveTowards(spot, want, (on ? Chase * (1f + .25f * Run.Level.Lead) : Search * 2f) * dt); lit = on && Vector3.Distance(PitNav.Flat(spot), PitNav.Flat(goal)) < Wide ? lit + dt : 0f; tick -= dt; if (lockAge < .9f * Run.Level.Tell || tick > 0f) return;
            var from = Me.Rig.Point("lamp"); var end = End(from); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; Vector3 at; if (b.Miss(from, end, out at) > Wide * Mathf.Clamp01(Vector3.Distance(at, from) / 4f) + PitBody.Thick || !Run.Floor.Clear(from, b.Chest)) continue; tick = Every; b.Hurt(Burn, from, PitPain.Fire, Vector3.zero); }
        }
        Vector3 End(Vector3 from) { var d = spot - from; RaycastHit hit; return Physics.Raycast(from, d.normalized, out hit, d.magnitude + 3f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.point : from + d.normalized * (d.magnitude + 3f); }
        void Draw(PitFx fx)
        {
            if (Me.Dead || !placed || Out) return; var from = Me.Rig.Point("lamp"); var end = End(from); bool on = Locked, hot = on && lockAge > .9f * Run.Level.Tell; var way = (end - from).normalized; var side = Vector3.Cross(way, Run.Gaze * Vector3.forward).normalized; float r = Wide * Mathf.Clamp(Vector3.Distance(from, end) / 5f, .5f, 1.3f); Color ink = hot ? new Color(1f, .45f, .2f, .42f) : on ? new Color(1f, .8f, .3f, .34f) : new Color(1f, .97f, .8f, .2f); var none = ink; none.a *= .5f;
            fx.Fill(from - side * .12f, end - side * r, end + side * r, from + side * .12f, ink); fx.Fill(from - side * .08f, end - side * r * .6f, end + side * r * .6f, from + side * .08f, none); var e = end + Vector3.up * .05f; float s = r * 1.15f; ink.a = Mathf.Min(1f, ink.a * 1.8f); fx.Quad(e + new Vector3(-s, 0, -s), e + new Vector3(-s, 0, s), e + new Vector3(s, 0, s), e + new Vector3(s, 0, -s), PitBit.Disc, ink);
        }
    }

    /// <summary>DISH BEST SERVED COLD: turns every shot away with its face and answers with fat slow rings. The question: how do I get past that? The answer: round it, over it, or wait behind a wall until it has run hot and drops its head.</summary>
    internal sealed class DishCold : SkyBrain
    {
        int volley; internal override float Shy { get { return 6f; } } internal override bool Worth { get { return Me.Is(PitMood.Open) || T == null || Away(T) > 95f; } }
        internal override void Setup() { On("fire", SkyShots.Beam, "eye"); Me.TurnRate = 58f; Stagger = 0f; Me.Heft = 5f; Guts = PitBit.Spark; GutsInk = SkyShots.Sky; GutsCount = 26; }
        float Away(PitBody b) { return Vector3.Angle(Me.Front, PitNav.Flat(b.Feet - Me.Pos)); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } yield return Approach(Few ? 6f : 10f, 3f); for (float t = 0f; t < 2.2f && T != null && Away(T) > 14f; t += Dt) { Me.Face(T.Feet); yield return null; } yield return Rest(Rnd(.3f, .8f)); yield return Claim(false, 9f, 1.2f); if (!Turn || !SeesT) { Free(); yield break; }
            int most = Hard ? 3 : 2; for (volley = 0; volley < most && T != null; volley++) { yield return Wind("charge", volley == 0 ? 1.15f : .8f, false, true, "eye"); yield return Do("fire", 1f, T != null ? Vector3.Lerp(T.Chest, Ahead(6.2f, .5f), .6f) : Me.Aim); } Free();
            Hold(PitMood.Open, true); Me.Say("_hurt"); Me.Act("stun", 1f, true); yield return Still(3f); Me.Rest(); Hold(PitMood.Open, false);
        }
        bool Hard { get { return Run.Level.Melee >= 3; } }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { kind = base.Skin(shape, kind); return kind == PitHitKind.Armor ? PitHitKind.Body : kind; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Me.Is(PitMood.Open)) return 1.5f; if (by == null) return .4f; float a = Away(by); return a < 70f ? .3f : a < 110f ? .8f : 1.6f; /* from the front it takes long, but it works */ }
        internal override void Frame(float dt)
        {
            KeepIn(); if (Me.Dead || Run.Quiet) return; Beacon(Me.Rig.Point("weak"), .3f, dt); if (Doing("charge") && (spin -= dt) < 0f) { spin = .07f; float k = Mathf.Clamp01(Me.Rig.ActionTime / 1.1f); var at = Me.Rig.Point("eye") + Me.Front * .2f; Fx.Pop(PitBit.Ring, at, 1.5f * (1f - k) + .2f, .15f, .2f, Fade(SkyShots.Sky, .4f + .6f * k)); } else if (Me.Is(PitMood.Open) && (spin -= dt) < 0f) { spin = .14f; Fx.Burst(PitBit.Puff, Me.Rig.Point("eye"), 1, .5f, .3f, .7f, new Color(1f, 1f, 1f, .6f), -1.5f); }
        }
        float spin;
    }

    /// <summary>CABLE GUY: throws his plug along the ground, and up the wall you hang on. The question: where does it run? The answer: he draws the line first; step off it (let go of the wall), then he is stuck to it and cannot do a thing.</summary>
    internal sealed class CableGuy : SkyBrain
    {
        const float Fast = 12f, Low = .16f; readonly Vector3[] path = new Vector3[3]; float run = -1f, length, drawn; int hit, casts; bool climbs; Action<PitFx> cable; internal override float Shy { get { return 3f; } }
        internal override void Setup() { On("whip", "strike", () => { run = 0f; hit = 0; }); On("zap", new PitBlow { Damage = 11f, Reach = 2f, Arc = 75f, Push = 4f, Pain = PitPain.Shock, Sound = "you_shock" }); Stagger = .5f; Me.Heft = 1.6f; Guts = PitBit.Spark; GutsInk = SkyShots.Yellow; if (!Run.Quiet) { cable = Draw; Fx.Extra += cable; } }
        internal override void Gone() { if (cable != null) Run.Fx.Extra -= cable; }
        /// <summary>Along the floor to below the aim, then up to it when it is high.</summary>
        void Lay(Vector3 aim) { var from = Run.OnFloor(Me.Pos + Vector3.up * .5f) + Vector3.up * Low; var way = PitNav.Flat(aim - from); if (way.magnitude < .5f) way = Me.Front; var foot = Run.OnFloor(aim + Vector3.up * .3f) + Vector3.up * Low; climbs = aim.y - foot.y > 2.1f && aim.y - foot.y < 9f; if (Mathf.Abs(foot.y - from.y) > 2.5f && !climbs) foot.y = from.y; path[0] = from + way.normalized * .5f; path[1] = climbs ? foot : foot + way.normalized * 2.6f; path[2] = climbs ? aim + Vector3.up * .8f : path[1]; length = Vector3.Distance(path[0], path[1]) + Vector3.Distance(path[1], path[2]); run = -1f; drawn = 0f; }
        Vector3 At(float d) { float a = Vector3.Distance(path[0], path[1]); return d < a ? Vector3.MoveTowards(path[0], path[1], d) : Vector3.MoveTowards(path[1], path[2], d - a); }
        internal override void Began(string clip) { Noise(clip); if (clip == "taunt" && (Me.Aim - Me.Pos).sqrMagnitude > 20f) { Run.Hazards.Burst(Me.Aim, 2.4f, Fuse, 12f, 3f, PitPain.Shock, SkyShots.Yellow); if (!Run.Quiet) Fx.Line(Me.Rig.Point("plug"), Me.Aim, .1f, .5f, SkyShots.Yellow); } /* on every machine: each hurts its own */ if (clip == "whip") Lay(Me.Aim); else if (clip != "stuck") { run = -1f; length = 0f; } }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } yield return Approach(casts == 0 ? 12f : Rnd(4.5f, 7.5f), 4f, 1.15f); if (Far < 2.1f && T != null && Mathf.Abs(T.Feet.y - Me.Pos.y) < 1.8f) { yield return Claim(true, 2.4f, 1f); if (Turn) { yield return Wind("taunt", .6f, true); yield return Do("zap", 1f, T != null ? T.Chest : Me.Aim); yield return Rest(.7f); } Free(); yield break; }
            yield return Claim(false, 5.5f, 2.5f); casts++; if (Turn && Far > 13f && T != null) { yield return Spark(); Free(); yield break; } if (!Turn || Far > 13f) { Free(); yield return Rest(.3f); yield break; } int c = Me.Model.Clip("whip"); float at = EventAt("whip", "strike", .5f), want = .78f * Run.Level.Tell + (Watched ? 0f : .3f), rate = Mathf.Clamp(at / want, .15f, 2f); Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); Me.Say("_tell"); Me.Act("whip", rate, true, Ahead(16f, .35f)); Hold(PitMood.Hot, true); for (float t = 0f; t < want; t += Dt) { if (t > want - .3f && t - Dt <= want - .3f) Run.Glint(Me, "plug", false); yield return null; } Hold(PitMood.Hot, false);
            float most = length / Fast + .15f; yield return Still(most); Free(); Hold(PitMood.Open, true); Me.Act("stuck", 1f, true); yield return Still(2.3f); Hold(PitMood.Open, false); Me.Rest(); yield return Rest(.4f); if (c < 0) yield return .5f;
        }
        /// <summary>Somebody stays on the other side of a gap (his cable ends there): a ball of sparks closes in on that place, wherever it is.</summary>
        float Fuse { get { return 1.15f * Run.Level.Tell; } } IEnumerator Spark() { var at = T.Chest + Vector3.ClampMagnitude(T.Velocity, 8f) * (.9f * Run.Level.Lead); Me.FaceNow(Mathf.Atan2(Goal.x - Me.Pos.x, Goal.z - Me.Pos.z) * Mathf.Rad2Deg); Me.Say("_tell"); Me.Act("taunt", 1f, true, at); yield return Still(Fuse - .2f); yield return Do("zap", 1f, at); yield return Rest(1.2f); }
        internal override void Frame(float dt)
        {
            if (Me.Dead) { run = -1f; return; } drawn += dt; if (run < 0f || run >= length) return; float before = run; run = Mathf.Min(length, run + Fast * dt); Vector3 a = At(before), b = At(run); if (!Run.Quiet) Fx.Sparks(b, Vector3.up, 3, SkyShots.Yellow, 4f);
            foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing || (hit & 1 << body.Index) != 0) continue; Vector3 on; if (body.Miss(a, b, out on) > .34f + PitBody.Thick) continue; hit |= 1 << body.Index; if (body.Hurt(14f, a, PitPain.Shock, PitNav.Flat(body.Feet - Me.Pos).normalized * 3f) > 0f) { var you = body as PitSelf; if (you != null && you.Loop.Climbing != null && (you.Loop.Climbing.LeftAnchored || you.Loop.Climbing.RightAnchored)) you.Loop.Climbing.ResetMotion(); } }
        }
        internal override float Due(PitBody b, out bool low) { low = true; if (run < 0f || run >= length || (hit & 1 << b.Index) != 0) return 99f; var d = PitNav.Flat(path[1] - path[0]); if (d.sqrMagnitude < .1f) return 99f; var to = PitNav.Flat(b.Feet - path[0]); float along = Vector3.Dot(to, d.normalized); if (along < run || along > d.magnitude + .3f || (to - d.normalized * along).magnitude > .6f) return 99f; return (along - run) / Fast; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : 1f; }
        void Draw(PitFx fx)
        {
            if (Me.Dead || length <= 0f) return; var hand = Me.Rig.Point("plug"); var eye = Run.Eye; bool live = run >= 0f; float far = live ? run : length * Mathf.Clamp01(drawn / .35f); var ink = live ? new Color32(30, 30, 38, 255) : (Color32)new Color(1f, .3f, .2f, .55f + .4f * Mathf.Sin(drawn * 22f)); float wide = live ? .045f : .1f; var last = path[0]; if (live) fx.Cord(hand, last, wide, ink, eye);
            float a = Vector3.Distance(path[0], path[1]); var mid = At(Mathf.Min(far, a)); fx.Cord(last, mid, wide, ink, eye); if (far > a) fx.Cord(path[1], At(far), wide, ink, eye); if (live) { var p = At(run); var s = (Run.Gaze * Vector3.right) * .3f; var u = (Run.Gaze * Vector3.up) * .3f; fx.Quad(p - s - u, p - s + u, p + s + u, p + s - u, PitBit.Star, SkyShots.Yellow); }
        }
    }
}
#endif
