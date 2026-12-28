#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What the two big ones of ON AIR share: a named mark on their body for every shape, casting so that the clip's event falls at the end of the warning, news about their state for friends.</summary>
    internal abstract class SkyBoss : SkyBrain
    {
        readonly Dictionary<string, int[]> parts = new Dictionary<string, int[]>(StringComparer.Ordinal); /// <summary>Which numbered part (valve1.., fuse1..) a hit shape belongs to: 0 none.</summary>
        protected int Part(int shape, string stem, int most)
        {
            int[] partOf; if (!parts.TryGetValue(stem, out partOf)) /* one list per kind of part: he has fuses AND eyes */ { parts[stem] = partOf = new int[Me.Model.Hits.Length]; for (int i = 0; i < partOf.Length; i++) { var h = Me.Model.Hits[i]; if (h.Kind != PitHitKind.Weak) continue; string bone = Me.Model.Bones[h.Bone]; float least = 1.2f; for (int n = 1; n <= most; n++) { if (bone == stem + n) { partOf[i] = n; break; } PitPoint p; if (Me.Model.Points.TryGetValue(stem + n, out p) && p.Bone == h.Bone && Vector3.Distance(p.At, h.At) < least) { least = Vector3.Distance(p.At, h.At); partOf[i] = n; } } } }
            return shape >= 0 && shape < partOf.Length ? partOf[shape] : 0;
        }
        /// <summary>The closest part of these that is still whole (bits) to a place; 0 none.</summary>
        protected int Closest(Vector3 at, string stem, int most, int done, float reach) { int best = 0; float least = reach; for (int n = 1; n <= most; n++) { if ((done & 1 << n) != 0) continue; float d = Vector3.Distance(Me.Rig.Point(stem + n), at); if (d < least) { least = d; best = n; } } return best; }
        /// <summary>Plays a clip so slowly at first that its event falls after so many seconds; glints before it, lets the follow-through go by.</summary>
        protected IEnumerator Cast(string clip, string e, float seconds, bool follow = true, float lead = 6f, float after = .45f, string glint = null, Vector3? aim = null)
        {
            float at = Mathf.Max(.05f, EventAt(clip, e, .3f)), want = Mathf.Max(.5f, seconds * Run.Level.Tell) + (Watched ? 0f : .25f); Me.Say("_tell"); Me.Act(clip, Mathf.Clamp(at / want, .1f, 3f), true, aim ?? (T != null ? T.Chest : Me.Aim)); Hold(PitMood.Hot, Contact == null); bool shown = false; for (float t = 0f; t < want + .02f; t += Dt) { if (follow && T != null && t < want - .3f) Me.Face(T.Feet); if (!shown && t > want - .34f) { shown = true; Run.Glint(Me, glint, false); } yield return null; } Hold(PitMood.Hot, false); yield return Still(after); Me.Rest();
        }
        /// <summary>Host: everybody learns the state of this boss (a number); friends get it through the script's word "sky".</summary>
        protected void Share(int state) { News(state); Run.Net?.Tell("sky", Me.Id, state, Vector3.zero, ""); told = 0f; } internal abstract void News(int state); protected abstract int State { get; } float told;
        protected void Repeat(float dt) { if (!Run.Host || Run.Net == null || Me.Dead || (told += dt) < 2.5f) return; told = 0f; Run.Net.Tell("sky", Me.Id, State, Vector3.zero, ""); }
        /// <summary>Shells for somebody up in the air: bright rings that close where he is going, one where he is, the others beside him.</summary>
        protected void Airburst(PitBody t, string point, int n, float damage, float lowest, Color ink)
        {
            var from = Me.Rig.Point(point); for (int i = 0; i < n; i++) { float fuse = 1f + .28f * i; var at = t.Chest + Vector3.ClampMagnitude(t.Velocity, 13f) * (i % 2 == 0 ? fuse * Mathf.Lerp(.5f, 1f, Run.Level.Lead) : .15f) + (i == 0 ? Vector3.zero : Quaternion.Euler(0, i * 137f + Me.ShotCount * 53f, 0) * Vector3.forward * 1.6f); if (at.y < lowest) at.y = lowest; Run.Hazards.Burst(at, Eager ? 3.4f : 2.9f, fuse, damage, 6f, PitPain.Bash, ink); if (!Run.Quiet) { Fx.Line(from, Vector3.Lerp(from, at, .5f), .25f, .3f, ink); Fx.Confetti(from, 8, 9f); } }
        }
        protected bool Eager { get { return Run.Level.Melee > 1; } }
        protected static bool Fake(PitBody b) { return b is PitPuppet || PitTest.Driving; }
        protected static void Shove(PitBody b, Vector3 v) { if (b is PitSelf) SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); else { var p = b as PitPuppet; if (p != null) p.Push += v; } }
    }

    /// <summary>HOT AIR: a blimp with a mustache and a very good opinion of himself. The question: how do you hurt a balloon? The answer: open his four valves; each time he whistles once round the sky and cannot do a thing but scream.</summary>
    internal sealed class HotAir : SkyBoss
    {
        const float Orbit = 10.5f, Low = 1.1f, RamSpeed = 10f, ValveShare = .075f, Burst = .13f; const int All = 4; internal int Bits; readonly float[] sum = new float[All + 1]; internal Vector3 Home; internal bool HomeSet; float angle, wind = -1f, steam, hiss; int turn; int windHit; internal int OpenValves { get { int n = 0; for (int i = 1; i <= All; i++) if ((Bits & 1 << i) != 0) n++; return n; } } internal override float Shy { get { return 7f; } } internal override string[] Brood { get { return new[] { "pigeon" }; } }
        internal override void Setup() { Me.Flying = true; Me.TurnRate = 46f; Stagger = 0f; Fireproof = true; Me.Heft = 40f; Guts = PitBit.Puff; GutsInk = new Color(1f, .9f, .8f); GutsCount = 60; Linger = .8f; On("puff", "fire", () => { wind = 0f; windHit = 0; }); On("sandbags", "fire", Sacks); if (!Run.Quiet) { smoke = Draw; Fx.Extra += smoke; } if (!HomeSet) { Home = Me.Pos; } }
        Action<PitFx> smoke; internal override void Gone() { if (smoke != null) Run.Fx.Extra -= smoke; }
        internal override void News(int state) { int fresh = state & ~Bits; Bits = state; if (fresh != 0 && !Run.Quiet) for (int i = 1; i <= All; i++) if ((fresh & 1 << i) != 0) { var at = Me.Rig.Point("valve" + i); Fx.Hit(at, 2.2f, SkyShots.Yellow); Run.Shake(at, 1f); Me.Say("_hurt", 1.2f); } } protected override int State { get { return Bits; } }
        /// <summary>The deck itself, whatever is under a flyer; and is somebody well above it (or far below)? He sails up to him, blows farther, throws his bags so that they burst in the air, and rams at that height.</summary>
        float Stand { get { Vector3 at; float yaw; return Run.Script != null && Run.Script.RoomNow >= 0 && Run.Floor.Mark(Run.Script.RoomNow, "start1", out at, out yaw) ? at.y : Run.OnFloor(Home).y; } } bool High(PitBody b) { return b != null && (b.Feet.y - Stand > 2.4f || PitNav.Flat(b.Feet - Home).magnitude > Orbit + 7f); }
        float Ceil { get { return Deck + (Few3 ? Low : Low + 1.1f); } } bool Few3 { get { return OpenValves >= 2; } }
        Vector3 Spot(float a, float radius, float up) { return new Vector3(Home.x, Deck + up, Home.z) + Quaternion.Euler(0, a, 0) * Vector3.forward * radius; }
        protected override IEnumerator Enter() { Me.Say("_spawn"); yield return FlyTo(() => Spot(angle, Orbit, 3f), 1f, 3.5f, 2f); if (Me.Model.Has("taunt")) yield return Do("taunt"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .4f; yield break; } if (OpenValves >= All) { yield return Down(); yield break; }
            // Sails a piece round the platform, always looking down on somebody.
            angle += Rnd(35f, 80f) * (Chance(.5f) ? 1f : -1f); if (Eager && Few3 && T != null && Chance(.6f)) { Me.Say("_tell"); Run.Glint(Me, "basket", false); Me.Act("sandbags", 1.2f, false, Ahead(9f, .8f)); } /* bags fall while he sails; by the clip, so that friends see them too */ yield return FlyTo(() => Spot(angle, Orbit, Ceil - Deck + .8f), 1.2f, Eager ? 1.6f : 2.6f, 1f); int next = turn++ % 3; if (next == 2 && Far > (High(T) ? 34f : 24f)) next = 1;
            if (next == 0) { yield return Cast("puff", "fire", 1.2f, true, 0f, 1.5f, "mouth"); if (Eager && Few3) yield return Cast("puff", "fire", .9f, true, 0f, 1.5f, "mouth"); } else if (next == 1) yield return Cast("sandbags", "fire", 1.1f, true, 0f, .8f, "basket", Ahead(9f, Eager ? .8f : .4f)); else yield return Ram();
            yield return Rest(Rnd(.7f, 1.2f) * (Few3 && !Eager ? .7f : 1f) * (Eager ? .8f : 1f));
        }
        void Sacks() { if (High(T)) { Airburst(T, "basket", 1 + Run.Level.Ranged + (Few3 ? 1 : 0), 11f, Stand - 12f, SkyShots.Sand); return; } int n = 3 + Run.Level.Ranged; var from = Me.Rig.Point("basket"); for (int i = 0; i < n; i++) { var at = Me.Aim + (i == 0 ? Vector3.zero : Quaternion.Euler(0, i * 137f + Me.ShotCount * 31f, 0) * Vector3.forward * (1.9f + .75f * i)); at = Run.OnFloor(at + Vector3.up) + Vector3.up * .2f; var v = PitShots.Lob(from, at, 6.5f + .6f * i, SkyShots.Sack.Fall); Run.Shots.Fire(SkyShots.Sack, from, v, Me, Me.Target); if (!Run.Quiet) Fx.Warn(at, 1.7f, Mathf.Clamp(Vector3.Distance(from, at) / (6.5f + .6f * i), .35f, 3f), SkyShots.Red); } }
        /// <summary>Backs off, paints his way on the deck, and comes. A wall you built breaks, and so does his nose.</summary>
        IEnumerator Ram()
        {
            if (T == null) yield break; bool up = High(T); float at = up ? T.Chest.y - Me.Tall * .4f : 0f; Me.Say("_tell"); Me.Act("ram", .8f, true, T.Chest); float want = 1.25f * Run.Level.Tell; Hold(PitMood.Hot, true); var way = PitNav.Flat(T.Feet - Me.Pos).normalized; bool shown = false; for (float t = 0f; t < want; t += Dt) { if (t < want - .5f && T != null) { way = PitNav.Flat(T.Feet + PitNav.Flat(T.Velocity) * (up ? .6f * Run.Level.Lead : 0f) - Me.Pos).normalized; if (up) at = T.Chest.y - Me.Tall * .4f; } Me.Go(-way * 1.6f + Vector3.up * (up ? Mathf.Clamp(at - Me.Pos.y, -1f, 1f) * 7f : Mathf.Clamp(Deck + Low - Me.Pos.y, -1f, 1f) * 3f)); Me.Face(Me.Pos + way * 5f); if (!shown && t > want - .5f) { shown = true; Run.Glint(Me, "mouth", false); Me.Aim = Me.Pos + way * 20f; Me.Act("ram", 1f, true, Me.Aim); } yield return null; }
            Me.Bumped = false; for (float t = 0f; t < 2.6f && !Me.Bumped && PitNav.Flat(Me.Pos + way * 2f - Home).magnitude < Orbit + (up ? 24f : 5f) || t < .5f; t += Dt) { if (up && T != null) at = Mathf.MoveTowards(at, T.Chest.y - Me.Tall * .4f, 3f * Dt); Me.Go(way * (up ? 15f : RamSpeed) + Vector3.up * (up ? Mathf.Clamp(at - Me.Pos.y, -1f, 1f) * 5f : 0f)); Me.Face(Me.Pos + way * 5f); yield return null; } bool hurt = Me.Bumped; Me.Bumped = false; Hold(PitMood.Hot, false); Me.Rest(); angle = Mathf.Atan2(Me.Pos.x - Home.x, Me.Pos.z - Home.z) * Mathf.Rad2Deg;
            if (hurt) { Hold(PitMood.Open, true); Me.Act("stun", 1f, true); yield return Still(2.6f); Me.Rest(); Hold(PitMood.Open, false); }
        }
        /// <summary>A valve is open: once round the sky, screaming.</summary>
        IEnumerator Whistle(bool brings)
        {
            Hold(PitMood.Hot, false); Hold(PitMood.Open, true); Me.Act("whistle", 1.4f, true); Me.TurnRate = 400f; float a = Mathf.Atan2(Me.Pos.x - Home.x, Me.Pos.z - Home.z) * Mathf.Rad2Deg, side = Chance(.5f) ? 1f : -1f; for (float t = 0f; t < 3.8f; t += Dt) { a += side * 95f * Dt; var to = Spot(a, Orbit * (.75f + .3f * Mathf.Sin(t * 3.1f)), 3.2f + 2.2f * Mathf.Sin(t * 4.3f)); var d = to - Me.Pos; Me.Go(Vector3.ClampMagnitude(d * 3f, 13f)); Me.Face(Me.Pos + d); yield return null; } angle = a; Me.TurnRate = 46f; Me.Act("patch", 1f); yield return FlyTo(() => Spot(angle, Orbit, 2f), 1f, 1.4f, 1.3f); Hold(PitMood.Open, false);
            if (brings && Run.Alive < 6) for (int i = 0; i < 3; i++) Bring("pigeon", Me.Rig.Point("basket") - Vector3.up * .8f + Me.Rig.Root.right * (i - 1) * .9f, Me.Yaw, 7);
        }
        IEnumerator Down() { Hold(PitMood.Open, true); Me.Act("whistle", .7f, true); yield return FlyTo(() => Spot(angle, 5.5f, .15f), .5f, 3f, 1.1f, false); while (true) { Me.Go(Vector3.ClampMagnitude(Spot(angle, 5.5f, .15f) - Me.Pos, 1f)); yield return null; } }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { kind = base.Skin(shape, kind); int v = Part(shape, "valve", All); return v > 0 && (Bits & 1 << v) != 0 ? PitHitKind.Body : kind; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { int v = Part(shape, "valve", All); if (v > 0 && (Bits & 1 << v) == 0) return .5f; return Me.Is(PitMood.Open) ? .9f : pain == PitPain.Shot ? .28f : .6f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return amount; int open = OpenValves; if (open < All && !Doing("whistle"))
            {
                int v = Part(ShapeAt(at, .9f), "valve", All); if (v > 0 && (Bits & 1 << v) != 0) v = 0; if (v == 0 && (pain != PitPain.Shot || by >= 0 && by < Run.Bodies.Count && Fake(Run.Bodies[by]))) v = Closest(at, "valve", All, Bits, 4.5f); /* whoever hits his belly by hand means the valve beside it */
                if (v > 0) { sum[v] += amount; if (sum[v] >= Me.Most * (Eager ? .085f : ValveShare) * (open == All - 1 ? .6f : 1f)) /* the last one gives up sooner: nobody likes to shoot at a bar that stands still */ { Share(Bits | 1 << v); amount += Me.Most * Burst; Me.Rethink(OpenValves >= All ? null : Whistle(OpenValves % 2 == 1)); } }
            }
            float least = Me.Most * .05f * (All - OpenValves); return Mathf.Min(amount, Mathf.Max(0f, Me.Hp - least) + (OpenValves >= All ? 1f : 0f));
        }
        internal override void Frame(float dt)
        {
            Repeat(dt); if (Me.Dead) { wind = -1f; return; } Roll = Me.Is(PitMood.Open) ? Mathf.Sin(Me.Age * 9f) * 9f : Mathf.Lerp(Roll, 0f, dt * 3f); Lean = Mathf.Sin(Me.Age * .8f) * 3f + (Doing("ram") ? 7f : 0f); int whole = 0; for (int i = 1; i <= All; i++) if ((Bits & 1 << i) == 0) whole = whole == 0 || (int)(Me.Age * 6f) % All + 1 == i ? i : whole; if (whole > 0) Beacon(Me.Rig.Point("valve" + whole), .75f, dt * .7f);
            // The ram: a fat body a meter over the deck.
            if (Me.Is(PitMood.Hot) && Doing("ram") && Me.Vel.magnitude > 5f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (rammedBy & 1 << b.Index) != 0) continue; if (PitNav.Flat(b.Feet - Me.Pos).magnitude > Me.Radius * .85f || b.Head.y < Me.Pos.y || b.Feet.y > Me.Pos.y + Me.Tall * .8f) continue; rammedBy |= 1 << b.Index; b.Hurt(16f, Me.Middle, PitPain.Bash, PitNav.Flat(b.Feet - Me.Pos).normalized * 7f); } else if (!Doing("ram")) rammedBy = 0;
            if (Doing("ram") && Me.Vel.magnitude < 5f && !Run.Quiet && (lane -= dt) < 0f) { lane = .2f; var at = Run.OnFloor(new Vector3(Me.Pos.x, Deck + .5f, Me.Pos.z) + Me.Front * 2f); at.y = Deck; Fx.Lane(at, Me.Yaw, Me.Radius * 1.7f, 24f, .24f, SkyShots.Red); }
            if (wind < 0f) return; float was = wind; wind += dt; if (wind > 1.6f) { wind = -1f; return; } var mouth = Me.Rig.Point("mouth"); var way = (Me.Aim - mouth).normalized; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = b.Chest - mouth; if (d.magnitude > (High(b) ? 32f : 19f) || Vector3.Angle(way, d) > 24f || d.magnitude > wind * (High(b) ? 34f : 22f) || !Run.Floor.Clear(mouth + way * 1.5f, b.Chest)) continue; Shove(b, PitNav.Flat(way).normalized * (b is PitSelf ? 11f * dt : 6f * dt)); if ((windHit & 1 << b.Index) == 0) { windHit |= 1 << b.Index; b.Hurt(Eager ? 11f : 8f, mouth, PitPain.Bash, PitNav.Flat(way) * 3f); } }
            if (!Run.Quiet && (int)(wind * 24f) != (int)(was * 24f)) for (int i = 0; i < 2; i++) Fx.Burst(PitBit.Puff, mouth + way * .5f, 1, 15f, .5f, .9f, new Color(1f, 1f, 1f, .55f), 0f, way, .28f, 3f);
        }
        int rammedBy; float lane; /// <summary>Host: nobody got anywhere for a long time: the next valve gives up by itself.</summary>
        internal void Ease() { for (int i = 1; i <= All; i++) if ((Bits & 1 << i) == 0) { sum[i] = Me.Most; Me.Wound(1f, Me.Rig.Point("valve" + i), Vector3.zero, PitPain.Bash, -1, 0f); return; } Run.Kill(Me, -1, Vector3.zero); /* no valve left: out of air */ }
        void Draw(PitFx fx) { if (Me.Dead) return; if ((steam += Time.deltaTime) < .05f) return; steam = 0f; for (int i = 1; i <= All; i++) if ((Bits & 1 << i) != 0 && (Me.Is(PitMood.Open) || (++hiss) % 9 < 1)) fx.Burst(PitBit.Puff, Me.Rig.Point("valve" + i), 1, 5f, .4f, .6f, new Color(1f, .97f, .92f, .7f), -.5f, (Me.Rig.Point("valve" + i) - Me.Middle).normalized, .3f, 2f); }
    }

    /// <summary>A wall of sound that runs outward along the deck, chest high: walls stop it, whoever is a good step off the ground lets it pass below. And a spot of light that sweeps over the deck at one distance. Every machine runs its own and judges its own player.</summary>
    internal sealed class SkyWaves
    {
        const float Tall = 1.25f, Jump = .95f; struct Wave { public Vector3 At; public float Age, Speed, Most, Damage; public bool On, Up; public int Hit; } struct Spot { public Vector3 At; public float From, Way, Age, Far, Wide, Seconds, Damage; public bool On, Up; public int Hit; public string Eye; }
        readonly PitFoe me; readonly Wave[] waves = new Wave[4]; readonly Spot[] spots = new Spot[4]; internal SkyWaves(PitFoe me) { this.me = me; if (!me.Run.Quiet) me.Run.Fx.Extra += Draw; } internal void Gone() { if (!me.Run.Quiet) me.Run.Fx.Extra -= Draw; } internal void Clear() { for (int i = 0; i < waves.Length; i++) { waves[i].On = false; spots[i].On = false; } }
        internal void Boom(Vector3 at, float speed, float most, float damage, bool up = false) { int k = 0; for (int i = 0; i < waves.Length; i++) if (!waves[i].On) k = i; waves[k] = new Wave { On = true, At = at, Age = 0f, Speed = speed, Most = most, Damage = damage, Up = up }; }
        internal void Sweep(Vector3 at, float from, float way, float far, float wide, float seconds, float damage, string eye, bool up = false) { int k = 0; for (int i = 0; i < spots.Length; i++) if (!spots[i].On) k = i; spots[k] = new Spot { On = true, At = at, From = from, Way = way, Far = far, Wide = wide, Seconds = seconds, Damage = damage, Eye = eye, Up = up }; }
        Vector3 Place(ref Spot s) { return s.At + Quaternion.Euler(0, s.From + s.Way * Mathf.Clamp01(s.Age / s.Seconds), 0) * Vector3.forward * s.Far; }
        static float Need(PitBody b) { return b is PitPuppet ? .26f : Jump; }
        internal void Step(float dt)
        {
            var run = me.Run; for (int i = 0; i < waves.Length; i++)
            {
                if (!waves[i].On) continue; float before = waves[i].Age * waves[i].Speed; waves[i].Age += dt; float r = waves[i].Age * waves[i].Speed; if (r > waves[i].Most) { waves[i].On = false; continue; }
                foreach (var b in run.Bodies) { if (!b.Owned || !b.Standing || (waves[i].Hit & 1 << b.Index) != 0) continue; var d = PitNav.Flat(b.Feet - waves[i].At); if (d.magnitude > r + .15f || d.magnitude < before - .4f) continue; waves[i].Hit |= 1 << b.Index; float up = b.Feet.y - waves[i].At.y; if (waves[i].Up ? up > .9f || up < -1.5f : up > Need(b) || up < -1.5f || !run.Floor.Clear(waves[i].At + Vector3.up * .7f + d.normalized * Mathf.Min(5f, d.magnitude * .5f), b.Feet + Vector3.up * .7f)) { run.Dodged(b); continue; } b.Hurt(waves[i].Damage, waves[i].At, PitPain.Noise, d.normalized * 6f); }
            }
            for (int i = 0; i < spots.Length; i++)
            {
                if (!spots[i].On) continue; spots[i].Age += dt; if (spots[i].Age > spots[i].Seconds) { spots[i].On = false; continue; } var at = Place(ref spots[i]); var eye = me.Rig.Point(spots[i].Eye);
                foreach (var b in run.Bodies) { if (!b.Owned || !b.Standing || (spots[i].Hit & 1 << b.Index) != 0) continue; if (PitNav.Flat(b.Feet - at).magnitude > spots[i].Wide || Mathf.Abs(b.Feet.y - at.y) > (spots[i].Up ? 2.2f : 1.6f)) continue; if (!spots[i].Up && b.Feet.y - at.y > Need(b)) { if (b is PitPuppet) spots[i].Hit |= 1 << b.Index; continue; } if (!run.Floor.Clear(Vector3.MoveTowards(eye, b.Chest, 5.5f), b.Chest)) continue; spots[i].Hit |= 1 << b.Index; b.Hurt(spots[i].Damage, eye, PitPain.Fire, Vector3.zero); }
            }
        }
        /// <summary>For simulated players who fly: a ring or a light at their height that is nearly there.</summary>
        internal object Threat(PitBody b, out Vector3 away)
        {
            away = Vector3.up; for (int i = 0; i < waves.Length; i++) if (waves[i].On && waves[i].Up && (waves[i].Hit & 1 << b.Index) == 0) { float due = (PitNav.Flat(b.Feet - waves[i].At).magnitude - waves[i].Age * waves[i].Speed) / waves[i].Speed, up = b.Feet.y - waves[i].At.y; if (due < -.05f || due > 1.6f || up > 1.3f || up < -1.9f) continue; if (up < -.6f) away = Vector3.down; return "wave" + i; }
            for (int i = 0; i < spots.Length; i++) if (spots[i].On && spots[i].Up && (spots[i].Hit & 1 << b.Index) == 0) { var at = Place(ref spots[i]); if (PitNav.Flat(b.Feet - at).magnitude > spots[i].Wide + 5f || Mathf.Abs(b.Feet.y - at.y) > 2.7f) continue; if (b.Feet.y < at.y - .3f) away = Vector3.down; return "light" + i; } return null;
        }
        internal float Due(PitBody b) { float least = 99f; for (int i = 0; i < waves.Length; i++) if (waves[i].On && (waves[i].Hit & 1 << b.Index) == 0) { float due = (PitNav.Flat(b.Feet - waves[i].At).magnitude - waves[i].Age * waves[i].Speed) / waves[i].Speed; if (due > -.05f && due < least) least = due; } for (int i = 0; i < spots.Length; i++) if (spots[i].On && (spots[i].Hit & 1 << b.Index) == 0) { var at = Place(ref spots[i]); float gap = PitNav.Flat(b.Feet - at).magnitude - spots[i].Wide, speed = Mathf.Abs(spots[i].Way) * Mathf.Deg2Rad * spots[i].Far / spots[i].Seconds; if (Mathf.Abs(PitNav.Flat(b.Feet - spots[i].At).magnitude - spots[i].Far) < spots[i].Wide) least = Mathf.Min(least, gap / Mathf.Max(1f, speed)); } return least; }
        static readonly float[] Rims = { 0f, .84f };
        void Draw(PitFx fx)
        {
            if (me.Dead) return; for (int i = 0; i < waves.Length; i++)
            {
                if (!waves[i].On) continue; float r = Mathf.Max(1f, waves[i].Age * waves[i].Speed), fade = Mathf.Clamp01((waves[i].Most - r) / 3f); int n = 40; Vector3 prior = Vector3.zero; for (int k = 0; k <= n; k++) { float a = k * 2f * Mathf.PI / n; var p = waves[i].At + new Vector3(Mathf.Sin(a) * r, .03f, Mathf.Cos(a) * r); if (k > 0) { var up = Vector3.up * Tall * (.75f + .25f * Mathf.Abs(Mathf.Sin(k * 1.9f + waves[i].Age * 16f))); if (waves[i].Up) { /* at the height of a flyer: red between two yellow rims, the evening sky is pink */ var top = Vector3.up * 1.5f; fx.Fill(prior, prior + top, p + top, p, new Color(.95f, .08f, .16f, .78f * fade)); foreach (float e in Rims) fx.Fill(prior + top * e, prior + top * (e + .16f), p + top * (e + .16f), p + top * e, new Color(1f, .9f, .25f, .95f * fade)); } else { fx.Quad(prior, prior + up, p + up, p, PitBit.Band, new Color(1f, .3f, .75f, .62f * fade)); fx.Quad(prior + up * .9f, prior + up, p + up, p + up * .9f, PitBit.Streak, new Color(1f, .9f, 1f, .9f * fade)); } } prior = p; }
            }
            for (int i = 0; i < spots.Length; i++)
            {
                if (!spots[i].On) continue; var at = Place(ref spots[i]) + Vector3.up * .05f; var eye = me.Rig.Point(spots[i].Eye); var side = Vector3.Cross(at - eye, me.Run.Gaze * Vector3.forward).normalized; float w = spots[i].Wide, soon = Mathf.Clamp01(spots[i].Age * 4f); var ink = new Color(1f, .96f, .62f, .3f * soon); fx.Fill(eye - side * .5f, at - side * w, at + side * w, eye + side * .5f, ink); fx.Fill(eye - side * .3f, at - side * w * .55f, at + side * w * .55f, eye + side * .3f, ink); var hot = new Color(1f, .75f, .25f, .85f * soon); w *= 1.12f; fx.Quad(at + new Vector3(-w, 0, -w), at + new Vector3(-w, 0, w), at + new Vector3(w, 0, w), at + new Vector3(w, 0, -w), PitBit.Disc, hot); if (!spots[i].Up) continue; var mid = at + Vector3.up; float clear = PitHazards.Clear(me.Run, mid, spots[i].Wide) * soon; Vector3 x = me.Run.Gaze * Vector3.right * (spots[i].Wide * 1.15f), y = me.Run.Gaze * Vector3.up * (spots[i].Wide * 1.15f); fx.Quad(mid - x - y, mid - x + y, mid + x + y, mid + x - y, PitBit.Disc, new Color(1f, .12f, .2f, .3f * clear)); fx.Quad(mid - x - y, mid - x + y, mid + x + y, mid + x - y, PitBit.Ring, new Color(1f, .16f, .2f, clear)); x *= .8f; y *= .8f; fx.Quad(mid - x - y, mid - x + y, mid + x + y, mid + x - y, PitBit.Ring, new Color(1f, .92f, .3f, clear)); /* a round red light in the air */
            }
        }
    }

    /// <summary>THE HEADLINER: a festival stage that got up and walked away. Act one: he shines and booms, walls and wings answer. Act two: four fuse boxes on his shoulders and his back, get round him. Act three: he kneels; climb on the stage and beat the master fader down.</summary>
    internal sealed class Headliner : SkyBoss, IAirFoe
    {
        internal const float Two = .7f, Three = .3f; const int Fuses = 4, Smashes = 5; const float Damping = .6f, Rim = 26f, Tough = .45f; internal int Act_ = 1, Blown, Smashed, Out; readonly float[] sum = new float[Fuses + 1], hurt = new float[3]; int turn, tries; SkyWaves waves; BoxCollider board; float fader, nextSmash; int shownSmash; bool wide; internal bool Kneels { get { return Doing("kneels"); } } internal override float Shy { get { return 9f; } }
        /// <summary>Act one has one question (0.5.1): where do I hit him? His two spotlight eyes. The model has no shapes there, so they get a ball each, once per model.</summary>
        internal static void Eyes(PitModel m) { for (int n = 1; n <= 2; n++) { PitPoint p; if (!m.Points.TryGetValue("eye" + n, out p)) return; foreach (var h in m.Hits) if (h.Bone == p.Bone && h.Kind == PitHitKind.Weak) return; } var all = new List<PitHit>(m.Hits); for (int n = 1; n <= 2; n++) { var p = m.Points["eye" + n]; all.Add(new PitHit { Bone = p.Bone, Shape = 0, At = p.At, Size = Vector3.one * EyeWide, Kind = PitHitKind.Weak }); } m.Hits = all.ToArray(); }
        const float EyeWide = 1.35f, Eye = .5f; /* of what his first act costs, each */ float blink; int Lit { get { return Act_ == 1 ? 3 & ~Out : 3; } }
        internal bool Shines(int eye) { return blink <= 0f && (Lit & eye) != 0; }
        internal int Left { get { int n = Fuses; for (int i = 1; i <= Fuses; i++) if ((Blown & 1 << i) != 0) n--; return n; } }
        internal override void Setup()
        {
            Rooted = true; Fireproof = true; Stagger = 0f; Me.Heft = 99f; Me.TurnRate = 34f; Linger = 2.5f; GutsCount = 80; Guts = PitBit.Confetti; GutsInk = SkyShots.Yellow; waves = new SkyWaves(Me);
            On("stompl", "land", () => Stomp("footL")); On("stompr", "land", () => Stomp("footR")); On("bass", "fire", () => { waves.Boom(Run.OnFloor(Me.Pos + Vector3.up), 9.5f, Rim, Eager ? 12f : 8f); if (High(T)) waves.Boom(new Vector3(Me.Pos.x, T.Feet.y - .2f, Me.Pos.z), 12f, Rim + 14f, Eager ? 12f : 10f, true); if (!Run.Quiet) { Run.Shake(Me.Pos, 1.2f); Run.Sound.Play("headliner_boom", Me.Middle, 1f); } }); On("confetti", "fire", Shells); On("smash", "strike", () => { if (!Lofty(Me.Aim)) Run.Hazards.Blast(Me.Aim, 2.7f, .12f, 17f, 7f, SkyShots.Bass, PitPain.Bash, true); }); On("enter", "land", () => { if (!Run.Quiet) { Run.Shake(Run.Eye, 1.4f); Run.Hazards.Ring(Me.Pos, 12f, 10f, 0f, 0f, SkyShots.Yellow); } });
            var go = new GameObject("Headliner stage"); go.layer = 0; go.transform.SetParent(Run.Stage, false); board = go.AddComponent<BoxCollider>(); board.size = new Vector3(6f, .3f, 4.2f); board.enabled = false; if (!Run.Quiet) { columns = Columns; Fx.Extra += columns; }
        }
        internal override void Gone() { waves.Gone(); if (columns != null) Run.Fx.Extra -= columns; if (board != null) UnityEngine.Object.Destroy(board.gameObject); }
        internal override void News(int state) { int fresh = state & 31 & ~Blown, dark = state >> 10 & 3 & ~Out; Blown = state & 31; Act_ = Mathf.Max(1, state >> 5 & 3); Smashed = state >> 7 & 7; Out = state >> 10 & 3; if (dark != 0) { blink = 1.6f; waves.Clear(); } if (dark != 0 && !Run.Quiet) for (int n = 1; n <= 2; n++) if ((dark & n) != 0) { var at = Me.Rig.Point("eye" + n); Run.Boom(at, 2.2f, SkyShots.Light, "boom"); Run.Sound.Play("lamp_out", at, 1f); Fx.Sparks(at, Me.Front, 34, SkyShots.Yellow, 10f); } if (fresh == 0 || Run.Quiet) return; for (int i = 1; i <= Fuses; i++) if ((fresh & 1 << i) != 0) { var at = Me.Rig.Point("fuse" + i); Run.Boom(at, 2.4f, SkyShots.Yellow, "boom"); Fx.Sparks(at, Vector3.up, 30, SkyShots.Yellow, 9f); } } protected override int State { get { return Blown | Act_ << 5 | Smashed << 7 | Out << 10; } }
        /// <summary>Host: who fell in a later act goes on there.</summary>
        internal void Skip(int act, int blown) { Me.Hp = Me.Most * (act >= 3 ? Three : Two - (Two - Three) / Fuses * Bits(blown)); Share((act >= 3 ? 30 : blown & 30) | act << 5 | 3 << 10); } static int Bits(int v) { int n = 0; for (int i = 1; i <= Fuses; i++) if ((v & 1 << i) != 0) n++; return n; }
        /// <summary>Host: nobody got anywhere for a long time: a fuse blows by itself, the fader slips a notch.</summary>
        internal void Ease() { if (Act_ == 1) { for (int n = 1; n <= 2; n++) if ((Out & n) == 0) { Me.Wound(Me.Most, Me.Rig.Point("eye" + n), Vector3.zero, PitPain.Bash, -1, 0f); return; } return; } if (Act_ == 2) { for (int i = 1; i <= Fuses; i++) if ((Blown & 1 << i) == 0) { Me.Wound(Me.Most, Me.Rig.Point("fuse" + i), Vector3.zero, PitPain.Bash, -1, 0f); return; } } else if (Act_ == 3) { fader += 1f; Smashed = Mathf.Min(Smashes, Mathf.FloorToInt(fader + .001f)); Share(State); Me.Hp = Mathf.Min(Me.Hp, Me.Most * Three * (1f - Smashed / (float)Smashes) + 1f); if (Smashed >= Smashes) Run.Kill(Me, -1, Vector3.zero); } }
        void Set(int act) { if (Act_ == act) return; Act_ = act; Share(State); } Action<PitFx> columns;
        void Stomp(string foot) { var at = Run.OnFloor(Me.Rig.Point(foot) + Vector3.up); Run.Hazards.Blast(at, 3.4f, .02f, 16f, 7f, SkyShots.Sand, PitPain.Bash, false); Run.Hazards.Ring(at, 8.5f, 17f, 9f, 5f, SkyShots.Sand); if (!Run.Quiet) Run.Shake(at, 1.3f); }
        public object Threat(PitBody b, Vector3 going, out Vector3 away) { return waves.Threat(b, out away); }
        /// <summary>Since 0.5.0 (author: "capable of doing damage wherever you are, even flying around"): on the floor everything is as it was; whoever is up in the air or on a perch gets the bass ring at his own height, one of the two lights, his fist up there, and confetti shells that burst where he is going.</summary>
        float Base { get { return Run.OnFloor(new Vector3(Me.Pos.x, Me.Pos.y + 1f, Me.Pos.z)).y; } } bool Lofty(Vector3 feet) { return feet.y - Base > 2.4f; } /* also below the edge of the stage and far out, where the rings on the floor end (0.5.1) */ bool High(PitBody b) { return b != null && (Lofty(b.Feet) || b.Feet.y < Base - 1f || PitNav.Flat(b.Feet - Me.Pos).magnitude > 32f); }
        void Shells() { if (High(T)) { Airburst(T, "mouth", 1 + Run.Level.Ranged + (Act_ > 1 ? 1 : 0) + (Eager ? 1 : 0), 11f, Mathf.Min(Base + 1f, T.Feet.y + 1f), SkyShots.Yellow); return; } int n = 3 + Run.Level.Ranged + (Act_ > 1 ? 1 : 0); var from = Me.Rig.Point("mouth"); for (int i = 0; i < n; i++) { var at = Me.Aim + (i == 0 ? Vector3.zero : Quaternion.Euler(0, i * 137f + Me.ShotCount * 53f, 0) * Vector3.forward * (1.6f + .9f * i)); at = Run.OnFloor(at + Vector3.up * 1.5f) + Vector3.up * .15f; float speed = 9.5f + .5f * i; Run.Shots.Fire(SkyShots.Paper2, from, PitShots.Lob(from, at, speed, SkyShots.Paper2.Fall), Me, Me.Target); if (!Run.Quiet) { Fx.Warn(at, 1.6f, Mathf.Clamp(Vector3.Distance(from, at) / speed, .35f, 3f), SkyShots.Red); Fx.Confetti(from, 8, 6f); } } }
        internal override void Began(string clip)
        {
            Noise(clip); if (clip == "smash" && Lofty(Me.Aim)) Run.Hazards.Burst(Me.Aim, 3f, Mathf.Max(.55f, 1.12f * Run.Level.Tell), 15f, 8f, PitPain.Bash, SkyShots.Bass); late = 0f; if (clip != "sweep") return; if (Eager) late = 1.28f * Run.Level.Tell; var at = Run.OnFloor(Me.Pos + Vector3.up); var t = T; float far = t == null ? 13f : Mathf.Clamp(PitNav.Flat(t.Feet - Me.Pos).magnitude, 7f, 19f), yaw = t == null ? Me.Yaw : Mathf.Atan2(t.Feet.x - Me.Pos.x, t.Feet.z - Me.Pos.z) * Mathf.Rad2Deg, seconds = 3.2f * Run.Level.Tell;
            if ((Lit & 1) != 0) waves.Sweep(at, yaw - 62f, 124f, far, 1.7f, seconds, Eager ? 12f : 8f, "eye1"); if ((Lit & 2) == 0) return; if (High(t)) { far = Mathf.Clamp(PitNav.Flat(t.Feet - Me.Pos).magnitude, 5f, 40f); at.y = t.Feet.y + .4f; waves.Sweep(at, yaw + 70f, -140f, far, 2.4f, seconds, Eager ? 12f : 10f, "eye2", true); } else waves.Sweep(at, yaw + 78f, -124f, Mathf.Clamp(far + (far > 13f ? -4.2f : 4.2f), 7f, 19f), 1.7f, seconds, Eager ? 12f : 8f, "eye2");
        }
        protected override IEnumerator Enter() { yield return Do("enter"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .4f; yield break; } Me.TurnRate = Act_ != 2 ? 34f : Run.Players > 1 ? 17f : 13f; /* so that one player alone gets round to his back */ if (Act_ == 1 && Me.Share <= Two + .003f) { Set(2); yield return Do("hurt"); } if (Act_ == 2 && Left == 0) { Set(3); } if (Act_ == 3) { yield return Kneel(); yield break; }
            for (float t = 0f; t < 1.6f && T != null && Aside(T) > 25f; t += Dt) { if (!Doing("walk")) Me.Act("walk", .8f, true); Me.Face(T.Feet); yield return null; } Me.Rest(); int next = turn++ % 5; bool near = Far < 9.5f, up = High(T); if (up && next == 4) next = 2; /* no use stamping at somebody who flies */
            if (near && (!up || T.Feet.y - Base < 15f) && Chance(.6f)) yield return Smash(); else if (next == 0) yield return Beams(); else if (next == 1 || next == 3) { yield return Cast("bass", "fire", 1.25f, true, 0f, .4f, "mouth"); for (int i = 1; i < Act_; i++) yield return Cast("bass", "fire", .8f, true, 0f, .4f, "mouth"); } else if (next == 2) yield return Cast("confetti", "fire", 1.1f, true, 0f, .6f, "mouth", Ahead(9.5f, .4f)); else { yield return Cast("stompl", "land", 1.15f, true, 0f, .3f, "footL"); yield return Cast("stompr", "land", .95f, true, 0f, .5f, "footR"); }
            yield return Rest(Eager ? Rnd(.7f, 1.15f) : Rnd(1.3f, 1.9f) * (Act_ == 2 ? 1.15f : 1f)); if (Run.Players > 1) Me.Target = Run.Choose(Me);
        }
        IEnumerator Smash() { if (T == null) yield break; if (High(T)) { yield return Cast("smash", "strike", 1.05f, true, 0f, .5f, "fistR", T.Chest + Vector3.ClampMagnitude(T.Velocity, 9f) * .5f); yield break; } var at = Run.OnFloor(T.Feet + PitNav.Flat(T.Velocity) * .3f + Vector3.up); Warn(at); yield return Cast("smash", "strike", 1.05f, true, 0f, .5f, "fistR", at); }
        void Warn(Vector3 at) { if (!Run.Quiet) Fx.Warn(at, 2.7f, 1.1f * Run.Level.Tell, SkyShots.Red); }
        IEnumerator Beams() { Me.Say("_tell"); Run.Glint(Me, "eye1", false); float seconds = 3.2f * Run.Level.Tell; int c = Me.Model.Clip("sweep"); Me.Act("sweep", c < 0 ? 1f : Me.Model.Clips[c].Seconds / seconds, true, T.Chest); yield return Still(seconds); Me.Rest(); }
        float late; /* light and confetti together, on every machine: not on EASY */
        /// <summary>Out of breath: his stage is down where one can climb on it. Nobody comes: he gets up, throws two things and has to kneel again.</summary>
        IEnumerator Kneel()
        {
            yield return Do("kneel"); Hold(PitMood.Open, true); Me.Act("kneels", 1f, true); int had = Smashed; for (float t = 0f; t < 22f + 6f * tries && Smashed < Smashes; t += Dt) { if (Smashed > had) { had = Smashed; t = Mathf.Min(t, 14f); } yield return null; } Hold(PitMood.Open, false); if (Smashed >= Smashes) yield break; tries++; Me.Rest(); yield return Do("rise"); yield return Cast("confetti", "fire", 1.1f, true, 0f, .6f, "mouth", Ahead(9.5f, .4f)); yield return Cast("bass", "fire", 1.2f, true, 0f, .5f, "mouth");
        }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { kind = base.Skin(shape, kind); int f = Part(shape, "fuse", Fuses); if (f > 0) return Act_ != 2 || (Blown & 1 << f) != 0 ? PitHitKind.Body : kind; int e = Part(shape, "eye", 2); if (e > 0) return Act_ == 1 && (Out & e) == 0 ? kind : PitHitKind.Body; return !Run.Quiet && !IsFader(shape) && !Boarded ? PitHitKind.Armor : kind; /* sparks: not there */ }
        /// <summary>Somebody of this machine stands on his stage: a swing at the fader mostly meets the stage first, and counts all the same (Taken looks how near it was).</summary>
        bool Boarded { get { if (!Me.Is(PitMood.Open)) return false; var at = Me.Rig.Point("stage"); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Mathf.Abs(b.Feet.y - at.y) < 1.5f && PitNav.Flat(b.Feet - at).magnitude < 4f) return true; return false; } }
        bool IsFader(int shape) { return shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].WhenOpen; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (IsFader(shape)) return 1f; int f = Part(shape, "fuse", Fuses); if (Act_ == 2 && f > 0 && (Blown & 1 << f) == 0) return .5f; return Act_ == 1 && Part(shape, "eye", 2) > 0 ? .5f : .06f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return amount; var who = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; bool fake = who is PitPuppet;
            if (Act_ == 1)
            {
                if (Out == 3) return 0f; int e = Part(ShapeAt(at, 1.6f), "eye", 2); if (e > 0 && (Out & e) != 0) e = 0; if (e == 0 && fake) { e = (Out & 1) == 0 ? 1 : 2; amount *= Damping / .06f; } if (e == 0) return 0f; float part = Me.Most * (1f - Two) * Eye, each = part * Tough; amount = Mathf.Min(amount, each - hurt[e]); hurt[e] += amount; float cut = amount / Tough;
                if (hurt[e] >= each - .01f) { Share(State | e << 10); if (!Run.Quiet) Debug.Log("ONAIR EYE " + e + " out by " + (by < 0 ? "itself" : who + " " + pain)); cut = Mathf.Max(cut, Me.Hp - Me.Most * (Out == 3 ? Two : Two + (1f - Two) * Eye)); Me.Rethink(Do("hurt", .55f)); } return Mathf.Clamp(cut, 0f, Mathf.Max(0f, Me.Hp - Me.Most * Two));
            }
            if (Act_ == 2)
            {
                int f = Part(ShapeAt(at, 1f), "fuse", Fuses); if (f > 0 && (Blown & 1 << f) != 0) f = 0; if (f == 0 && fake) { f = Closest(at, "fuse", Fuses, Blown, 40f); amount *= 10f; } if (f == 0) return 0f; float part = Me.Most * (Two - Three) / Fuses, each = part * Tough; amount = Mathf.Min(amount, each - sum[f]); sum[f] += amount; float cut = amount / Tough; if (sum[f] >= each - .01f)
                {
                    Share(State | 1 << f); if (!Run.Quiet) Debug.Log("ONAIR FUSE " + f + " blown by " + (by < 0 ? "itself" : who + " " + pain)); cut = Mathf.Max(cut, Me.Hp - Me.Most * Three - part * Left); if (Left > 0) Me.Rethink(Do("hurt", .4f)); else Me.Rethink(null);
                }
                return Mathf.Clamp(cut, 0f, Mathf.Max(0f, Me.Hp - Me.Most * Three));
            }
            bool near = IsFader(ShapeAt(at, 1.6f)) || pain != PitPain.Shot && (at - Me.Rig.Point("fader")).magnitude < 1.9f; if (!Me.Is(PitMood.Open) || !near && !fake) return 0f; float step = Me.Most * Three / Smashes; if (fake && !near) { if (Run.Clock < nextSmash) return 0f; nextSmash = Run.Clock + 1.1f; amount = 150f; } fader += pain == PitPain.Shot ? Mathf.Min(1f / 3f, amount / 150f) : 1f; int n = Mathf.Min(Smashes, Mathf.FloorToInt(fader + .001f)); if (n <= Smashed) return 0f; int more = n - Smashed; Smashed = n; Share(State); return Smashed >= Smashes ? Me.Hp + 1f : step * more;
        }
        internal override void Frame(float dt)
        { if (late > 0f && (late -= dt) <= 0f && !Me.Dead && T != null) { Run.Glint(Me, "mouth", false); Me.Aim = Ahead(9.5f, .4f); Shells(); }
            blink = Mathf.Max(0f, blink - dt); Repeat(dt); waves.Step(dt); if (!wide) { wide = true; for (int i = 0; i < Fuses; i++) if (Me.ShapeCollider(i) is SphereCollider c) c.radius *= 1.35f; } /* easier to hit than they look */ if (Smashed > shownSmash) { shownSmash = Smashed; if (!Run.Quiet) { var at = Me.Rig.Point("fader"); Fx.Sparks(at, Me.Front + Vector3.up, 24, SkyShots.Yellow, 8f); Fx.Pop(PitBit.Star, at, .6f, 3.2f, .3f, SkyShots.Yellow); Run.Sound.Play("weak_ping", at, 1f); Run.Shake(at, .6f); } } if (Me.Dead) { waves.Clear(); if (board.enabled) board.enabled = false; return; } bool down = Kneels, sinks = Doing("kneel"); if (!down && board.enabled) board.enabled = false; if (down || sinks) Solid(down); else thrown = false;
            Me.Rig.Glow = blink > 0f ? .45f : Act_ == 1 ? 1.2f : 1f; if (Act_ == 1) { int n = (Out & 1) != 0 ? 2 : (Out & 2) != 0 ? 1 : (int)(Me.Age * 1.6f) % 2 + 1; if (blink <= 0f) Beacon(Me.Rig.Point("eye" + n), 1.5f, dt * .8f); } if (Act_ == 2) { int pick = 0; for (int i = 1; i <= Fuses; i++) if ((Blown & 1 << i) == 0 && (pick == 0 || (int)(Me.Age * 6f) % Fuses + 1 == i)) pick = i; if (pick > 0) { Beacon(Me.Rig.Point("fuse" + pick), 1.3f, dt * .7f); } } else if (down) Beacon(Me.Rig.Point("fader"), .9f, dt);
        }
        /// <summary>Red light stands on every fuse that is still whole, higher than his cap: from in front too one sees where they are and that one has to get round him.</summary>
        void Columns(PitFx fx)
        {
            if (!Me.Dead) Lamps(fx); if (Me.Dead || Act_ != 2) return; for (int i = 1; i <= Fuses; i++) if ((Blown & 1 << i) == 0) { var at = Me.Rig.Point("fuse" + i); var side = Vector3.Cross(Vector3.up, PitNav.Flat(at - Run.Eye).normalized) * .8f; float pulse = .75f + .25f * Mathf.Sin(Me.Age * 7f + i * 1.7f), high = 40f - (at.y - Me.Pos.y); for (int k = 0; k < 5; k++) { Vector3 a = at + Vector3.up * (high * k / 5f), b = at + Vector3.up * (high * (k + 1) / 5f); float w = 1f - k * .1f; float s = w * .3f, dim = pulse * (.88f - k * .13f); fx.Fill(a - side * w, b - side * (w - .1f), b + side * (w - .1f), a + side * w, Fade(new Color(1f, .1f, .2f), dim)); fx.Fill(a - side * s, b - side * s, b + side * s, a + side * s, Fade(new Color(1f, .85f, .75f), dim * .9f)); } }
        }
        /// <summary>His eyes: two lamps that shine at whoever looks at him, brighter than anything else on him; a dark hole with a little smoke where one went out.</summary>
        void Lamps(PitFx fx)
        {
            if (Act_ != 1) return; var r = Run.Gaze * Vector3.right; var u = Run.Gaze * Vector3.up; for (int n = 1; n <= 2; n++) { var eye = Me.Rig.Point("eye" + n); var at = eye + (Run.Eye - eye).normalized * .75f; if (Vector3.Dot(Run.Eye - eye, Me.Front) < 0f) continue; bool on = Shines(n); float w = on ? 1f + .07f * Mathf.Sin(Me.Age * 7f + n * 1.6f) : .95f; Bill(fx, at, r * w * (on ? 1.5f : 1f), u * w * (on ? 1.5f : 1f), PitBit.Disc, on ? Fade(SkyShots.Yellow, .28f) : new Color(.05f, .04f, .08f, .92f)); if (!on) { if ((Out & n) != 0 && (int)(Run.Clock * 5f) != (int)((Run.Clock - Time.deltaTime) * 5f)) fx.Burst(PitBit.Puff, eye, 1, 1.5f, .5f, 1.2f, new Color(.25f, .22f, .3f, .6f), -1f, Vector3.up, .2f, 2f); continue; } Bill(fx, at, r * w * .72f, u * w * .72f, PitBit.Disc, Fade(SkyShots.Light, .8f)); Bill(fx, at, r * w * 1.22f, u * w * 1.22f, PitBit.Ring, SkyShots.Red); }
        }
        static void Bill(PitFx fx, Vector3 at, Vector3 r, Vector3 u, PitBit cell, Color ink) { fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        /// <summary>On his knees he is a block with a stage on top: nobody walks in under him. Who stands there already slides out in front first.</summary>
        bool thrown; void Solid(bool shut)
        {
            var at = Me.Rig.Point("stage"); float floor = Run.OnFloor(Me.Pos + Vector3.up).y, high = Mathf.Max(.3f, at.y - floor); board.size = new Vector3(6f, high, 6.4f); board.transform.SetPositionAndRotation(new Vector3(at.x, floor + high * .5f, at.z) - Me.Front * 1.1f, Quaternion.Euler(0, Me.Yaw, 0)); if (Run.Quiet || board.enabled) return;
            bool free = true; foreach (var b in Run.Bodies) { if (!b.Owned || !(b is PitSelf) || b.Feet.y > at.y - .4f) continue; var p = board.transform.InverseTransformPoint(b.Feet); if (Mathf.Abs(p.x) > 3.5f || Mathf.Abs(p.z) > 3.7f) continue; free = false; var way = Mathf.Abs(p.x) > 2.2f ? board.transform.right * Mathf.Sign(p.x) : board.transform.forward; for (int k = 0; k < 4; k++) { var to = Quaternion.Euler(0, k * 90f, 0) * way; if (Run.Floor.Nav.Walkable(b.Feet + to * 5f, 1.2f) && Run.Floor.Nav.Walkable(b.Feet + to * 9f, 1.2f)) { way = to; break; } } /* never over the edge */ Shove(b, thrown ? way * 14f * Time.deltaTime : way * 9f + Vector3.up * 4f /* while he sinks: one push out, so that he never comes down on anybody */); } thrown = true; if (free && shut) board.enabled = true;
        }
        internal override float Due(PitBody b, out bool low) { low = true; return waves.Due(b); }
    }
}
#endif
