#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>MISTER BLISTER, the mascot of the mall: a smiling foot on roller skates. The question: how do you stop a foot? The answer: stand in front of a shop window, let him come, step aside. In the glass he sits down and his zip is open.</summary>
    internal sealed class MisterBlister : TourBrain
    {
        /// <summary>Host: he went into the wall here. Says how many cracks that window has now, 0: no window.</summary>
        internal static Func<Vector3, int> Crash; /// <summary>The place at a wall, moved before the window he is about to hit.</summary>
        internal static Func<Vector3, Vector3> Window; int turn, spot = -1, sense = 1; internal int Crashes; internal override float Shy { get { return 6f; } } internal override bool Worth { get { return true; } } PitFx.Mark lane;
        internal override void Setup()
        {
            Stagger = 0f; Me.Heft = 30f; Me.TurnRate = 220f; Fireproof = true; Guts = PitBit.Fluff; GutsInk = new Color(1f, .72f, .62f); GutsCount = 50; Contact = new PitBlow { Damage = 10f, Push = 8f, Radius = 1.35f, Stoppable = false, Sound = "thump" }; ContactEvery = 3.4f;
            On("do_bite", new PitBlow { Damage = 15f, Reach = 3.6f, Arc = 55f, Push = 6f, High = 3.4f }); On("do_stomp", "shock", () => { Run.Shake(Me.Pos, 1.2f); Run.Hazards.Ring(Me.Pos, 7f, 13f, 9f, 4f, new Color(1f, .6f, .5f)); if (PitNav.Flat(Me.Aim - Me.Pos).sqrMagnitude > 25f) Shoot(TourShots.Kick, null, Me.Aim, 3, 46f); if (!Run.Quiet) Run.Sound.Play("boom", Me.Pos, .8f); }); On("crash", "shock", () => { Run.Shake(Me.Pos, 1.5f); if (!Run.Quiet) { Run.Sound.Play("glass_crack", Me.Middle, 1f); Fx.Burst(PitBit.Star, Me.Middle + Me.Front * 1.4f, 16, 7f, .3f, .8f, new Color(.8f, 1f, 1f), 5f); } });
        }
        Vector3 Place(string mark, Vector3 or) { Vector3 at; float yaw; return Run.Floor.Mark(Me.Room, mark, out at, out yaw) ? at : or; }
        /// <summary>Where he ends when he goes on like this: two meters before the wall.</summary>
        Vector3 Wall(Vector3 at, Vector3 way) { const float gap = 2f; var b = Run.Floor.Rooms[Me.Room].Boxes[0]; float far = 60f; if (Mathf.Abs(way.x) > .001f) far = Mathf.Min(far, ((way.x > 0f ? b.max.x - gap : b.min.x + gap) - at.x) / way.x); if (Mathf.Abs(way.z) > .001f) far = Mathf.Min(far, ((way.z > 0f ? b.max.z - gap : b.min.z + gap) - at.z) / way.z); return at + way * Mathf.Max(0f, far); }
        /// <summary>Round the rink, from mark to mark, faster and faster.</summary>
        IEnumerator Skate(float seconds)
        {
            Loop("skate"); if (spot < 0) { float least = 1e9f; for (int i = 1; i <= 10; i++) { float d = (Place("orbit" + i, Me.Pos) - Me.Pos).sqrMagnitude; if (d < least) { least = d; spot = i; } } } float v = 3f; for (float t = 0f; t < seconds; t += Dt)
            {
                var to = Place("orbit" + spot, Me.Pos); if (PitNav.Flat(to - Me.Pos).magnitude < 2.2f) { spot = (spot - 1 + sense + 10) % 10 + 1; continue; } v = Mathf.MoveTowards(v, 7.5f, Dt * 5f); var way = Vector3.RotateTowards(Me.Front, PitNav.Flat(to - Me.Pos).normalized, 3.2f * Dt, 1f); Me.FaceNow(Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg); Me.Go(way * v); yield return null;
            } sense = Chance(.35f) ? -sense : sense;
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; float hurt = 1f - Me.Share; Hold(PitMood.Air, true); yield return Skate(Rnd(2f, 3.2f)); if (T == null) yield break;
            if (Far < 5f && hurt > .15f) { Me.Rest(); yield return Strike("bite"); } else if ((Run.Level.Tell > 1.2f ? turn % 3 == 0 : hurt > .3f || turn % 2 == 0) || !SeesT) { for (int i = 0; i < 2 && !SeesT; i++) yield return Skate(.7f); /* round until he sees you, or before the shop you hide in */ yield return Seek(4.5f, 10f, 4f, 7.5f); for (int i = 0; i < (Far > 6f && hurt > .4f && Run.Level.Tell < 1.2f ? 2 : 1) && T != null; i++) { Me.Rest(); yield return Tell("tell_stomp", false); yield return Do("do_stomp", 1f, Ahead(TourShots.Kick.Speed, i == 0 ? .8f : .35f)); } /* the ring for whoever is near, the pumpkins for whoever is not */ }
            for (int i = 0; i < (hurt > .6f ? 2 : 1) && T != null; i++)
            {
                yield return Tell("tell_charge", false); var way = PitNav.Flat(Ahead(13f, .25f) - Me.Pos).normalized; if (Window != null) { var aim = PitNav.Flat(Window(Wall(Me.Pos, way)) - Me.Pos); if (aim.magnitude > 2f) way = Vector3.RotateTowards(way, aim.normalized, .14f, 0f); /* a window near his way draws him, eight degrees at most: still in the lane he showed */ } Me.FaceNow(Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg); Me.Act("charge", 1f, true); Hold(PitMood.Hot, true); bool wall = false; float v = 7f; for (float t = 0f; t < 4.5f; t += Dt) { v = Mathf.MoveTowards(v, 14f, Dt * 14f); Me.FaceNow(Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg); Me.Go(way * v); yield return null; if (PitNav.Flat(Wall(Me.Pos, way) - Me.Pos).magnitude < v * Dt + .1f) { wall = true; break; } } Hold(PitMood.Hot, false); if (wall && Window != null) { var goal = Window(Me.Pos); for (float t = 0f; t < .16f; t += Dt) { Me.Go(PitNav.Flat(goal - Me.Pos) / Mathf.Max(.05f, .2f - t)); yield return null; } } Me.Go(Vector3.zero);
                int cracks = wall && Crash != null ? Crash(Me.Pos + way * 2f) : wall ? 1 : 0; spot = -1; if (cracks > 0) { Crashes++; yield return Do("crash"); yield return Lies("down", 4.6f); yield return Do("zipup"); yield return Do("getup"); yield break; } yield return Do("brake");
            }
        }
        internal override void Began(string clip) { if (clip == "tell_charge" && !Run.Quiet) { lane = Fx.Lane(Run.OnFloor(Me.Pos), Me.Yaw, 2.6f, 26f, 1.2f, new Color(1f, .3f, .2f, .8f)); } base.Began(clip); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool weak = WeakShape(shape); return Me.Is(PitMood.Open) ? weak ? 1.25f : .9f : weak ? .55f : .3f; }
        internal override void Frame(float dt) { if (lane != null && Doing("tell_charge") && T != null) { lane.At = Run.OnFloor(Me.Pos); lane.Yaw = Me.Yaw; } if (Me.Dead) return; Outside(Vector3.up, dt); if (Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("zip"), 1f, dt); }
        internal override void Fell(Vector3 push) { Linger = 2.4f; if (!Run.Quiet) { Fx.Confetti(Me.Middle, 60, 7f); Run.Sound.Play("fan_cheer", Me.Middle, 1f); } }
    }

    /// <summary>
    /// THE EARWORM. Act one: he hums in the middle, five loops of him stand behind; each has a plug in its ear. Then he dives, the crowd does the wave, and where the wave ends he comes up and strikes: step aside, he is stuck, both plugs of his head are open.
    /// Act two: he swallows what stands around and spits it; he coughs, and the hook swings in his throat. The chain guitar takes the loops off him.
    /// </summary>
    internal sealed class Earworm : TourBrain
    {
        internal static Action<int> Swallowed; /* host: the n-th thing is gone */ internal int Act_ = 1, Gulps, Strikes, Claps; internal bool Asleep; internal override bool Dozes { get { return Asleep; } } Vector3 home; float warned; internal override float Shy { get { return 6f; } } internal override bool Worth { get { return !Me.Is(PitMood.Hidden) && (Act_ == 2 || Me.Is(PitMood.Open)); } }
        internal override void Setup()
        {
            Stagger = 0f; Rooted = Fireproof = true; Me.Heft = 99f; Me.TurnRate = 70f; Guts = PitBit.Fluff; GutsInk = new Color(1f, .5f, .75f); GutsCount = 60; home = Me.Pos;
            On("rise", "shock", () => { Run.Shake(Me.Pos, 1.4f); if (!Run.Quiet) { Run.Sound.Play("worm_rise", Me.Pos, 1f); Fx.Dust(Run.OnFloor(Me.Pos), 2.4f, new Color(.5f, .7f, .35f, .9f)); } }); On("do_strike", "strike", () => { var at = Head(); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && PitNav.Flat(b.Feet - at).magnitude < 2.7f) b.Hurt(24f, at, PitPain.Bash, (PitNav.Flat(b.Feet - at).normalized + Vector3.up * .4f) * 6f); });
            On("do_strike", "shock", () => { var at = Head(); Run.Shake(at, 1.8f); Run.Hazards.Ring(at, 7f, 13f, 8f, 4f, new Color(.6f, 1f, .35f)); if (!Run.Quiet) { Run.Sound.Play("worm_strike", at, 1f); Fx.Dust(Run.OnFloor(at), 2.6f, new Color(.5f, .7f, .35f, .9f)); } }); On("do_spit", "fire", () => { int n = 3; Shoot(Gulps % 2 == 0 ? TourShots.Coffin : TourShots.Keg, "mouth", Me.Aim, n, Me.Share < .4f ? 26f : 36f); if (!Run.Quiet) Run.Sound.Play("shirtgun_fire", Me.Rig.Point("mouth"), 1f); }); On("roar", "shock", () => { Hands(Me.Aim); Run.Shake(Me.Pos, 1.2f); if (!Run.Quiet) Run.Sound.Play("worm_strike", Me.Middle, 1f); });
        }
        const float Air = 1.9f; /// <summary>REACH: he roars, and the stands throw their hands, one at you and two beside you. Where they land depends on the aim alone: the same on every machine.</summary>
        void Hands(Vector3 to)
        {
            Claps++; var room = Run.Floor.Rooms[Mathf.Clamp(Me.Room, 0, Run.Floor.Rooms.Count - 1)].Boxes[0]; float turn = Mathf.Repeat(to.x * 37f + to.z * 53f, 360f); int many = Run.Level.Tell > 1.2f ? 3 : 5; for (int i = 0; i < many; i++)
            {
                var at = to; if (i > 0) { at = to + Quaternion.Euler(0f, turn + i * (many == 3 ? 180f : 90f), 0f) * Vector3.forward * (many == 3 ? 2.7f : 3f); at.y = Run.OnFloor(at).y + .3f; } var way = Quaternion.Euler(0f, turn * 1.7f + i * 75f, 0f) * Vector3.forward; float far = 34f; if (Mathf.Abs(way.x) > .01f) far = Mathf.Min(far, ((way.x > 0f ? room.max.x : room.min.x) - at.x) / way.x); if (Mathf.Abs(way.z) > .01f) far = Mathf.Min(far, ((way.z > 0f ? room.max.z : room.min.z) - at.z) / way.z);
                var from = at + way * Mathf.Max(6f, far - .6f); from.y = Run.OnFloor(at).y + 8f; Run.Shots.Fire(TourShots.Hand, from, PitShots.Lob(from, at, Vector3.Distance(from, at) / Air, TourShots.Hand.Fall), Me, Me.Target).Power = Me.Might; if (!Run.Quiet) Fx.Warn(Run.OnFloor(at), 1.6f, Air, new Color(1f, .3f, .2f));
            } if (!Run.Quiet) Run.Sound.Play("crowd_roar", Me.Middle, .8f);
        }
        IEnumerator Big() { if (T == null) yield break; yield return Do("roar", 1f, T.Chest + PitNav.Flat(T.Velocity) * (1.1f * Run.Level.Lead)); }
        /// <summary>Where his head comes down: seven and a half meters before him.</summary>
        internal Vector3 Head() { return Run.OnFloor(Me.Pos + Me.Front * 7.5f * Me.Scale + Vector3.up * 1f); }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        IEnumerator Down() { yield return Do("sink"); Hold(PitMood.Hidden, true); Loop("hidden"); } IEnumerator Up(Vector3 at, Vector3 look) { Me.Pos = at; var d = PitNav.Flat(look - at); Me.FaceNow(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg); yield return null; Hold(PitMood.Hidden, false); yield return Do("rise"); }
        protected override IEnumerator Life()
        {
            if (Asleep || T == null) { Loop("hum"); yield return .4f; yield break; } if (Me.Is(PitMood.Hidden)) yield return Up(home, Goal); if (Act_ == 1) yield return First(); else yield return Second();
        }
        IEnumerator First() { Loop("hum"); float s = Rnd(3.4f, 4.6f); bool hands = true; for (float t = 0f; t < s && !Asleep; t += Dt) { if (T != null) Me.Face(T.Feet); if (hands && t > .8f) { hands = false; for (int i = 0; i < (Strikes > 0 && Run.Level.Tell < 1.2f ? 2 : 1); i++) { if (i > 0) yield return Rest(.7f); yield return Big(); } Loop("hum"); } yield return null; } Me.Rest(); yield return Wave(); }
        /// <summary>He dives; the arms go up all round the stands; where the wave ends he comes up. In time: one has the whole wave to leave.</summary>
        IEnumerator Wave()
        {
            yield return Down(); if (T == null) yield break; float wait = 2.9f * Mathf.Clamp(Run.Level.Tell, .9f, 1.5f); var d = PitNav.Flat(Goal - home); if (d.magnitude < 1f) d = Vector3.forward; Run.Script?.Tell("f7wave", Mathf.RoundToInt(wait * 100f), Mathf.RoundToInt(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg), Vector3.zero, ""); yield return Still(wait); if (T == null || Asleep) yield break; Strikes++;
            var from = PitNav.Flat(Goal - home).normalized; if (from == Vector3.zero) from = Vector3.forward; var at = Goal - from * 7.5f; if (PitNav.Flat(at - home).magnitude < 3f) at = home + from * 3f; at.y = home.y; yield return Up(at, Goal); yield return Tell("tell_strike", false, true, "mouth"); yield return Do("do_strike"); yield return Lies("stuck", 3.4f); yield return Down();
        }
        IEnumerator Second()
        {
            int n = Me.Share < .45f ? 2 : 1; for (int i = 0; i < n && T != null; i++)
            {
                yield return Tell("tell_swallow", false); Me.Act("swallow", 1f, true); yield return Still(1.9f); Gulps++; Swallowed?.Invoke(Gulps); yield return Do("gulp"); if (T == null) yield break; yield return Tell("tell_spit", false, true, "mouth"); yield return Do("do_spit", 1f, Ahead(12.5f, .55f)); yield return Rest(.7f);
            } Hold(PitMood.Open, true); yield return Do("cough"); Hold(PitMood.Open, false); Loop("hum"); yield return Rest(Rnd(.6f, 1.2f)); if (Me.Share < .4f || Run.Level.Tell < 1.2f || Chance(.4f)) { yield return Big(); if (Run.Level.Tell < 1.2f) { yield return Rest(.6f); yield return Big(); } } Me.Rest(); if (Gulps % 2 == 0 || Chance(.35f)) yield return Wave();
        }
        internal override void Began(string clip) { if (clip == "tell_strike" && !Run.Quiet) { Fx.Warn(Head(), 2.7f, 1.35f * Mathf.Max(1f, Run.Level.Tell), new Color(1f, .25f, .15f)); warned = Run.Clock; } base.Began(clip); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool open = Me.Is(PitMood.Open); return (open ? WeakShape(shape) ? 1.35f : .8f : WeakShape(shape) ? .6f : .28f) * (pain == PitPain.Bash ? 1.3f : 1f); }
        /// <summary>Host: act two ends with a last eighth that nobody can shoot off: that is what act three is for.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Asleep) return 0f; float least = Me.Most * (Act_ == 1 ? .5f : .1f); return Mathf.Clamp(Me.Hp - least, 0f, amount); }
        internal bool Spent { get { return Me.Hp <= Me.Most * (Act_ == 1 ? .505f : .105f); } } /// <summary>A loop of him was popped or cut off: that hurts all of him.</summary>
        internal void Loses(float share) { Me.Wound(Me.Most * share, Me.Middle, Vector3.zero, PitPain.Bash, -1, 0f); }
        internal override void Frame(float dt) { if (Me.Dead) return; if (!Me.Is(PitMood.Hidden)) Outside(Me.Front, dt); if (Me.Is(PitMood.Open) && !Asleep) { Beacon(Me.Rig.Point(Me.Id % 2 == 0 ? "plugL" : "plugR"), 1.3f, dt); } }
    }

    /// <summary>One loop of him. A plug in its ear: shoot it out. Later the chain guitar takes the whole loop off, and it walks away by itself.</summary>
    internal sealed class Earring : TourBrain
    {
        internal static Action<PitFoe> Popped; internal static bool Loose; /* act two: now they can come off */ internal bool Bare; float gone, walks; internal override float Shy { get { return 3f; } } internal override bool Worth { get { return !Bare || Loose; } } internal override bool Thing { get { return Bare && !Loose; } }
        internal override void Setup() { Drives = Rooted = Fireproof = true; Me.Flying = true; Stagger = 0f; Me.Heft = 99f; Guts = PitBit.Fluff; GutsInk = new Color(1f, .5f, .75f); GutsCount = 30; On("pop", "burst", () => { var at = Me.Rig.Point("plug"); if (!Run.Quiet) { Run.Sound.Play("fan_plug", at, 1f); Fx.Burst(PitBit.Drop, at, 3, 8f, .4f, 1.2f, TourShots.Ear, 7f); Fx.Pop(PitBit.Ring, at, .5f, 4f, .5f, TourShots.Ear); } }); }
        internal override void Drive(float dt) { }
        protected override IEnumerator Enter() { Hold(PitMood.Hidden, true); Loop("hidden"); yield return Still(.25f * (Me.Id % 5)); Hold(PitMood.Hidden, false); yield return Do("rise"); } protected override IEnumerator Life() { Loop(Bare ? "bare" : "wave"); yield return .5f; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return !Bare ? WeakShape(shape) ? 1f : .18f : pain == PitPain.Cut ? 1.5f : .4f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (Bare) return Loose ? amount : 0f; if (Me.Hp - amount > Me.Most * .55f) return amount; float left = Mathf.Max(0f, Me.Hp - Me.Most * .55f); Bare = true; Me.Rethink(Pop()); Popped?.Invoke(Me); return left;
        }
        IEnumerator Pop() { yield return Do("pop"); }
        internal override void Fell(Vector3 push) { Linger = 7f; Me.Rig.Play("cut", 1f, true); if (!Run.Quiet) Run.Sound.Play("board_rip", Me.Middle, 1f); }
        internal override void Frame(float dt)
        {
            if (Me.Dead) { if ((gone += dt) < 1.3f) return; if (Me.Rig.Action != "walkoff") { Me.Rig.Play("walkoff", 1f, true); var away = PitNav.Flat(Me.Pos - Run.Floor.Rooms[Mathf.Clamp(Me.Room, 0, Run.Floor.Rooms.Count - 1)].Middle); walks = Mathf.Atan2(away.x, away.z) * Mathf.Rad2Deg; } Me.Yaw = Mathf.MoveTowardsAngle(Me.Yaw, walks, dt * 120f); Me.Pos += Quaternion.Euler(0f, Me.Yaw, 0f) * Vector3.forward * (2.4f * dt); return; }
            if (!Me.Is(PitMood.Hidden)) Outside(Me.Rig.Root.right, dt); if (!Bare) Beacon(Me.Rig.Point("plug"), 1f, dt); else if (Loose) Beacon(Me.Rig.Point("saw"), 1.1f, dt, new Color(1f, .82f, .25f));
        }
    }
}
#endif
