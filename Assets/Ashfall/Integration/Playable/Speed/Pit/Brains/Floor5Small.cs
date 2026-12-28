#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor5(Dictionary<string, Func<PitBrain>> table)
        {
            table["pufferpunk"] = () => new Brains.PufferPunk(); table["moray"] = () => new Brains.MorayMi(); table["jellyroll"] = () => new Brains.JellyRoll(); table["bottombouncer"] = () => new Brains.BottomBouncer(); table["hammerhead"] = () => new Brains.Hammerhead(); table["school"] = () => new Brains.SchoolOfRock(); table["pearl"] = () => new Brains.PearlClutcher(); table["angler"] = () => new Brains.Angler(); table["mine"] = () => new Brains.SeaMine(); table["chain_lock"] = () => new Brains.ChainLock(); table["heart"] = () => new Brains.BassHeart(); table["hungerpang"] = () => new Brains.HungerPang(); table["butterflies"] = () => new Brains.Butterflies();
            // Noises: borrowed from whoever sounds most like them, until they have their own.
            Lend("pufferpunk", "brollybat", "popstar_tell_inflate", "brollybat_open"); Lend("moray", "tapeworm", "moray_hum", "tapeworm_do_bite"); Lend("jellyroll", "wobble", "lamp_on", "jelly_zap"); Lend("bottombouncer", "bouncer", "bouncer_tell_slam", "bouncer_do_slam"); Lend("hammerhead", "baggagecase", "hammerhead_growl", "swim_rush"); Lend("school", "klepto", "klepto_tell_snatch", "swim_rush"); Lend("pearl", "popstar", "popstar_tell_inflate", "popstar_do_inflate"); Lend("angler", "mamahoard", "angler_growl", "angler_snap"); PitSound.Like["angler_idle"] = PitSound.Like["angler_move"] = "";
            PitSound.Like["hungerpang_idle"] = PitSound.Like["hungerpang_spawn"] = "hungerpang_grr"; PitSound.Like["hungerpang_move"] = "hungerpang_step"; PitSound.Like["hungerpang_hurt"] = "hungerpang_hit"; PitSound.Like["hungerpang_tell"] = "hungerpang_tell_gong"; PitSound.Like["hungerpang_do"] = "hungerpang_do_gong"; PitSound.Like["butterflies_idle"] = PitSound.Like["butterflies_move"] = PitSound.Like["butterflies_spawn"] = PitSound.Like["butterflies_tell"] = "butterflies_loop"; PitSound.Like["butterflies_hurt"] = "butterflies_hit"; PitSound.Like["butterflies_dive"] = "butterflies_tell_dive"; PitSound.Like["butterflies_do"] = "butterflies_do_bite";
            foreach (string thing in new[] { "mine", "chain_lock", "heart" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[thing + what] = ""; PitSound.Like["chain_lock_hurt"] = "armor_tink"; PitSound.Like["heart_hurt"] = PitSound.Like["angler_heart"] /* loads it with him */ = "subwoofer_hurt";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What DEEP CUTS throws.</summary>
    internal static class SeaShots
    {
        internal static readonly Color Lime = new Color(.78f, 1f, .2f), Brass = new Color(1f, .78f, .32f), Aqua = new Color(.45f, 1f, .92f), Pearly = new Color(1f, .86f, .94f), Pink = new Color(1f, .4f, .82f), Foam = new Color(.82f, .97f, 1f);
        internal static readonly PitShotKind Spike = new PitShotKind("spike") { Speed = 6.5f, Damage = 7f, Radius = .11f, Life = .95f, Push = 1.4f, Ink = Lime, Pain = PitPain.Cut, Tumble = false, Spin = 0f, Sound = "shot_wall" };
        internal static readonly PitShotKind Harpoon = new PitShotKind("harpoon") { Speed = 13f, Damage = 9f, Radius = .16f, Life = 1.25f, Push = 0f, Ink = Brass, Pain = PitPain.Cut, Tumble = false, Spin = 0f, Sound = "shot_wall", Landed = Hooked };
        internal static readonly PitShotKind Ball = new PitShotKind("pearlball") { Speed = 8.5f, Damage = 13f, Radius = .42f, Life = 4.5f, Bounces = 2, Push = 4f, Ink = Pearly, Pain = PitPain.Bash, Spin = 260f, Sound = "thump" };
        internal static readonly PitShotKind Rings = new PitShotKind("bubblering") { Speed = 5.2f, Damage = 8f, Radius = .5f, Life = 4.6f, Push = 3f, Ink = Foam, Pain = PitPain.Noise, Tumble = false, Spin = 0f, Stoppable = false, Sound = "shot_wall" };
        /// <summary>The hook is in: he winds you in on his cable. Punch, cut or shoot him to get off it.</summary>
        static void Hooked(PitRun run, PitShot shot, PitBody b) { if (b == null || shot.By == null || shot.By.Dead || !b.Owned) return; run.Grab(b, new PitGrip { By = shot.By, Point = "muzzle", Strength = 60f, Pull = 3f, Near = 2f, Damage = 0f, Most = 2.4f }); }
    }

    /// <summary>What everybody in the water shares: they hang by the middle of their body, tilt along their way, and nobody gets lost behind a rock.</summary>
    internal abstract class SeaBrain : SkyBrain
    {
        protected void Afloat(float turn = 260f) { Me.Flying = Me.Keel = true; Me.TurnRate = turn; Guts = PitBit.Ring; GutsInk = SeaShots.Foam; }
        /// <summary>A person in the water shoots well and has all the room there is: they take more than what their file says.</summary>
        protected void Tough(float k) { Me.Most *= k; Me.Hp = Me.Most; }
        /// <summary>Nose up and down with the way it swims.</summary>
        protected void Tilt(float dt, float most = 55f, float quick = 6f) { float v = Me.Vel.magnitude, to = v < .4f ? 0f : -Mathf.Clamp(Mathf.Asin(Mathf.Clamp(Me.Vel.y / v, -1f, 1f)) * Mathf.Rad2Deg, -most, most); Lean = Mathf.Lerp(Lean, to, 1f - Mathf.Exp(-quick * dt)); }
        protected void Trail(float dt, float every = .16f) { if (Run.Quiet || (wake -= dt) > 0f || !Run.Water.Wet(Me.Pos)) return; wake = every; Fx.Burst(PitBit.Ring, Me.Pos - Me.Front * Me.Radius, 1, .3f, .05f, .9f, new Color(.8f, .97f, 1f, .5f), -1.6f); } float wake;
        /// <summary>Host: somebody nobody has seen for a while comes out from behind things: beside or behind the target first, so that it does not pop up in front of a nose.</summary>
        protected void Lost(float dt, float far = 7f)
        {
            var t = T; if (!Run.Host || Me.Dead || t == null || SeesT || Me.Is(PitMood.Hot | PitMood.Air)) { gone = 0f; return; } if ((gone += dt) < 5f) return; gone = 2.5f; float mine = Mathf.Atan2(t.Look.x, t.Look.z) * Mathf.Rad2Deg;
            for (int i = 0; i < 12; i++) { float a = mine + (i % 2 == 0 ? 1f : -1f) * (150f - i * 9f); var p = t.Chest + Quaternion.Euler(0, a, 0) * Vector3.forward * far + Vector3.up * (.8f - .15f * i); if (!Run.Floor.In(Me.Room, p) || Run.Water.On && p.y > Run.Water.Top - .5f || !Run.Floor.Clear(t.Chest, p) || Physics.CheckSphere(p, Mathf.Min(.5f, Me.Radius), Run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; Me.Pos = p; Me.Vel = Vector3.zero; Me.Rethink(null); gone = 0f; return; }
        }
        float gone;
        /// <summary>A blow along a line (a neck, a tongue, a charge): every machine for its own bodies, each once per blow.</summary>
        protected void Sweep(Vector3 a, Vector3 b, float radius, PitBlow blow) { foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing || (swept & 1 << body.Index) != 0) continue; Vector3 on; if (body.Miss(a, b, out on) > radius + PitBody.Thick) continue; swept |= 1 << body.Index; Land(blow, body, on); } } protected int swept;
        /// <summary>Somewhere round the target in all three directions, never above the water.</summary>
        protected Vector3 Round(PitBody t, float angle, float far, float up) { var p = t.Chest + Quaternion.Euler(0, angle, 0) * Vector3.forward * far + Vector3.up * up; if (Run.Water.On) p.y = Mathf.Min(p.y, Run.Water.Top - .5f); return p; }
        protected float Bearing(PitBody t) { return Mathf.Atan2(Me.Pos.x - t.Chest.x, Me.Pos.z - t.Chest.z) * Mathf.Rad2Deg; }
        protected float Gap3 { get { var t = T; return t == null || !t.Standing ? 99f : Vector3.Distance(t.Chest, Me.Pos); } }
    }

    /// <summary>PUFFER PUNK: swims up, blows up, spikes all round. The question: near or far? The answer: away before it is round; or, once it is round, hit it: it flies like a pinball and bursts on the first of its friends.</summary>
    internal sealed class PufferPunk : SeaBrain
    {
        internal static int Batted; Vector3 fly; float flown; int by = -1, bounces; internal override float Shy { get { return 3.4f; } }
        internal override void Setup() { Afloat(); Tough(1.7f); Stagger = 0f; GutsInk = SeaShots.Lime; Contact = new PitBlow { Damage = 6f, Radius = .62f, Push = 3f, Pain = PitPain.Cut, High = 0f, Sound = "hit" }; On("puff", "burst", Spikes); }
        internal bool Big { get { return Doing("round") || Doing("spin") || Doing("puff") && Me.Rig.ActionTime > .55f; } }
        void Spikes() { Me.Say("_do"); for (int i = 0; i < 11; i++) { float a = Me.Yaw + i * 360f / 11f, up = i % 3 == 0 ? 26f : i % 3 == 1 ? -14f : 4f; Run.Shots.Fire(SeaShots.Spike, Me.Pos, Quaternion.Euler(-up, a, 0) * Vector3.forward * SeaShots.Spike.Speed, Me, Me.Target); } if (!Run.Quiet) { Fx.Pop(PitBit.Ring, Me.Pos, .5f, 3.2f, .35f, SeaShots.Lime); Fx.Pop(PitBit.Star, Me.Pos, .4f, 1.6f, .18f, Color.white); } }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } float a = Bearing(T) + Rnd(-50f, 50f), high = Rnd(-.8f, .35f), off = Rnd(3.6f, 5.2f); yield return FlyTo(() => T == null ? Me.Pos : Round(T, a, off, high), .7f, 3.5f, 1f); yield return Claim2(); if (!Turn || T == null) { Free(); yield break; }
            yield return FlyTo(() => T == null ? Me.Pos : T.Chest + (Me.Pos - T.Chest).normalized * 1.9f, .4f, 2.4f, 1.35f); if (Gap3 > 4.5f) { Free(); yield break; }
            float want = .95f * Run.Level.Tell + (Watched ? 0f : .35f); Me.Say("_tell"); Me.Act("puff", .85f / want, true); bool shown = false; for (float t = 0f; t < want; t += Dt) { if (T != null) Me.Face(T.Feet); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, null, false); } yield return null; }
            Free(); Me.Act("round", 1f, true); Hold(PitMood.Hot, true); for (float t = 0f; t < 3.2f; t += Dt) { Me.Go(Vector3.up * (.25f * Mathf.Sin(t * 3f))); yield return null; } Hold(PitMood.Hot, false); Me.Rest(); yield return Do("flat"); yield return Hover(4.4f, 1.2f, .6f, .6f);
        }
        IEnumerator Claim2() { Turn = false; for (float t = 0f; t < 4f && T != null; t += .3f) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } yield return Hover(4.4f, 1.3f, .3f, .6f); } }
        /// <summary>Host: hit while round. It takes no harm, it becomes a ball.</summary>
        internal override float Taken(float amount, PitPain pain, int who, Vector3 at)
        {
            if (amount <= 0f || who < 0 || who >= Run.Bodies.Count || !Big) return amount; if (Doing("spin")) return 0f; by = who; var body = Run.Bodies[who]; fly = (Me.Pos - body.Chest).normalized; PitFoe best = null; float least = 38f; foreach (var f in Run.Foes) { if (f == Me || f.Dead || f.Room != Me.Room || !f.Targetable) continue; var d = f.Middle - Me.Pos; float off = Vector3.Angle(fly, d); if (d.magnitude < 14f && off < least && Run.Floor.Clear(Me.Pos, f.Middle)) { least = off; best = f; } }
            if (best != null) fly = (best.Middle - Me.Pos).normalized; /* a little help: it goes for whoever stands roughly there */ flown = 0f; bounces = 0; Me.Rethink(Pinball()); return 0f;
        }
        IEnumerator Pinball() { Batted++; Drives = true; Me.Act("spin", 1f, true); while (true) yield return null; }
        internal override void Drive(float dt)
        {
            flown += dt; float v = 12f * Mathf.Max(.35f, 1f - flown * .28f); var step = fly * v * dt; RaycastHit hit; if (Physics.SphereCast(Me.Pos, .38f, fly, out hit, step.magnitude + .08f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { fly = Vector3.Reflect(fly, hit.normal); bounces++; Me.Say("_hurt", .7f); } else Me.Pos += step; if (Run.Water.On && Me.Pos.y > Run.Water.Top - .3f) { Me.Pos.y = Run.Water.Top - .3f; fly.y = -Mathf.Abs(fly.y); }
            Me.FaceNow(Me.Yaw + 700f * dt); foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Room == Me.Room && f.Targetable && f.Gap(Me.Pos, Me.Pos) < .85f) { Bang(); return; } if (flown > 2f || bounces > 4) Bang();
        }
        void Bang() { Drives = false; var body = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; var at = Me.Pos; Run.Kill(Me, by, fly * 2f); Run.BlastFoes(at, 2.3f, 95f, 5f, body); }
        internal override void Fell(Vector3 push) { if (!Run.Quiet && Big) { Run.Boom(Me.Pos, 1.6f, SeaShots.Lime, "shirtgun_burst"); } }
        internal override void Frame(float dt) { if (Me.Dead) return; if (!Drives) Lost(dt); Tilt(dt, 40f); bool big = Big; var c = Me.ShapeCollider(0) as SphereCollider; if (c != null) c.radius = big ? .62f : .26f; Roll = Doing("spin") ? Roll + 500f * dt : Mathf.Lerp(Roll, 0f, dt * 5f); }
    }

    /// <summary>MORAY MI: lives in round holes. The question: which one is it now? The answer: the one that hums and has yellow eyes; wait beside it, not in front, and hit the neck while it is out.</summary>
    internal sealed class MorayMi : SeaBrain
    {
        /// <summary>Holes with a cork in them: nobody comes out of there any more (host). Lair: the number of its hole now, 0: none.</summary>
        internal static readonly HashSet<int> Corked = new HashSet<int>(); internal int Lair { get { return hole == null ? 0 : Array.IndexOf(Holes, hole); } }
        Vector3 home = Vector3.one * 1e9f, way = Vector3.forward, aim = Vector3.forward; string hole; static readonly string[] Holes = Names("hole", ""), Fronts = Names("hole", "b"); static string[] Names(string a, string b) { var l = new string[25]; for (int i = 0; i < l.Length; i++) l[i] = a + i + b; return l; } readonly PitBlow bite = new PitBlow { Damage = 15f, Push = 3f, Pain = PitPain.Bash, Sound = "hit" }; internal override bool Worth { get { return !Me.Is(PitMood.Hidden); } } internal override float Shy { get { return 3.6f; } }
        internal override void Setup() { Rooted = true; Tough(1.2f); Me.Flying = Me.Keel = true; Me.TurnRate = 999f; Stagger = .5f; ReelSeconds = 1.5f; GutsInk = new Color(1f, .88f, .2f); On("strike", "strike", () => { if (!Run.Quiet) { Fx.Burst(PitBit.Ring, Me.Rig.Point("mouth"), 8, 2.5f, .08f, .6f, SeaShots.Foam, -1f); } }); }
        protected override IEnumerator Enter() { yield break; }
        /// <summary>Which way the hole looks: from its mark to the one in front of it (holes in floors and ceilings, too).</summary>
        void Find() { if ((home - Me.Pos).sqrMagnitude < .02f) return; home = Me.Pos; hole = null; way = Quaternion.Euler(0, Me.Yaw, 0) * Vector3.forward; float least = 1.2f; for (int i = 1; i < Holes.Length; i++) { Vector3 at, front; float yaw; if (!Run.Floor.Mark(Me.Room, Holes[i], out at, out yaw)) continue; float d = Vector3.Distance(at, Me.Pos); if (d > least) continue; least = d; hole = Holes[i]; way = Run.Floor.Mark(Me.Room, Fronts[i], out front, out _) && (front - at).sqrMagnitude > .05f ? (front - at).normalized : Quaternion.Euler(0, yaw, 0) * Vector3.forward; } aim = way; }
        bool Choose()
        {
            var t = T; if (t == null) return false; int best = -1; float least = 1e9f; for (int i = 1; i < Holes.Length; i++) { Vector3 at, front; float yaw; if (Corked.Contains(i) || !Run.Floor.Mark(Me.Room, Holes[i], out at, out yaw)) continue; bool taken = false; foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Kind == "moray" && (f.Pos - at).sqrMagnitude < .5f) taken = true; if (taken) continue; var w = Run.Floor.Mark(Me.Room, Fronts[i], out front, out _) && (front - at).sqrMagnitude > .05f ? (front - at).normalized : Quaternion.Euler(0, yaw, 0) * Vector3.forward; var d = t.Chest - at; float score = Mathf.Abs(d.magnitude - 3.2f) + Vector3.Angle(w, d) * .02f + Rnd(0f, 1.6f) + (Holes[i] == hole ? 1.2f : 0f) - Mathf.Clamp(Vector3.Dot(t.Look, -d.normalized), 0f, 1f) * 1.2f; if (score < least) { least = score; best = i; } }
            if (best < 0) return false; Vector3 p; float y; Run.Floor.Mark(Me.Room, Holes[best], out p, out y); Me.Pos = p; Find(); Me.FaceNow(Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg); return true;
        }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); Hold(PitMood.Hidden, true); Me.Act("hidden", 1f, true); yield return Still(Rnd(.4f, 1f)); if (!Choose()) { yield return .4f; yield break; } for (float t = 0f; t < 2.5f && (T == null || Vector3.Distance(T.Chest, Me.Pos) > 4.6f || Vector3.Angle(way, T.Chest - Me.Pos) > 62f); t += Dt) yield return null; if (T == null || Vector3.Distance(T.Chest, Me.Pos) > 5.4f) yield break; yield return Claim3(); if (!Turn) { Free(); yield break; }
            // The hum ends on a beat, so that the ear learns it.
            Hold(PitMood.Hidden, false); float want = Mathf.Max(.8f, 1.05f * Run.Level.Tell) + (Watched ? 0f : .35f); double hit = Next(1, want); want = Mathf.Clamp(Until(hit) - .3f, .7f, 2.2f); Me.Act("hum", 1f, true, T.Chest); Me.Say("_tell"); bool shown = false; for (float t = 0f; t < want; t += Dt) { if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, "mouth", false); if (T != null) Me.Act("hum", 1f, true, Ahead(9f, .5f)); } yield return null; }
            swept = 0; Hold(PitMood.Open, true); yield return Do("strike", 1f); Free(); Me.Act("out", 1f, true); yield return Still(1.9f); Hold(PitMood.Open, false); yield return Do("back");
        }
        IEnumerator Claim3() { Turn = false; for (float t = 0f; t < 3f; t += Dt) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } yield return null; } }
        internal override void Began(string clip) { if (clip == "strike") { swept = 0; Me.Say("_do"); } }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.3f : 1f; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; Find(); bool live = Doing("hum") || Doing("strike") || Doing("out"); var to = way; if (live) { var d = (Me.Aim - Me.Pos).normalized; if (d.sqrMagnitude > .5f) to = Vector3.RotateTowards(way, d, 34f * Mathf.Deg2Rad, 0f); } aim = Vector3.Slerp(aim, to, 1f - Mathf.Exp(-11f * dt)); var flat = PitNav.Flat(aim); if (flat.sqrMagnitude > .004f) Me.FaceNow(Mathf.Atan2(aim.x, aim.z) * Mathf.Rad2Deg); Me.Yaw = flat.sqrMagnitude > .004f ? Mathf.Atan2(aim.x, aim.z) * Mathf.Rad2Deg : Me.Yaw; Lean = -Mathf.Asin(Mathf.Clamp(aim.y, -1f, 1f)) * Mathf.Rad2Deg;
            if (Doing("strike") && Me.Rig.ActionTime > .16f && Me.Rig.ActionTime < .5f) Sweep(Me.Pos + aim * .4f, Me.Rig.Point("mouth"), .3f, bite); if (Run.Quiet || !Doing("hum")) return; Beacon(Me.Pos + aim * .7f, .26f, dt);
        }
    }

    /// <summary>JELLY ROLL: a dancer with a shock. The question: when? The answer: on the beat it is bright, between the beats it is dark; pass or hit it in the dark. One that bursts while it is bright takes its neighbors along.</summary>
    internal sealed class JellyRoll : SeaBrain
    {
        const float Reach = 1.05f; readonly PitBlow shock = new PitBlow { Damage = 11f, Push = 2.5f, Pain = PitPain.Shock, Stoppable = false, Sound = "you_shock" }; bool flash; internal static bool Dance; /// <summary>Seconds it stays bright after the beat.</summary>
        float bright; internal bool Lit_ { get { return bright > 0f; } } internal override float Shy { get { return 3.2f; } } internal override bool Worth { get { return !Lit_; } }
        internal override void Setup() { Afloat(90f); Tough(1.4f); Stagger = 0f; GutsInk = Me.Variant % 3 == 0 ? SeaShots.Pink : Me.Variant % 3 == 1 ? SeaShots.Aqua : SeaShots.Lime; GutsCount = 16; }
        protected override IEnumerator Enter() { yield break; }
        /// <summary>Variant 1 and up: every second time only, by turns; in a fight all of them, every time.</summary>
        protected override IEnumerator Life()
        {
            int every = Dance ? 4 : 2; double at = Next(every, .55f); if (Dance && Me.Variant % 2 == 1) at += 2; for (float most = 6f; most > 0f && Until(at) > .47f; most -= Dt) { Drift(); yield return null; } { Me.Act("glow", 1f, true); for (float t = 0f; t < .47f; t += Dt) { Drift(.4f); yield return null; } for (float t = 0f; t < .68f; t += Dt) { Drift(.4f); yield return null; } Me.Act("dark", 1f, true); } yield return .12f;
        }
        void Drift(float pace = 1f) { var t = T; if (Dance || t == null) { Me.Go(new Vector3(Mathf.Sin(Me.Age * .5f + Me.Id * 2f) * .12f, Mathf.Cos(Me.Age * .7f + Me.Id) * .16f, Mathf.Cos(Me.Age * .4f + Me.Id) * .12f)); return; } float close = Few ? 1.3f : 1.7f + Me.Id % 3 * .8f; var goal = t.Chest + (Me.Pos - t.Chest).normalized * close + Vector3.up * (.5f * Mathf.Sin(Me.Age * .8f + Me.Id)); Me.Go(Vector3.ClampMagnitude(goal - Me.Pos, 1f) * (Me.Speed * pace * (Few ? 3.6f : 2.6f))); Me.Face(t.Feet); }
        internal override void Began(string clip) { if (clip == "glow") flash = false; else if (clip == "dark") { bright = 0f; Me.Say("_move", .3f); } }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; if (!Dance) Lost(dt, 6f); if (Doing("glow") && !flash && Me.Rig.ActionTime > .44f) { flash = true; bright = .62f; swept = 0; if (!Run.Quiet && Run.Near(Me.Pos)) Run.Sound.Play("jelly_zap", Me.Pos, .5f); if (!Run.Quiet) { Fx.Pop(PitBit.Ring, Me.Pos, .6f, 2.4f, .4f, GutsInk); Fx.Pop(PitBit.Star, Me.Pos, .5f, 2.1f, .22f, Color.white); } if (Me.Model.Has("bright")) Me.Rig.Play("bright", 1f, true); }
            bright = Mathf.Max(0f, bright - dt); if (Lit_) Sweep(Me.Pos + Vector3.up * .25f, Me.Pos + Vector3.down * .55f, Reach * Me.Scale - PitBody.Thick, shock); Me.Rig.Glow = Lit_ ? 2.2f : Mathf.Max(.55f, Me.Rig.Glow - dt * 3f); Me.Lit = Lit_ ? 1.6f : 0f; Lean = 0f;
        }
        internal override void Died(int by) { if (!Lit_ && !Doing("glow")) return; var body = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; Run.BlastFoes(Me.Pos, 3f, 60f, 2f, body, PitPain.Shock); }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; bool lit = Lit_; Fx.Pop(PitBit.Star, Me.Pos, .4f, lit ? 5f : 2f, .3f, GutsInk); Run.Sound.Play(lit ? "jelly_zap" : "shirtgun_burst", Me.Pos, lit ? 1f : .5f); if (lit) foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Room == Me.Room && Vector3.Distance(f.Pos, Me.Pos) < 3.2f) Fx.Line(Me.Pos, f.Middle, .16f, .25f, Color.white, PitBit.Bolt); }
    }
}
#endif
