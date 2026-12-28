using System;
using Ashfall.Modules.Flight;

namespace Ashfall.Integration.Playable.BotMove
{
    // F2 (SPEED fun pass): the SPEED boost systems as the Unity-free bot core sees them. The game binds the live
    // placement (SpeedBoostPads, SpeedSkyRoads); the offline simulator ports the placement and lays its own roads.
    public struct R26BotBoostPad { public R26Vec Centre, Forward, Right, Normal; }
    public struct R26BotRing { public R26Vec Centre, Normal; }

    // The map's floor boost pads and sky rings, with the player's tuning (SpeedBoostPads / SpeedBoostSystem
    // constants; the game copies them in at bind so they cannot drift).
    public sealed class R26BotBoostMap
    {
        public static readonly R26BotBoostMap Empty = new R26BotBoostMap();
        public R26BotBoostPad[] Pads = new R26BotBoostPad[0];
        public R26BotRing[] Rings = new R26BotRing[0];
        public float PadWidth = 3.2f, PadLength = 4.8f, PadImpulse = 19f, PadDuration = 3.5f, PadSpeedMult = 1.5f, PadThrust = 8f, PadMaxSpeed = 12f, PadDrag = .85f, PadCooldown = .8f;
        public float RingRadius = 2.8f, RingImpulse = 22f, RingDuration = 4f, RingSpeedMult = 1.55f, RingThrust = 12f, RingMaxSpeed = 18f, RingDrag = .45f, RingCooldown = 1.2f;
        public float SurgeSpeedMult = 1.68f, SurgeHold = 1.05f, MaxSpeedMult = 2.4f;
        // SpeedBoostPads.Step: the feet over the pad's footprint (with its margins), 0.6 m below to 2.4 m above it.
        public bool OnPad(int i, R26Vec feet)
        {
            R26BotBoostPad p = Pads[i]; R26Vec d = feet - p.Centre;
            if (Math.Abs(d.X) > 6 || Math.Abs(d.Z) > 6) return false;
            float lx = R26Vec.Dot(d, p.Right), lz = R26Vec.Dot(d, p.Forward), ly = R26Vec.Dot(d, p.Normal);
            return Math.Abs(lx) <= PadWidth * .5f + .45f && Math.Abs(lz) <= PadLength * .5f + .6f && ly >= -.6f && ly <= 2.4f;
        }
        // SpeedBoostPads.Passed: the body centre crossed the ring's plane within 1.15 radii of its centre.
        public bool Passed(int i, R26Vec previous, R26Vec current)
        {
            R26BotRing r = Rings[i]; if ((current - r.Centre).SqrLength > 3600) return false;
            float s0 = R26Vec.Dot(previous - r.Centre, r.Normal), s1 = R26Vec.Dot(current - r.Centre, r.Normal);
            if (s0 * s1 > 0 || Math.Abs(s0 - s1) < 1e-6f) return false;
            R26Vec p = previous + (current - previous) * (s0 / (s0 - s1)); float reach = RingRadius * 1.15f;
            return (p - r.Centre).SqrLength <= reach * reach;
        }
    }

    // A hardened sky-road deck: Point is on its top surface, Forward runs along the road.
    // Offset: where the feet are across the road, along Right from its centre line (metres).
    public struct R26BotDeck { public R26Vec Point, Forward, Right, Normal; public float HalfWidth, Offset; }
    // Sky roads (SpeedSkyRoads in the game). A road is never a wall: bots pass through it and stand on it only
    // when they come down onto its top, as the player's foot probe does (roads are on the foot-probe-only layer).
    public interface IR26BotRoads
    {
        // The standable deck whose top is from `below` under to `above` over the feet, at the feet's x,z.
        bool Deck(R26Vec feet, float above, float below, out R26BotDeck deck);
        // The nearest standable deck point within `range` of `from`, on a road that lines up with `dir` (|cos| >= minAlign).
        bool Nearest(R26Vec from, R26Vec dir, float range, float minAlign, out R26BotDeck deck);
    }

    // The player's glider (FlightMachine.FlyAirplane) for a bot: speed and path pitch traded against height
    // (specific energy), drag, the wing's stall arc, and the boosts' thrust, max-speed bonus and drag scale.
    public static class R26BotGlider
    {
        // FlightMachine's own constants (private there): keep in step.
        public const float EntrySpeed = 12f, StallSpeed = 10.5f, CruiseLiftSpeed = 13.5f, BaseMaxSpeed = 72f;
        public const float ParasiticDrag = .00032f, InducedDragCoeff = .055f, Deg = (float)(Math.PI / 180);
        public const float TrimPitch = -4.5f * Deg, RecoveryPitch = -18f * Deg;
        // Advances speed and path pitch (radians, +up) by dt toward targetPitch, in FlightMachine's 12.5 ms sub-steps.
        public static void Fly(ref float speed, ref float pitch, float targetPitch, float dt, float maxSpeed, float thrust, float dragScale)
        {
            const float g = R26FreefallTuning.Gravity;
            targetPitch = Clamp(targetPitch, -68f * Deg, 62f * Deg);
            int steps = (int)Math.Ceiling(dt / .0125f); if (steps < 1) steps = 1; float h = dt / steps;
            float parasitic = ParasiticDrag * dragScale;
            for (int i = 0; i < steps; i++)
            {
                float q = Clamp(speed / CruiseLiftSpeed, 0, 1.5f), lift = Math.Min(1, q * q), authority = Clamp(speed / 28f, 0, 1);
                float maxRate = (38f + 98f * authority) * Deg, cmd = targetPitch;
                if (speed < StallSpeed) { float stall = 1 - Clamp((speed - 5f) / (StallSpeed - 5f), 0, 1); cmd = targetPitch + (RecoveryPitch - targetPitch) * stall; }
                float delta = Clamp(cmd - pitch, -maxRate * h, maxRate * h);
                float drop = (1 - lift) * (g * (float)Math.Cos(pitch) / Math.Max(speed, 5.5f)) * h, before = pitch;
                pitch = Clamp(pitch + delta - drop, -72f * Deg, 65f * Deg);
                float pull = Math.Abs(pitch - before) / h, load = Math.Max(.15f, (float)Math.Cos(pitch) + pull * speed / g * .45f);
                float induced = InducedDragCoeff * dragScale * load * load / Math.Max(speed, 8.5f);
                // FlightMachine.CoastDrag: unpowered flight bleeds speed above CoastKnee, as the player's does.
                speed = Clamp(speed + (-g * (float)Math.Sin(pitch) - parasitic * speed * speed - induced + thrust - FlightMachine.CoastDrag(speed, thrust)) * h, 0, maxSpeed);
            }
        }
        // Height a glider at `speed` can still zoom up before it is down to `floor` m/s (drag ignored).
        public static float ZoomHeight(float speed, float floor) { return speed > floor ? (speed * speed - floor * floor) / (2 * R26FreefallTuning.Gravity) : 0; }
        static float Clamp(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }
    }
}
