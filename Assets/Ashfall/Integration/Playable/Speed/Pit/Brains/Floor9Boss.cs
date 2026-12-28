#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains { static partial void Floor9(Dictionary<string, Func<PitBrain>> table); }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>TRAFFIC JAM, a jar of strawberry jam with thirty cars in it, stuck since Tuesday. The question: how do you get a jam moving? The answer: green light. Shoot a traffic light and the traffic comes through; twice, and he lies on his nose with the lid toward you. Counterclockwise, two hands.</summary>
    internal sealed class TrafficJam : BlockBrain
    {
        internal const int Needs = 2; internal int Rams, Opened; int turn; bool loose; internal bool Down { get { return Doing("tip") || Doing("tipped") || Doing("unscrew") || Doing("lidoff") || Doing("open"); } } internal bool Lid { get { return Doing("tipped") || Doing("unscrew"); } } internal bool Heart { get { return Doing("open"); } } internal override float Shy { get { return Heart ? 6f : 12f; } } internal override bool Worth { get { return true; } }
        /// <summary>0 to 1: how far the lid is turned (the story sets it on every machine).</summary>
        internal float Scrub; internal bool Waits; internal override bool Dozes { get { return Waits; } } int spat; Vector3 post; bool set;
        internal override void Setup()
        {
            Rooted = Fireproof = true; Drives = true; Stagger = 0f; Me.Heft = 99f; Me.TurnRate = 42f; Linger = 2.2f; Guts = PitBit.Drop; GutsInk = BlockShots.Jam; GutsCount = 90;
            On("spit", "fire", Spit); On("pour", "splat", Pour); On("honk", "shock", Honk); On("tip", "land", () => { Run.Shake(Me.Pos, 1.6f); var at = Run.OnFloor(Me.Pos + Me.Front * 5.4f + Vector3.up); Run.Hazards.Blast(at, 2.6f, .02f, 14f, 7f, BlockShots.Jam, PitPain.Bash, false); if (!Run.Quiet) Run.Fx.Dust(at, 2f, new Color(.7f, .65f, .8f, .8f)); }); On("rammed", "hit", () => { if (Run.Quiet) return; Run.Shake(Me.Pos, 1f); Run.Boom(Me.Middle - Me.Front, 2.6f, BlockShots.Taxi, "boom"); Fx.Burst(PitBit.Drop, Me.Middle, 30, 8f, .3f, 1.2f, BlockShots.Jam, 8f); });
            On("lidoff", "burst", () => { if (Run.Quiet) return; var at = Me.Rig.Point("lid"); Run.Boom(at, 2f, Color.white, "boom"); Fx.Burst(PitBit.Drop, at, 50, 9f, .3f, 1.4f, BlockShots.Jam, 8f, Me.Front); });
        }
        internal override void Drive(float dt) { }
        /// <summary>The lid flew off: its hit shape must not lie before the heart.</summary>
        void Lidless() { if (!sought9) { sought9 = true; for (int i = 0; i < Me.Model.Hits.Length; i++) if (Me.Model.Bones[Me.Model.Hits[i].Bone] == "lid" && Me.ShapeCollider(i) is BoxCollider c) { lid9 = c; full9 = c.size; } } if (lid9 != null) lid9.size = Heart ? full9 * .01f : full9; } bool sought9; BoxCollider lid9; Vector3 full9;
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (Waits || T == null) { yield return .3f; yield break; } turn++; var high = High9(1.2f); if (high != null) Me.Target = high.Index; bool near = Far < 9.5f && high == null; int next = high != null ? 1 : turn % 4;
            for (float t = 0f; t < 1.4f && T != null && Aside(T) > 20f; t += Dt) { Me.Face(T.Feet); yield return null; }
            if (near && Chance(.65f)) { Warn(); yield return Timed("tellpour", "pour", "splat", 1.1f, false, "mouth"); }
            else if (next == 0) { yield return Wind("honk", .01f); double at = Next(4, .9f); Run.Glint(Me, "mouth", false); Me.Say("_tell"); while (Until(at) > .30f) { if (T != null) Me.Face(T.Feet); yield return null; } yield return Do("honk"); }
            else { int n = Me.Share < .4f ? 3 : 2; for (int i = 0; i < n && T != null; i++) { yield return Timed("tell", "spit", "fire", i == 0 ? .95f : .6f, false, "mouth", () => Ahead(BlockShots.Car.Speed, .45f), .35f); } }
            yield return Rest(Rnd(2.7f, 3.7f)); if (Run.Players > 1) Me.Target = Run.Choose(Me);
        }
        void Warn() { if (!Run.Quiet) for (int i = 0; i < 3; i++) Fx.Warn(Run.OnFloor(Me.Pos + Me.Front * (3.8f + i * 2.2f) + Vector3.up), 1.7f, 1.6f * Run.Level.Tell, SkyShots.Red); }
        static readonly PitShotKind[] cars = new PitShotKind[4]; static PitShotKind CarOf(int i) { if (cars[i] != null) return cars[i]; var c = BlockShots.Car; return cars[i] = i == 0 ? c : new PitShotKind("spitcar" + (i + 1)) { Prop = "car" + (i + 1), Speed = c.Speed, Fall = c.Fall, Damage = c.Damage, Radius = c.Radius, Life = c.Life, Splash = c.Splash, SplashDamage = c.SplashDamage, Push = c.Push, Ink = c.Ink, Pain = c.Pain, Spin = c.Spin, Size = c.Size, Stoppable = false, Sound = c.Sound, Landed = c.Landed }; } internal static void Cars() { for (int i = 0; i < 4; i++) CarOf(i); }
        void Spit() { var kind = CarOf((Me.Id + spat++) % 4); var from = Me.Rig.Point("mouth"); var at = Run.OnFloor(Me.Aim); bool up = Me.Aim.y - at.y > 1.9f; /* on a roof of a car, on the hook: right at them */ Run.Shots.Fire(kind, from, PitShots.Lob(from, up ? Me.Aim : at + Vector3.up * .3f, kind.Speed, kind.Fall), Me, Me.Target); if (Run.Quiet) return; Fx.Warn(at, kind.Splash, Mathf.Clamp(Vector3.Distance(from, at) / kind.Speed, .4f, 3f), SkyShots.Red); Fx.Burst(PitBit.Drop, from, 16, 6f, .22f, .9f, BlockShots.Jam, 7f, Me.Front); }
        void Pour() { for (int i = 0; i < 3; i++) { var at = Run.OnFloor(Me.Pos + Me.Front * (3.8f + i * 2.2f) + Vector3.up); Run.Hazards.Blast(at, 1.7f, .02f, 5f, 1f, BlockShots.Jam, PitPain.Goo, false, null, "thump"); Run.Hazards.Pool(PitPatchKind.Goo, at, 1.6f, 7f); } }
        void Honk() { Run.Hazards.Ring(Run.OnFloor(Me.Pos + Vector3.up), 11f, 24f, 6f, 4f, BlockShots.Taxi, PitPain.Noise); if (!Run.Quiet) { Run.Sound.Play("trafficjam_do", Me.Middle, 1f); Run.Shake(Me.Pos, .7f); } }
        /// <summary>Host: real traffic. The second one sends him over.</summary>
        internal void Ram(int by) { if (Me.Dead || Down) return; Rams++; Free(); Me.Wound(Me.Most * .035f, Me.Middle, Vector3.zero, PitPain.Bash, by, 0f); if (Me.Dead) return; if (Rams >= Needs) { Rams = 0; Me.Rethink(Over()); } else Me.Rethink(Do("rammed")); }
        internal bool Open_() { if (!Lid) return false; loose = true; return true; }
        IEnumerator Over()
        {
            yield return Do("rammed"); if (T != null) for (float t = 0f; t < .7f; t += Dt) { Me.Face(T.Feet); yield return null; } var lie = Me.Yaw; loose = false; Scrub = 0f; if (!Run.Quiet) Fx.Warn(Run.OnFloor(Me.Pos + Me.Front * 5.4f + Vector3.up), 2.6f, .8f, SkyShots.Red); Opened++; Me.Act("tip", 1f, true); yield return Still(1.2f); Me.Act("tipped", 1f, true); for (float t = 0f; t < 34f && !loose; t += Dt) { Me.FaceNow(lie); yield return null; }
            Me.Act("lidoff", 1f, true); yield return Still(.8f); Hold(PitMood.Open, true); Me.Act("open", 1f, true); float low = Me.Most * Mathf.Max(0f, 1f - Opened / 3f); for (float t = 0f; t < 8.5f && Me.Hp > low + 1f; t += Dt) { Me.FaceNow(lie); yield return null; } Hold(PitMood.Open, false); if (Opened >= 3 && Me.Hp > low + 1f && Me.Share < .2f) { Me.Wound(Me.Hp + 1f, Me.Middle, Vector3.zero, PitPain.Bash, Me.LastBy, 0f); yield break; } yield return Do("rise"); Scrub = 0f;
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? (shape >= 0 && Me.Model.Hits[shape].Kind == PitHitKind.Weak ? 1f : .8f) : .16f; }
        /// <summary>A jar one cannot shoot to pieces: before a lid is off there is a floor under his health; what a gun does to glass is a crack.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { float low = Me.Most * Mathf.Clamp01(1f - Mathf.Min(3, Opened) / 3f); if (!Me.Is(PitMood.Open)) low = Mathf.Max(low - Me.Most * .12f, Me.Most * .03f); return pain == PitPain.Bash && by < 0 ? amount : Mathf.Min(amount, Mathf.Max(0f, Me.Hp - low + (Me.Is(PitMood.Open) && Opened >= 3 ? 1f : 0f))); }
        /// <summary>The jar that lies on its side: who stands where it falls slides out of it, and who turned the lid takes a step back and sees the heart.</summary>
        internal override bool Bulk(int i, out Vector3 at, out float r) { at = Me.Pos; r = 0f; Vector3 heart; if (i > 1 || wide9 < .1f || !Me.Rig.TryPoint("heart", out heart)) return false; var axis = PitNav.Flat(heart - Me.Pos); at = i == 0 ? heart - axis.normalized * 1.2f : Me.Pos + axis * .4f; r = i == 0 ? wide9 : Mathf.Min(wide9, 2.6f); return true; } float wide9;
        internal override void Frame(float dt)
        {
            wide9 = Mathf.MoveTowards(wide9, !Down ? 0f : Doing("lidoff") || Heart ? 3.8f : 2.5f, dt * (Down ? 2f : 6f)); if (Me.Dead) return; Lidless(); if (!set) { set = true; post = Me.Pos; } if (Lid && Scrub > .001f && Scrub < 1f) { int c = Me.Model.Clip("unscrew"); if (c >= 0) Me.Rig.Play(c, .001f, true, Scrub * Me.Model.Clips[c].Seconds * .98f, 0f); } if (Run.Quiet) return; if (Heart) Beacon(Me.Rig.Point("heart"), 1f, dt);
        }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; var at = Me.Middle; Run.Boom(at, 5f, BlockShots.Jam, "boom"); Fx.Burst(PitBit.Drop, at, 120, 12f, .4f, 1.8f, BlockShots.Jam, 8f); Fx.Confetti(at + Vector3.up * 2f, 60, 7f); Run.Sound.Play("glass_burst", at, 1f); }
    }

    /// <summary>A traffic light one can shoot: any hit turns it green when it is ready. Not somebody to beat.</summary>
    internal sealed class GreenLight : PitBrain
    {
        internal static Action<PitFoe, int> Green; internal static bool Ready; internal override bool Thing { get { return true; } } internal override float Shy { get { return 6f; } } internal override bool Worth { get { return Ready && Me.Rig.Base != "x" && !Doing_; } } bool Doing_ { get { return Me.Rig.Action == "green" || Me.Rig.Action == "blink"; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 99f; Me.Hp = Me.Most = 99999f; for (int i = 0; i < Me.Model.Hits.Length; i++) { var c = Me.ShapeCollider(i) as SphereCollider; if (c != null && Me.Model.Hits[i].Kind == PitHitKind.Weak) c.radius = Mathf.Max(c.radius, .5f); } } internal override void Drive(float dt) { } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Ready && !Doing_ && amount > 0f) Green?.Invoke(Me, by); return 0f; }
        internal override void Frame(float dt) { if (Run.Quiet || !Ready || Doing_ || (tick -= dt) > 0f) return; tick = .45f; var at = Me.Rig.Point("target"); Fx.Pop(PitBit.Ring, at, .5f, 1.9f, .5f, BlockShots.Pink); } float tick;
    }

    /// <summary>A washing machine is a drum: hit it on the beat and it throws its door at whoever stands before it. (Off the beat it needs three.)</summary>
    internal sealed class Washer : PitBrain
    {
        internal const int WordKnock = 43; internal static int Thrown; internal bool Spent; int knocks; float again; internal override bool Thing { get { return true; } } internal override float Shy { get { return 2.5f; } } internal override bool Worth { get { return !Spent && Prey() != null; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 99f; Me.Hp = Me.Most = 99999f; On("throw", "fire", Throw); } internal override void Drive(float dt) { } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (by != null && by.Owned && !Spent && Run.Clock > again) { again = Run.Clock + .12f; bool on = Run.OnBeat; if (on || ++knocks >= 3 || by is PitPuppet) { knocks = 0; if (Run.Host) Heard(WordKnock, by); else Run.Net?.Word(Me, WordKnock); } } return .001f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f && Me.Rig.Action == null) Me.Act("hit"); return 0f; }
        internal override void Heard(int word, PitBody from) { if (word != WordKnock || Spent) return; Spent = true; Thrown++; from_ = from == null ? -1 : from.Index; var p = Prey(); Me.Act("throw", 1.6f, true, p == null ? Me.Rig.Point("door") + Me.Front * 5f : p.Middle); } int from_ = -1;
        PitFoe Prey() { PitFoe best = null; float least = 11f; var at = Me.Rig.Point("door"); foreach (var f in Run.Foes) { if (f == Me || f.Dead || f.Brain.Thing || !f.Targetable) continue; var d = f.Middle - at; if (Vector3.Angle(Me.Front, PitNav.Flat(d)) > 62f || d.magnitude > least) continue; least = d.magnitude; best = f; } return best; }
        void Throw() { Spent = true; var from = Me.Rig.Point("door"); var way = (Me.Aim - from).normalized; var by = from_ >= 0 && from_ < Run.Bodies.Count ? Run.Bodies[from_] : Run.Bodies.Count > 0 ? Run.Bodies[0] : null; if (by != null && Run.Host) Run.Shots.Throw(BlockShots.Lid, from, way * BlockShots.Lid.Speed, by); if (Run.Quiet) return; Run.Sound.Play("armor_tink", from, 1f); Run.Sound.Play("boom", from, .5f); Fx.Pop(PitBit.Star, from, .3f, 1.8f, .2f, BlockShots.Mint); Fx.Burst(PitBit.Ring, from, 18, 5f, .16f, 1.2f, Color.white, 1f, way); }
        internal void Reset() { if (!Spent) return; Spent = false; knocks = 0; Me.Rest(); }
        internal override void Frame(float dt) { if (!Spent && !Run.Quiet && Run.Alive > 0 && Run.Pulse9 > .9f && (tick -= dt) < 0f && Prey() != null) { tick = .2f; Fx.Pop(PitBit.Ring, Me.Rig.Point("top"), .3f, 1.4f, .3f, BlockShots.Pink); } else tick -= dt; if (Spent && Me.Rig.Action == null) Me.Rig.SetBase("open"); } float tick;
    }

    /// <summary>
    /// KING CONGA, as high as an office block, made of carpet. He is not angry; nobody ever asked him to join a band. Act one: two water towers are his drums; from the one he hits a ring of noise runs over every roof (jump), and what stood on it flies: first at whoever is in the air, hangs or hides behind him. Then his taped fingers lie there. Act two: he climbs, and his back is full of rings; when he shakes himself it rains cars. What comes then is not a fight.
    /// </summary>
    internal sealed class KingConga : BlockBrain
    {
        internal const float Two = .64f, Three = .1f, Out = 20.8f, Up = 24f; const float Hand = 54.8f, Finger = .125f; internal int Act_ = 1, Drums, Shook, Flung; internal bool Asleep; internal override bool Dozes { get { return Asleep; } } internal Vector3 Seat, Wall; internal float WallYaw; int turn, flies; float fingers, bow, rose, first; bool set; Action<PitFx> rings; internal override float Shy { get { return 0f; } } internal override bool Worth { get { return Act_ == 1 ? Fingers : Act_ == 2 && Bow; } } internal override string[] Brood { get { return new string[0]; } }
        internal bool Fingers { get { return Doing("restl") || Doing("restr") || Doing("restb"); } } internal bool Bow { get { return Climbs && Rises_ >= 1f; } } internal bool Climbs { get { return Doing("climb") || Doing("cling") || Doing("shake") || Doing("bowhurt") || Doing("reach"); } } internal float Rises_ { get { return rose; } } internal bool Shakes { get { return Doing("shake"); } }
        internal override void Setup()
        {
            Rooted = Fireproof = Drives = true; Stagger = 0f; Me.Heft = 999f; Me.TurnRate = 46f; Linger = 3f; Guts = PitBit.Fluff; GutsInk = new Color(.55f, .35f, .8f); GutsCount = 60; Seat = Me.Pos; seatYaw = Me.Yaw; /* on every machine */
            On("druml", "shock", () => Beaten(-1)); On("drumr", "shock", () => Beaten(1)); On("drumb", "shock", () => { Beaten(-1); Beaten(1); }); On("shake", "shock", Shaken); On("slide", "land", () => { if (!Run.Quiet) Run.Shake(Run.Eye, .8f); }); On("jump", "land", () => { if (!Run.Quiet) Run.Shake(Run.Eye, .8f); }); if (!Run.Quiet) { rings = Draw; Fx.Extra += rings; }
        }
        internal override void Gone() { if (rings != null) Run.Fx.Extra -= rings; rings = null; waves.Clear(); foreach (var d in rain) d.Rig?.Dispose(); rain.Clear(); }
        /// <summary>Where a hand comes down when he sits like this: -1 left, 1 right. A water tower stands there.</summary>
        internal Vector3 Spot(int side) { return Seat + Quaternion.Euler(0, seatYaw + Hand * side, 0) * Vector3.forward * Out + Vector3.up * Up; } float seatYaw;
        internal override void Drive(float dt) { }
        protected override IEnumerator Enter() { yield return Still(.3f); }
        protected override IEnumerator Life() { if (!set) { set = true; Seat = Me.Pos; seatYaw = Me.Yaw; } if (Asleep) { Me.FaceNow(seatYaw); yield return .2f; yield break; } if (Act_ == 1) yield return First(); else if (Act_ == 2) yield return Second(); else yield return .4f; }

        // ---- act one: drums
        /// <summary>Whoever is hardest to reach: in the air, on the hook, high up, behind his back.</summary>
        PitBody Hard9() { PitBody best = null; float most = .5f; foreach (var b in Run.Bodies) { if (!b.Standing) continue; float s = Mathf.Min(6f, b.Feet.y - Run.OnFloor(b.Feet).y) + (Vector3.Dot(PitNav.Flat(b.Feet - Seat).normalized, Quaternion.Euler(0f, seatYaw, 0f) * Vector3.forward) < -.2f ? 2f : 0f); if (s > most) { most = s; best = b; } } return best; }
        /// <summary>Where that one will be when it arrives.</summary>
        Vector3 Lead(PitBody b, Vector3 from) { float t = Vector3.Distance(from, b.Chest) / Tank.Speed; return b.Chest + Vector3.ClampMagnitude(PitNav.Flat(b.Velocity) * t * .7f, 7f); }
        IEnumerator First()
        {
            if (T == null) { yield return .4f; yield break; } if (Me.Share <= Two + .004f) { Act_ = 2; yield break; } turn++; var who = Hard9() ?? T; Me.Target = who.Index; bool left = PitNav.Flat(Spot(-1) - who.Feet).sqrMagnitude < PitNav.Flat(Spot(1) - who.Feet).sqrMagnitude; if (turn % 2 == 0) left = !left; int kind = turn < 3 ? 0 : turn % 4 == 3 ? 1 : turn % 5 == 0 && Me.Share < .9f ? 2 : 0; if (Run.Level.Name == "EASY" && kind == 2) kind = 0; /* one hand, both, or a roll */
            string s = kind == 1 ? "b" : left ? "l" : "r"; float hit = EventAt("drum" + s, "shock", .3f), want = 1.5f * Run.Level.Tell; double at = Next(2, want + hit); want = Mathf.Clamp(Until(at) - hit, 1f, 3.2f); Me.Act("tell" + s, 1f, true, who.Chest); Me.Say("_tell"); Hold(PitMood.Hot, true); int ms = Mathf.RoundToInt((want + hit) * 100f); if (kind == 1) { Run.Script?.Tell("f9hand", ms, 2, Spot(-1)); Run.Script?.Tell("f9hand", ms, 2, Spot(1)); } else Run.Script?.Tell("f9hand", ms, 1, Spot(left ? -1 : 1));
            for (float t = 0f; t < want; t += Dt) { Me.FaceNow(seatYaw); yield return null; } Hold(PitMood.Hot, false); int beats = kind == 2 ? 3 : 1; for (int i = 0; i < beats; i++)
            {
                if (i > 0) { at = Next(2, hit + .3f); left = !left; s = left ? "l" : "r"; Run.Script?.Tell("f9hand", Mathf.RoundToInt(Until(at) * 100f), 1, Spot(left ? -1 : 1)); while (Until(at) > hit) { Me.FaceNow(seatYaw); yield return null; } who = Hard9() ?? T ?? who; Me.Target = who.Index; } Drums++; Me.Act("drum" + s, 1f, true, Lead(who, Spot(left ? -1 : 1))); if (i < beats - 1) yield return Still(hit + .05f); else yield return Still(hit + .5f);
            }
            Me.Act("rest" + s, 1f, true, who.Chest); fingers = 0f; Hold(PitMood.Open, true); float stay = (kind == 1 ? 6.2f : 5.4f) * (Run.Level.Name == "EASY" ? 1.3f : 1f); for (float t = 0f; t < stay && fingers < Me.Most * Finger; t += Dt) { Me.FaceNow(seatYaw); yield return null; } Hold(PitMood.Open, false); if (fingers >= Me.Most * Finger || fingers > 0f && Me.Share <= Two + .004f) { Me.Say("_hurt", 1.2f); yield return Do("ouch"); } Me.Rest(); yield return Still(Rnd(.3f, .8f));
        }
        internal static readonly PitShotKind Tank = new PitShotKind("flungtank") { Prop = "tank", Speed = 21f, Fall = 7f, Damage = 11f, Radius = .7f, Life = 6f, Splash = 2.3f, SplashDamage = 7f, Push = 6f, Ink = BlockShots.Taxi, Pain = PitPain.Bash, Spin = 240f, Size = .9f, Stoppable = false, Sound = "thump", Landed = Broken };
        static void Broken(PitRun run, PitShot shot, PitBody b) { if (run.Quiet) return; run.Sound.Play("swim_splash", shot.At, .9f); run.Fx.Burst(PitBit.Drop, shot.At, 30, 7f, .24f, 1.1f, BlockShots.Water, 8f); run.Fx.Dust(shot.At, 1f, new Color(.8f, .75f, .85f, .7f)); }
        /// <summary>Every machine: his hand meets the drum. A ring runs out from it over all the roofs, and a tank flies.</summary>
        void Beaten(int side)
        {
            var at = Spot(side); waves.Add(new Shock { At = at, Ink = side < 0 ? BlockShots.Pink : BlockShots.Taxi }); if (waves.Count > 8) waves.RemoveAt(0); if (first <= 0f || Run.Clock - first > .6f) { first = Run.Clock; Fling(at); } if (Run.Quiet) return; Run.Shake(at, .9f); Run.Sound.Play("kingconga_do", at, 1f); Run.Fx.Dust(at, 2.6f, new Color(.75f, .65f, .85f, .7f)); Run.Fx.Flat(PitBit.Ring, at + Vector3.up * .3f, 3f, 14f, .45f, Color.white);
        }
        void Fling(Vector3 from)
        {
            from += Vector3.up * 2.2f; var to = Me.Aim; if ((to - from).sqrMagnitude < 9f) return; Flung++; Run.Shots.Fire(Tank, from, PitShots.Lob(from, to, Tank.Speed, Tank.Fall), Me, Me.Target); var down = Run.OnFloor(to); float t = Vector3.Distance(from, to) / Tank.Speed; bool air = to.y - down.y > 2.4f; if (air) Run.Hazards.Burst(to, 2.6f, t, 9f, 5f, PitPain.Bash, BlockShots.Taxi, "swim_splash"); if (Run.Quiet) return; if (!air) Fx.Warn(down, Tank.Splash, t, SkyShots.Red); Fx.Burst(PitBit.Drop, from, 16, 6f, .24f, 1f, BlockShots.Water, 8f);
        }

        // ---- the ring of noise: over every roof, however high it lies
        const int Rays = 72; internal const float Runs = 11f, Ends = 84f, Jump = .28f;
        sealed class Shock { public readonly bool Missed = UnityEngine.Random.value < .25f; public Vector3 At; public float Age, Before; public Color Ink; public readonly float[] Y = new float[Rays]; public readonly bool[] Here = new bool[Rays]; public int Third; public readonly List<PitBody> Hit = new List<PitBody>(); public float R { get { return 2f + Age * Runs; } } }
        readonly List<Shock> waves = new List<Shock>(); static readonly Vector3[] rays = Round(); static Vector3[] Round() { var r = new Vector3[Rays]; for (int i = 0; i < Rays; i++) { float a = i * 2f * Mathf.PI / Rays; r[i] = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)); } return r; }
        void Waves(float dt)
        {
            for (int w = waves.Count - 1; w >= 0; w--)
            {
                var s = waves[w]; s.Before = s.R; s.Age += dt; float r = s.R; if (r > Ends || Act_ >= 3) { waves.RemoveAt(w); continue; } if (!Run.Quiet) { s.Third = (s.Third + 1) % 3; for (int i = s.Third; i < Rays; i += 3) { RaycastHit hit; var p = s.At + rays[i] * r; s.Here[i] = Physics.Raycast(new Vector3(p.x, s.At.y + 1f, p.z), Vector3.down, out hit, 16f, Run.Floor.Mask, QueryTriggerInteraction.Ignore); if (s.Here[i]) s.Y[i] = hit.point.y; } }
                foreach (var b in Run.Bodies)
                {
                    if (!b.Owned || !b.Standing || s.Hit.Contains(b)) continue; var d = PitNav.Flat(b.Feet - s.At); float far = d.magnitude; if (far > r + .1f || far < s.Before - .4f) continue; s.Hit.Add(b); if (b.Feet.y - Run.OnFloor(b.Feet + Vector3.up * .3f).y > Jump) { Run.Dodged(b); continue; } bool behind = r > 58f; b.Hurt(behind ? 7f : 10f, s.At, PitPain.Noise, d.normalized * 3.5f + Vector3.up * 1.5f);
                }
            }
        }
        internal override float Due(PitBody b, out bool low) { low = true; float least = 99f; foreach (var s in waves) { if (s.Hit.Contains(b) || s.Missed && b is PitSelf && PitTest.Driving) continue; /* a person misses one in four, so does the test of the real game */ float gap = PitNav.Flat(b.Feet - s.At).magnitude - s.R; if (gap > -.3f) least = Mathf.Min(least, gap / Runs); } return least; }
        void Draw(PitFx fx)
        {
            foreach (var s in waves)
            {
                float r = s.R, a = Mathf.Clamp01((Ends - r) / 12f); for (int i = 0; i < Rays; i++) { int n = (i + 1) % Rays; if (!s.Here[i] || !s.Here[n] || Mathf.Abs(s.Y[i] - s.Y[n]) > .7f) continue; Vector3 p = s.At + rays[i] * r, q = s.At + rays[n] * r; p.y = s.Y[i] + .05f; q.y = s.Y[n] + .05f; float near = ((p + q) * .5f - Run.Eye).magnitude, wide = Mathf.Lerp(.5f, 1.5f, near / 40f), high = .34f; var ink = s.Ink; ink.a = .95f * a; fx.Quad(p - rays[i] * wide, p, q, q - rays[n] * wide, PitBit.Band, ink); ink.a = .6f * a; fx.Fill(p, p + Vector3.up * high, q + Vector3.up * high, q, ink); ink = Color.white; ink.a = .9f * a; fx.Fill(p + Vector3.up * high, p + Vector3.up * (high + .05f), q + Vector3.up * (high + .05f), q + Vector3.up * high, ink); }
            }
        }

        // ---- act two: up the wall, hands off the fingers, everybody on his back
        IEnumerator Second()
        {
            if (rose <= 0f)
            {
                Me.Rest(); waves.Clear(); var from = Me.Pos; float yaw = Me.Yaw, turnBy = Mathf.DeltaAngle(yaw, WallYaw); Me.Act("telll", 1f, false); for (float t = 0f; t < 2.2f; t += Dt) { Me.FaceNow(yaw + turnBy * Mathf.SmoothStep(0f, 1f, t / 2.2f)); yield return null; } Me.FaceNow(WallYaw); Run.Script?.Tell("f9climb", 1); Me.Act("jump", 1f, true); for (float t = 0f; t < 1.4f; t += Dt) { float k = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((t - .2f) / .7f)); Me.Pos = Vector3.Lerp(from, Wall, k) + Vector3.up * (6f * 4f * k * (1f - k)); yield return null; }
                Me.Act("climb", .75f, true); float high = Rise, went = 0f; while (went < high) { float d = 9f / 2.4f * .75f * Dt; went += d; Me.Pos = Wall + Vector3.up * went; Me.FaceNow(WallYaw); yield return null; } rose = 1f; Me.Act("cling", 1f, true); Run.Script?.Tell("f9climb", 2);
            }
            // He holds still, breathes, and now and then he shakes himself.
            Me.Act("cling", 1f, true); for (float t = 0f; t < 7.5f && Act_ == 2; t += Dt) { Me.FaceNow(WallYaw); yield return null; } if (Act_ != 2) yield break; var up = OnHim(); if (up != null && turn++ % 2 == 0) { yield return Fetch(up); yield break; } var who = Hard9() ?? T; if (who != null) Me.Target = who.Index; double at = Next(4, .8f); while (Until(at) > .8f) yield return null; Me.Say("_tell"); Hold(PitMood.Hot, true); yield return Do("shake", 1f, who == null ? Me.Aim : who.Chest); Hold(PitMood.Hot, false); Shook++;
        }
        internal float Rise = 9f;
        /// <summary>Whoever sits on his back and shoots at his neck has to look around too: his hand comes for the one who has been there longest. Shown by the closing ring; one ring farther down it finds nobody. It is a careful hand: it sets one down on a roof.</summary>
        IEnumerator Fetch(PitBody b) { Me.Target = b.Index; Me.Say("_tell"); Me.Act("reach", Slow9 / Run.Level.Tell, true, b.Chest); float take = EventAt("reach", "take", 1f) * Run.Level.Tell / Slow9; yield return Still(take + .06f); Run.Script?.Fetched9(Me, Me.Aim, Palm); yield return Still(1.2f * Run.Level.Tell); Me.Act("cling", 1f, true); }
        internal const float Palm = 2.3f, Slow9 = .7f; internal Vector3? Hand9 { get { return Doing("reach") && Me.Rig.ActionTime < EventAt("reach", "take", 1f) ? Me.Aim : (Vector3?)null; } }
        PitBody OnHim() { PitBody best = null; foreach (var b in Run.Bodies) if (b.Standing && Run.Script.On9(this, b.Index) && (best == null || b.Feet.y > best.Feet.y)) best = b; return best; }
        internal override void Began(string clip) { if (clip == "reach" && Act_ == 2) Run.Hazards.Burst(Me.Aim, Palm, EventAt("reach", "take", 1f) * Run.Level.Tell / Slow9, 10f, 0f, PitPain.Bash, BlockShots.Pink, "thump"); }
        /// <summary>He shakes himself: whoever does not hold on flies off, and what was lost in his fur since Tuesday comes down on the others.</summary>
        void Shaken()
        {
            Run.Script?.Shaken9(Me); if (!Run.Quiet) Run.Sound.Play("kingconga_do", Me.Middle, 1f); flies++; for (int i = 0; i < Run.Bodies.Count; i++) { var b = Run.Bodies[i]; if (!b.Standing || Run.Script.On9(this, i)) continue; for (int k = 0; k < 3; k++) { var at = b.Feet + (k == 0 ? Vector3.ClampMagnitude(PitNav.Flat(b.Velocity) * .8f, 4f) : Quaternion.Euler(0f, 97f * flies + 180f * k, 0f) * Vector3.forward * 4.2f); rain.Add(new Drop9 { At = Run.OnFloor(at + Vector3.up), High = b.Feet.y - Run.OnFloor(b.Feet).y > 2f && k == 0 ? b.Feet : (Vector3?)null, For = 1.35f + .3f * k }); } }
        }
        sealed class Drop9 { public Vector3 At; public Vector3? High; public float Age, For; public PitRig Rig; public bool Shown; } readonly List<Drop9> rain = new List<Drop9>();
        void Rain(float dt)
        {
            for (int i = rain.Count - 1; i >= 0; i--)
            {
                var d = rain[i]; d.Age += dt; var at = d.High ?? d.At; if (!d.Shown) { d.Shown = true; if (d.High.HasValue) Run.Hazards.Burst(at + Vector3.up, 2.2f, d.For, 12f, 5f, PitPain.Bash, BlockShots.Taxi, "thump"); if (!Run.Quiet) { if (!d.High.HasValue) Fx.Warn(d.At, 2f, d.For, SkyShots.Red); var m = Run.Prop("car" + (1 + i % 4)); if (m != null) { d.Rig = new PitRig(m, Run.Stage, "Lost in the fur"); d.Rig.Light = Color.Lerp(Run.Floor.LightAt(at + Vector3.up * 2f), Color.white, .3f); d.Rig.Root.localScale = Vector3.one * .6f; } } } float k = Mathf.Clamp01(d.Age / d.For); if (d.Rig != null) { d.Rig.Root.SetPositionAndRotation(at + Vector3.up * (24f * (1f - k * k)), Quaternion.Euler(200f * d.Age, 90f * i, 60f)); d.Rig.Step(dt); }
                if (d.Age < d.For && Act_ < 3) continue; d.Rig?.Dispose(); rain.RemoveAt(i); if (Act_ < 3 && !d.High.HasValue) Run.Hazards.Blast(at, 2f, .01f, 12f, 5f, BlockShots.Taxi, PitPain.Bash, false, null, "thump");
            }
        }

        // ---- what counts
        bool Nail(int shape, Vector3 at, float near) { if (shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak) { Vector3 b = Me.Rig.Point("bow"); return (at - b).magnitude > 5f; } for (int i = 1; i <= 6; i++) if ((Me.Rig.Point("nail" + i) - at).magnitude < near) return true; return (Me.Rig.Point("handL") - at).magnitude < near + 2f || (Me.Rig.Point("handR") - at).magnitude < near + 2f; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool weak = shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; if (by is PitPuppet && Worth) weak = true; /* test players hit what glows */ return Act_ >= 3 ? 0f : weak ? 1f : .3f; }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { base.Skin(shape, kind); return Act_ >= 3 ? PitHitKind.Armor : kind == PitHitKind.Weak && Act_ == 1 && Bow9(shape) ? PitHitKind.Body : kind; }
        /// <summary>The tie, not a finger: in act one it does not count yet.</summary>
        bool Bow9(int shape) { return shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Bones[Me.Model.Hits[shape].Bone] == "bow"; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f || Act_ >= 3) return 0f; bool fake = by >= 0 && by < Run.Bodies.Count && Run.Bodies[by] is PitPuppet; if (Act_ == 1) { /* the tape counts whenever one can see it; while the hand lies still it counts in full */ if (Nail(-1, at, 2.4f) || fake && Fingers) { fingers += amount; if (!Fingers) amount *= .7f; } else amount *= Fingers ? .25f : .12f; return Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Me.Most * Two)); }
            bool tie = fake || (at - Me.Rig.Point("bow")).magnitude < 4.5f; if (tie && by >= 0 && by < Run.Bodies.Count && !Run.Script.On9(this, by) && Vector3.Distance(Run.Bodies[by].Chest, Me.Rig.Point("bow")) > 16f) amount *= .3f; /* from a roof it only wears thin: go up */ if (!tie && !(fake && Run.Script.On9(this, by))) return Mathf.Min(amount * .1f, Mathf.Max(0f, Me.Hp - Me.Most * (Three + .12f))); amount = Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Me.Most * Three)); bow += amount; if (bow > Me.Most * .1f) { bow = 0f; Me.Say("_hurt", 1.2f); if (!Doing("shake")) Me.Act("bowhurt", 1f, true); /* held: let go of, he would sit in the air until his next move, with everybody who hangs on him inside his fur */ } if (Me.Hp - amount <= Me.Most * Three + 1f && Act_ == 2) { Act_ = 3; Hold(PitMood.Hot, false); Me.Rethink(Slides()); } return amount;
        }
        /// <summary>The bow tie comes undone. He slides down, sits, and looks at his hands.</summary>
        IEnumerator Slides() { Run.Script?.Tell("f9climb", 3); yield return Still(.6f); Me.Act("slide", 1f, true); var from = Me.Pos; for (float t = 0f; t < 1.6f; t += Dt) { Me.Pos = Vector3.Lerp(from, Wall, Mathf.SmoothStep(0f, 1f, t / 1.3f)); yield return null; } Me.Act("sad", 1f, true); yield return Still(3f); Me.Act("sadidle", 1f, true); Run.Script?.Tell("f9climb", 4); }
        internal override bool LastStand(int by) { Me.Hp = 1f; return true; }
        /// <summary>Nobody has to know how: the story helps after a while.</summary>
        internal void Ease() { if (Act_ == 1) Me.Wound(Me.Most * .05f, Me.Rig.Point("nail1"), Vector3.zero, PitPain.Bash, -1, 0f); else if (Act_ == 2 && rose >= 1f) { float cut = Mathf.Min(Me.Most * .075f, Me.Hp - Me.Most * Three); Me.Wound(Mathf.Max(1f, cut), Me.Rig.Point("bow"), Vector3.zero, PitPain.Bash, -1, 0f); } }
        /// <summary>A guest sees by what he does which act it is: what glows, what counts, and where to aim.</summary>
        void Seen9() { if (Act_ == 1 && Climbs) { Act_ = 2; waves.Clear(); } if (Act_ == 2 && rose < 1f && (Doing("cling") || Doing("shake") || Doing("reach"))) rose = 1f; if (Act_ == 2 && (Doing("slide") || Doing("sad") || Doing("sadidle"))) Act_ = 3; }
        internal override void Frame(float dt) { if (!Run.Host) Seen9(); else if (Act_ == 2 && rose >= 1f && !Me.Dead && (!Climbs || Doing("bowhurt") && Me.Rig.ActionTime >= .8f)) Me.Act("cling", 1f, true); Waves(dt); Rain(dt); if (Me.Dead || Run.Quiet) return; if (Fingers) { for (int i = 0; i < 1; i++) Beacon(Me.Rig.Point("nail" + (1 + (int)(Me.Age * 6f) % 6)), 1.1f, dt); } else if (Climbs) Beacon(Me.Rig.Point("bow"), 2.4f, dt); }
    }
}
#endif
