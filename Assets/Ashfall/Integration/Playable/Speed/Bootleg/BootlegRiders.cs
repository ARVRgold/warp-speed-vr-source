#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>BOOTLEG: a bot with the tape. It gets a hoverbike, runs, and paints the gold road everybody else comes after it on.</summary>
    public sealed class Courier : BikeRider
    {
        float dash, rest = 3f, done, side = 1f, boast = 10f, boasting; bool passed;
        internal override Color Ink { get { return SpeedBootleg.Gold; } }
        bool Mine { get { return SpeedBootleg.HeldBy("botmove/" + Index); } }
        internal static void Take(R26BotRuntime bots, int index)
        {
            var c = new Courier(); bots.Attach(index, c); Vector3 at = c.Feet, away = Flat(at - c.PlayerFeet); c.Mount(at, away.sqrMagnitude > 1f ? HeadingOf(away) : c.Yaw, "tec9"); c.PickGoal(70f, true);
        }
        internal override void Step(float dt)
        {
            var b = SpeedBootleg.Active; if (b == null || !Mine) { done += dt; Drive(dt, 16f); Sit(Vector3.zero); if (b == null || done > 1.4f) Runtime.Detach(Index); return; }
            bool friend = Friendly; float far = Far; dash -= dt; rest -= dt; boast -= dt;
            // Nobody close for a while: it stops to show off. No points in that, and time for you to come.
            if (boast <= 0f && !friend) { boast = Random.Range(9f, 14f) + 5f * Hard; if (far > 14f && !bike.Air) { boasting = Mathf.Lerp(3f, 2f, Hard); side = -side; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, .9f); } }
            if (boasting > 0f) { boasting -= dt; if (far < 9f) boasting = 0f; goal = bike.At + Way(bike.Heading + side * 120f) * 20f; wheelie = 1f; Drive(dt, 11f, 330f); Sit(Vector3.zero); if (Random.value < dt * 14f) Fx.Zap(bike.At, bike.At + Random.onUnitSphere * 1.6f, Ink, .16f, .03f); Ram(b, friend, far); return; }
            // With you on its tail it cuts away once in a while; a friend stays where you can cover it.
            if (!friend && dash <= 0f && rest <= 0f && far < 16f) { dash = 1.4f; rest = Mathf.Lerp(6f, 4f, Hard); side = -side; goal = bike.At + Way(bike.Heading + side * 62f) * 45f; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, .5f); } else PickGoal(friend ? 30f : 72f);
            float health = Runtime.ReadHealth(Index); Drive(dt, (dash > 0f ? 35f : Mathf.Lerp(26.5f, 30.5f, Hard)) - (health < 40f ? 3f : 0f)); Sit(friend || dash > 0f ? Vector3.zero : Fire(dt, 42f, 3, 3.4f, 4f));
            if (!passed && health > 0f && health < 38f && clock > 1.5f) { passed = true; if (b.Pass(Index)) return; }
            Ram(b, friend, far);
        }
        void Ram(SpeedBootleg b, bool friend, float far) { if (!b.InRoom && !friend && PlayerUp && far < (SpeedHeat.Warping ? 6f : 3f) && (PlayerVelocity.magnitude > 13f || (PlayerVelocity - Velocity).magnitude > 9f)) b.Steal(Index); }
    }

    /// <summary>
    /// BOOTLEG: comes after whoever has the tape. On the ground it drives; if you fly it jumps up onto your own gold road and comes
    /// down it behind you, faster than you are. Shoot it, turn, throw the tape or WARP away from it.
    /// </summary>
    public sealed class Chaser : BikeRider
    {
        const float Hit = 2.8f; float look, leap = -1f, leapFor, road = -1f, rest, done, rev; Vector3 from, over;
        internal override Color Ink { get { return SpeedBootleg.Foe; } }
        internal override bool Paints { get { return false; } }
        /// <summary>It is on the carrier's road right now.</summary>
        internal bool OnRoad { get { return road >= 0f; } }
        internal static void Take(R26BotRuntime bots, int index) { var c = new Chaser(); bots.Attach(index, c); Vector3 to = Flat(SpeedBootleg.Active.At - c.Feet); c.goal = SpeedBootleg.Active.At; c.Mount(c.Feet, to.sqrMagnitude > 1f ? HeadingOf(to) : c.Yaw, "tec9"); }

        internal override void Step(float dt)
        {
            var b = SpeedBootleg.Active; if (b == null) { Runtime.Detach(Index); return; }
            if (!b.FoeHolds(Index)) { Fall(); done += dt; goal = b.Loose ? b.At : bike.At + bike.Forward * 30f; Drive(dt, b.Loose ? 30f : 15f); Sit(Vector3.zero); if (done > (b.Loose ? 5f : 1.2f)) Runtime.Detach(Index); return; }
            done = 0f; rest -= dt; Vector3 prey = b.At, run = b.HolderVelocity; bool you = b.HumanHolds;
            if (leap >= 0f) Leap(dt); else if (road >= 0f) Road(dt, b, prey, run); else
            {
                goal = prey + Vector3.ClampMagnitude(run, 40f) * .7f; Drive(dt, Mathf.Lerp(31f, 36f, Hard));
                if ((look -= dt) <= 0f && rest <= 0f) { look = .35f; Vector3 off = prey - bike.At; if (off.y > 3.5f || Flat(off).magnitude > 26f) { int dot = b.TrailNear(bike.At, 62f, 24f); if (dot >= 0) Up(b, dot); } }
            }
            Sit(you && road >= 0f ? Fire(dt, 55f, 3, Mathf.Lerp(2.6f, 1.6f, Hard), Mathf.Lerp(3.6f, 2.2f, Hard)) : Vector3.zero);
            if (road >= 0f || leap >= 0f) { rev -= dt; if (rev <= 0f) { rev = 2.2f; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, Mathf.Clamp01(1.2f - Far / 60f)); } Fx.Glow(bike.At - bike.Forward, 2.2f, new Color(1f, .45f, .15f, .7f)); }
            if (rest <= 0f && (prey - bike.At - Vector3.up * .8f).magnitude < Hit) { rest = 4.5f; Vector3 way = bike.Velocity.sqrMagnitude > 1f ? bike.Velocity.normalized : bike.Forward; SpeedBootleg.Knocks++; b.Knock(Index, way); Fall(); }
        }
        void Up(SpeedBootleg b, int dot)
        {
            Vector3 p, way; if (!b.TrailAt(dot + .5f, out p, out way)) return; from = bike.At; over = p; road = dot + .5f; leap = 0f; leapFor = Mathf.Clamp(Vector3.Distance(from, over) / 42f, .45f, 1.5f); wheelie = 1f; Fx.Ring(from, Vector3.up, 3.5f, Ink, .35f); SpeedModifierBus.RaiseSfx("jump_pad", from, .7f);
        }
        void Leap(float dt)
        {
            leap += dt / leapFor; float t = Mathf.Clamp01(leap); Vector3 p = Vector3.Lerp(from, over, t) + Vector3.up * (4f * t * (1f - t) * (2.5f + Vector3.Distance(from, over) * .10f)); bike.Ride(p, dt); if (t >= 1f) leap = -1f;
        }
        void Road(float dt, SpeedBootleg b, Vector3 prey, Vector3 run)
        {
            float speed = Mathf.Clamp(run.magnitude + Mathf.Lerp(9f, 13f, Hard), 30f, 58f); if ((prey - bike.At).magnitude < 14f) speed = Mathf.Min(speed, run.magnitude + 8f);
            float left = speed * dt; Vector3 p, way, at = bike.At; bool there = false;
            for (int k = 0; k < 6 && left > 0f; k++) { if (!b.TrailAt(road, out p, out way)) { there = true; break; } Vector3 q; if (!b.TrailAt(road + .5f, out q, out way)) { there = true; break; } float l = Mathf.Max(.05f, Vector3.Distance(p, q)), take = Mathf.Min(left, l); road += .5f * take / l; left -= take; at = Vector3.Lerp(p, q, take / l); }
            if (!there) { bike.Ride(at, dt); return; }
            // The end of the road: the last meters through the air, or down again.
            Vector3 to = prey - Vector3.up * .8f - bike.At; if (to.magnitude < 11f) bike.Ride(bike.At + Vector3.ClampMagnitude(to, speed * dt), dt); else Fall();
        }
        void Fall() { if (road < 0f && leap < 0f) return; road = leap = -1f; look = 1.2f; bike.Hop(2f); }
    }
}
#endif
