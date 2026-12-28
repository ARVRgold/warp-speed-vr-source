#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>Somebody on a hoverbike. It drives, leans, jumps ledges and paints a road out of the back that you can ride.</summary>
    public abstract class BikeRider : BotPuppet
    {
        const float SeatEye = 1.24f;
        protected readonly BikeMotor bike = new BikeMotor(); SpeedProp art; protected float clock, stuck; float away; protected Vector3 goal; protected float wheelie; float goalAt = -9f; int rounds; float burst; protected bool Off { get; private set; }
        protected SpeedNightFx Fx { get { return SpeedNightFx.Need(Loop.Rig.Head.transform, Loop.transform); } }
        internal override bool Paints { get { return !Off && bike.Speed > 7f; } }
        internal override bool Spent { get { return Off; } }
        internal abstract Color Ink { get; } internal override Color RoadInk { get { return Ink; } } internal override Color RoadEdge { get { return new Color(.07f, .06f, .08f); } }
        internal float Pace { get { return bike.Speed; } }
        protected float Far { get { return Vector3.Distance(PlayerChest, Chest); } }

        /// <summary>Room for a bike here: open floor, not a corridor.</summary>
        internal static bool Fits(Vector3 at) { int open = 0; for (int i = 0; i < 6; i++) if (!Physics.SphereCast(at + Vector3.up * 1.2f, .5f, Way(i * 60f), out _, 9f, World, QueryTriggerInteraction.Ignore)) open++; return open >= 2 && !Physics.Raycast(at + Vector3.up * .3f, Vector3.up, 3.2f, World, QueryTriggerInteraction.Ignore); }

        /// <summary>On the bike, coming down out of the air.</summary>
        protected void Mount(Vector3 at, float heading, string gun)
        {
            Riding = true; bike.Map = Loop.Map; Runtime.PuppetGun(Index, gun); bike.Set(at + Vector3.up * 7f, heading); bike.Speed = 12f; bike.Hop(-1f); art = SpeedProps.Create("thief_bike", Loop.transform); Dress(art); wheelie = 1f; clock = 0f; Sit(Vector3.zero);
            SpeedModifierBus.RaiseSfx("boss_rev", at, .6f);
        }
        protected virtual void Dress(SpeedProp bikeArt) { bikeArt.Tint(Ink, Color.white); }

        /// <summary>Drives towards the goal. Gets itself out of corners and holes.</summary>
        protected void Drive(float dt, float speed, float turn = 170f)
        {
            clock += dt; wheelie = Mathf.MoveTowards(wheelie, 0f, dt * .8f); goal = MapYard.Keep(Loop.Map, goal); bike.Step(dt, bike.Steer(goal, clock), speed, turn, speed > bike.Speed ? 22f : 30f, 3.2f);
            stuck = bike.HitWall || bike.Speed < 4f && speed > 8f ? stuck + dt : Mathf.Max(0f, stuck - dt * 2f);
            if (stuck > .8f) { stuck = 0f; goalAt = -9f; if (!bike.Air) bike.Hop(9f); bike.Heading = Mathf.Repeat(bike.Heading + Random.Range(70f, 200f), 360f); }
            away = MapYard.Holds(Loop.Map, bike.At) ? 0f : away + dt; if (bike.Falling > 1.6f || away > 5f || Lost(bike.At)) { Vector3 at; if (!Place(MapYard.Keep(Loop.Map, PlayerFeet), 24f, 46f, Random.Range(0f, 360f), out at)) { RaycastHit hit; at = Floor(PlayerFeet, 2f, 80f, out hit) ? hit.point : PlayerFeet; } bike.Set(at + Vector3.up * 8f, HeadingOf(Flat(at - PlayerFeet))); bike.Hop(-1f); Fx.Ring(at, Vector3.up, 4f, Ink, .4f); goalAt = -9f; away = 0f; }
        }
        /// <summary>A far point it can see from here. like: the distance to you it should be at.</summary>
        protected void PickGoal(float like, bool force = false)
        {
            if (!force && clock - goalAt < 7f && Flat(goal - bike.At).magnitude > 9f) return; goalAt = clock; Vector3 me = bike.At, best = me + bike.Forward * 20f; float score = float.NegativeInfinity; var b = Loop.Map.Bounds;
            for (int i = 0; i < 14; i++)
            {
                float turn = bike.Heading + (i % 2 == 0 ? 1f : -1f) * i * 13f + Random.Range(-12f, 12f); Vector3 p = me + Way(turn) * Random.Range(26f, 82f); RaycastHit hit; if (!b.Contains(new Vector3(p.x, b.center.y, p.z)) || !MapYard.Holds(Loop.Map, p) || !Floor(p, 14f, 40f, out hit) || Loop.Map.IsBelowFallFailsafe(hit.point.y)) continue;
                Vector3 at = hit.point; float s = (Clear(me + Vector3.up, at + Vector3.up * 1.4f, .5f) ? 34f : 0f) - Mathf.Abs(at.y - me.y) * 1.1f - Mathf.Abs(Vector3.Distance(at, PlayerFeet) - like) * .4f - i * .9f + Random.Range(0f, 9f);
                Vector3 off = at - b.center; if (Mathf.Abs(off.x) > b.extents.x * .86f || Mathf.Abs(off.z) > b.extents.z * .86f) s -= 24f; if (s <= score) continue; score = s; best = at;
            }
            goal = best;
        }

        /// <summary>One hand on the bar, the other on the trigger. shoot: rounds in a burst; 0: holds fire.</summary>
        protected void Sit(Vector3 aim)
        {
            Quaternion pose = bike.Pose * Quaternion.Euler(-wheelie * 24f, 0f, 0f); art.Root.SetPositionAndRotation(bike.At, pose); art.Glow(Mathf.Clamp01(bike.Speed / 34f) * .7f + .15f, 0f, .2f + .2f * Mathf.Sin(clock * 21f));
            Feet = bike.At; Velocity = bike.Velocity; Yaw = bike.Heading; Crouch = 1.7088f - SeatEye; Grounded = !bike.Air; Diving = false; Quaternion local = Quaternion.Euler(0f, -Yaw, 0f) * pose; LeftHand = local * new Vector3(-.38f, .55f, .55f);
            if (aim.sqrMagnitude > .01f) { Aim = aim.normalized; RightHand = Quaternion.Euler(0f, -Yaw, 0f) * (Aim * .52f) + new Vector3(.18f, 1.02f, .04f); } else { Aim = Vector3.zero; RightHand = local * new Vector3(.38f, .55f, .55f); }
            Fx.Glow(bike.At - bike.Forward * .8f + Vector3.up * .1f, 1.1f, new Color(Ink.r, Ink.g, Ink.b, .55f));
        }
        /// <summary>Short bursts at you. Returns where it points right now (zero: at the road).</summary>
        protected Vector3 Fire(float dt, float reach, int shots, float rest, float spread)
        {
            burst -= dt; float far = Far; Vector3 aimed = PlayerChest + PlayerVelocity * (far / 90f) - Chest; if (rounds == 0) { if (burst > 0f || !PlayerUp || Hidden || far > reach || far < 4f || !Clear(Chest, PlayerChest)) return burst < .45f && burst > 0f && far < reach ? aimed : Vector3.zero; rounds = shots; burst = .28f; return aimed; }
            if (burst > 0f) return aimed; Runtime.PuppetShoot(Index, aimed.normalized, spread); rounds--; burst = rounds > 0 ? .12f : rest * Random.Range(.8f, 1.25f); return aimed;
        }

        /// <summary>Thrown off: the bike goes on without them.</summary>
        internal override void Fell()
        {
            if (Off) return; Off = true; Riding = false; Vector3 at = bike.At + Vector3.up * .8f; Fx.Star(at, 3.6f, Ink, .35f); Fx.Star(at, 1.8f, Color.white, .18f); for (int i = 0; i < 5; i++) Fx.Zap(at, at + Random.onUnitSphere * 3f, i % 2 == 0 ? Ink : Color.white, .35f, .04f); SpeedModifierBus.RaiseSfx("warp_smash", at, .7f);
            if (art != null && !art.Gone) { var wreck = art.Root.gameObject.AddComponent<BikeWreck>(); wreck.Prop = art; wreck.Speed = bike.Velocity * .8f + Vector3.up * 5f; art = null; }
        }
        internal override void Gone() { if (art != null && !art.Gone) art.Dispose(); art = null; Off = true; }
    }

    /// <summary>A hoverbike without a rider: it tumbles, sparks, lies there for a moment and is gone.</summary>
    sealed class BikeWreck : MonoBehaviour
    {
        internal SpeedProp Prop; internal Vector3 Speed; Vector3 spin; float age; bool still;
        void Start() { spin = new Vector3(Random.Range(200f, 420f), Random.Range(-160f, 160f), Random.Range(-260f, 260f)); }
        void Update()
        {
            float dt = Time.deltaTime; age += dt;
            if (!still)
            {
                Speed += Vector3.down * 20f * dt; RaycastHit hit; float step = Speed.magnitude * dt;
                if (step > .0001f && Physics.SphereCast(transform.position + Vector3.up * .3f, .35f, Speed.normalized, out hit, step + .1f, BotPuppet.World, QueryTriggerInteraction.Ignore)) { SpeedNightFx.Active?.Star(hit.point, 1.1f, new Color(1f, .8f, .3f), .2f); Speed = Vector3.Reflect(Speed, hit.normal) * .42f; spin *= .5f; if (Speed.magnitude < 2.4f && hit.normal.y > .5f) still = true; }
                else transform.position += Speed * dt; transform.rotation *= Quaternion.Euler(spin * dt);
            }
            if (Random.value < dt * 7f) SpeedNightFx.Active?.Zap(transform.position, transform.position + Random.onUnitSphere * 1.2f, new Color(1f, .8f, .3f), .15f, .025f);
            if (age > 3f) transform.localScale = Vector3.one * Mathf.Max(.01f, 1f - (age - 3f) * 2.5f); if (age > 3.4f) Prop.Dispose();
        }
    }

    /// <summary>
    /// RUNAWAYS: a thief who only wants to get away. Faster than you on foot and slower than you on their own road: get on it, let it
    /// carry you, and run into them.
    /// </summary>
    public sealed class Thief : BikeRider
    {
        internal const float Tough = 420f; internal static readonly List<Thief> Live = new List<Thief>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Live.Clear(); }
        static readonly Color[] Inks = { new Color(1f, .62f, .10f), new Color(.16f, .92f, .80f), new Color(1f, .24f, .62f) };
        internal int Number; float dash, rest = 2f, hurtAt = -9f, side = 1f;
        internal override Color Ink { get { return Inks[Number % Inks.Length]; } }

        internal static void Take(R26BotRuntime bots, int index)
        {
            var t = new Thief { Number = Live.Count }; bots.Attach(index, t); bots.PuppetHealth(index, Tough); Live.Add(t); Vector3 at; float turn = t.Loop.Rig.Head.transform.eulerAngles.y + (t.Number - 1) * 50f;
            // The first one starts in front of you and rides away: that road is your way in.
            if (!t.Place(t.PlayerFeet, t.Number == 0 ? 12f : 30f, t.Number == 0 ? 22f : 55f, turn, out at)) at = t.Feet; t.Mount(at, HeadingOf(Flat(at - t.PlayerFeet)), "tec9"); t.PickGoal(60f, true);
        }
        internal override float Filter(float amount, bool head, string killer) { hurtAt = clock; return Mathf.Min(amount, Tough * .5f); }

        internal override void Step(float dt)
        {
            float far = Far; dash -= dt; rest -= dt;
            // It feels you coming, once in a while, and cuts away.
            if (dash <= 0f && rest <= 0f && far < 17f) { dash = 1.5f; rest = Mathf.Lerp(6.5f, 4.2f, Hard); side = -side; goal = bike.At + Way(bike.Heading + side * 65f) * 45f; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, .5f); }
            else PickGoal(far > 95f ? 40f : 62f);
            int gone = 0; foreach (var t in Live) if (t.Off) gone++; float speed = far > 130f ? 11f : far > 85f ? 17f : dash > 0f ? Mathf.Lerp(31f, 36f, Hard) : Mathf.Lerp(24f, 28f, Hard) + gone * 1.5f; if (clock - hurtAt < .5f) speed -= 4f;
            // Tanks run low: after a minute and a half they get a little slower every second, so a long chase still ends.
            speed *= 1f - .24f * Mathf.Clamp01((clock - 90f) / 120f);
            Drive(dt, speed); Sit(dash > 0f ? Vector3.zero : Fire(dt, 46f, 3, Mathf.Lerp(4.5f, 3f, Hard), Mathf.Lerp(4.5f, 3f, Hard)));
            if (PlayerUp && far < (SpeedHeat.Warping ? 6f : 3.4f) && (PlayerVelocity.magnitude > 13f || (PlayerVelocity - Velocity).magnitude > 9f)) RunDown();
        }
        void RunDown()
        {
            Vector3 at = Chest; SpeedModifierBus.RaiseSfx("momentum_hit", at, 1f); Fx.Ring(at, Flat(PlayerVelocity).sqrMagnitude > 1f ? Flat(PlayerVelocity).normalized : Vector3.up, 5f, Ink, .4f); SpeedHeat.Earn(HeatEvent.SpeedKill);
            float speed = PlayerVelocity.magnitude; SpeedModifierBus.RaiseVelocityImpulse((Vector3.up * 2f - PlayerVelocity.normalized * .6f).normalized, Mathf.Clamp(speed * .4f, 9f, 18f)); Loop.Rig.TopUpSkyjackPack(.7f); Runtime.PuppetLose(Index, 9999f);
        }
        internal override void Gone() { Live.Remove(this); base.Gone(); }
        /// <summary>Riding right now (not thrown off).</summary>
        internal bool Up { get { return !Off; } }
        internal Vector3 At { get { return bike.At; } }
        internal void Slow() { dash = 0f; rest = 9f; }
    }

    /// <summary>A RIDER of the ALL-NIGHTER: circles you, shoots from the saddle, and every few seconds comes straight past you.</summary>
    public sealed class NightRider : BikeRider
    {
        const float Hit = 1.8f, Pain = 18f; float pass, wait, side = 1f; bool struck, passing; Vector3 beyond;
        static readonly Color[] Inks = { new Color(1f, .30f, .16f), new Color(.70f, .95f, .14f), new Color(.98f, .72f, .12f), new Color(.72f, .36f, 1f) };
        internal override Color Ink { get { return Inks[Mathf.Abs(Index) % Inks.Length]; } }
        internal static bool Take(R26BotRuntime bots, int index, Vector3 at, string gun)
        {
            if (!Fits(at)) return false; var r = new NightRider(); bots.Attach(index, r); r.wait = Random.Range(2.5f, 5f); r.side = Random.value < .5f ? -1f : 1f; r.Mount(at, HeadingOf(Flat(r.PlayerFeet - at)), gun); return true;
        }
        internal override void Step(float dt)
        {
            Vector3 you = PlayerFeet, off = Flat(bike.At - you); float far = off.magnitude; wait -= dt;
            if (!passing)
            {
                float want = 21f, turn = HeadingOf(off) + side * Mathf.Lerp(24f, 62f, Mathf.Clamp01(1f - Mathf.Abs(far - want) / 26f)); goal = you + Way(turn) * want; goal.y = bike.At.y; Drive(dt, far > 40f ? 30f : 19f + 4f * Hard);
                if (wait <= 0f && PlayerUp && !Hidden && far > 11f && far < 48f && Mathf.Abs(you.y - bike.At.y) < 9f && Clear(Chest, PlayerChest, .3f)) { passing = true; struck = false; pass = 0f; Vector3 d = Flat(you - bike.At).normalized, right = Vector3.Cross(Vector3.up, d); beyond = you + d * 24f + right * side * 1.1f; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, .8f); }
            }
            else
            {
                pass += dt; Vector3 d = Flat(PlayerFeet - bike.At); float ahead = Vector3.Dot(d, bike.Forward); goal = ahead > 5f ? PlayerFeet + PlayerVelocity * .12f + bike.Forward * 4f : beyond; goal.y = bike.At.y; Drive(dt, 27f + 6f * Hard, 95f);
                if (!struck && PlayerUp && Far < Hit) { struck = true; Strike(Pain, bike.At, bike.Forward * .8f + Vector3.up, 13f); SpeedModifierBus.RaiseSfx("momentum_hit", PlayerChest, .9f); }
                if (pass > 3f || pass > .7f && ahead < -8f) { passing = false; wait = Random.Range(3.5f, 6.5f) * Mathf.Lerp(1.1f, .7f, Hard); side = -side; }
            }
            Sit(passing ? Vector3.zero : Fire(dt, 42f, 5, Mathf.Lerp(2.4f, 1.3f, Hard), Mathf.Lerp(3.6f, 2f, Hard))); if (passing && pass < .8f) Fx.Glow(bike.At + bike.Forward * 1.2f + Vector3.up * .5f, 1.6f + 1.4f * pass, new Color(1f, .9f, .7f, .9f));
        }
    }
}
#endif
