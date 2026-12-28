using System;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>What a gl40 sweep touched between two points.</summary>
    public enum R27Gl40Contact { None, World, Body }
    /// <summary>Sweep the round's small sphere from <paramref name="from"/> to <paramref name="to"/>; distance along the
    /// segment and the surface normal of the nearest contact.</summary>
    public delegate R27Gl40Contact R27Gl40Sweep(Float3 from, Float3 to, out float distance, out Float3 normal);
    public enum R27Gl40Event { None, Bounce, Burst }

    /// <summary>
    /// Warp Speed 0.2.0 gl40 CALLIOPE round (campaign/speed/weapons/gl40). A heavy grenade at 32 m/s under real gravity.
    /// A direct hit on a player, bot, vehicle, practice target or campaign enemy bursts at once; the first world contact
    /// bounces it (40 % of its speed kept, a slight deterministic spin off the bounce plane, a dull clank); the second
    /// contact, or 1.0 s after the bounce, bursts it. Pure and deterministic (the deflection comes from the round id), so
    /// the LAN host (R24LanLobby.Gl40) and offline play (R23HandsWeapons.Gl40) step the same code at 50 Hz.
    /// Burst damage: Power at the centre, falling linearly to Power*EdgeFraction at Radius (110 -> 20 at 4 m for 1 star),
    /// through the shared explosion path (R23GrenadeBlast kind "gl40").
    /// </summary>
    public sealed class R27Gl40Round
    {
        public const string Kind = "gl40";
        public const float Speed = 32f, Gravity = 9.8f, Radius = 4f, BounceKeep = .4f, FuseAfterBounce = 1f, MaxAge = 10f;
        public const float CollisionRadius = .025f, Step = .02f, SpinDegrees = 9f, CentrePower = 110f, EdgePower = 20f;
        /// <summary>Edge damage as a share of the centre (20/110); higher stars scale both ends.</summary>
        public const float EdgeFraction = EdgePower / CentrePower;

        public readonly string Id;
        public Float3 Position, Velocity;
        public float Age, SinceBounce = -1;
        public bool Ended;
        /// <summary>Visual tumble, degrees per second about <see cref="SpinAxis"/> (presentation only).</summary>
        public float SpinRate { get; private set; }
        public Float3 SpinAxis { get; private set; }
        public bool Bounced { get { return SinceBounce >= 0; } }
        readonly uint seed;

        public R27Gl40Round(string id, Float3 origin, Float3 velocity)
        {
            Id = id ?? ""; Position = origin; Velocity = velocity; seed = Hash(Id);
            SpinAxis = new Float3(1, 0, 0); SpinRate = 180f + (seed % 240u);
        }

        /// <summary>Damage at <paramref name="distance"/> metres from the burst for a centre power.</summary>
        public static float DamageAt(float power, float distance)
        {
            if (power <= 0 || Single.IsNaN(distance) || distance < 0 || distance > Radius) return 0;
            return power * (1f - (1f - EdgeFraction) * distance / Radius);
        }

        /// <summary>Advance one step of at most <see cref="Step"/> seconds. Returns Bounce on the first world contact and
        /// Burst when the round ends (then <see cref="Position"/> is the burst centre).</summary>
        public R27Gl40Event Advance(float dt, R27Gl40Sweep sweep)
        {
            if (Ended || sweep == null || !(dt > 0)) return R27Gl40Event.None;
            dt = Math.Min(dt, Step); Age += dt; if (Bounced) SinceBounce += dt;
            var velocity = new Float3(Velocity.X, Velocity.Y - Gravity * dt, Velocity.Z);
            var next = new Float3(Position.X + velocity.X * dt, Position.Y + velocity.Y * dt, Position.Z + velocity.Z * dt);
            float distance; Float3 normal;
            var contact = sweep(Position, next, out distance, out normal);
            var result = R27Gl40Event.None;
            if (contact == R27Gl40Contact.None) { Position = next; Velocity = velocity; }
            else
            {
                var travel = Sub(next, Position); float length = Length(travel);
                var direction = length > 1e-6f ? Scale(travel, 1f / length) : new Float3(0, -1, 0);
                distance = Single.IsNaN(distance) ? 0 : Math.Max(0, Math.Min(length, distance));
                Position = Add(Position, Scale(direction, distance));
                if (contact == R27Gl40Contact.Body || Bounced) return Burst();
                if (!normal.IsFinite || Length(normal) < .5f) normal = Scale(direction, -1);
                normal = Scale(normal, 1f / Length(normal));
                if (Dot(normal, direction) > 0) normal = Scale(normal, -1);
                // Reflect, keep 40 %, then turn the bounce a few degrees about the surface normal (the spin).
                float into = Dot(velocity, normal);
                var reflected = Sub(velocity, Scale(normal, 2f * into));
                reflected = Rotate(Scale(reflected, BounceKeep), normal, SpinOffsetDegrees() * (float)(Math.PI / 180));
                Velocity = reflected; SinceBounce = 0;
                Position = Add(Position, Scale(normal, CollisionRadius + .01f));
                var axis = Cross(normal, reflected); float axisLength = Length(axis);
                if (axisLength > 1e-4f) SpinAxis = Scale(axis, 1f / axisLength);
                SpinRate = 360f + (seed >> 8) % 360u;
                result = R27Gl40Event.Bounce;
            }
            if (Bounced && SinceBounce >= FuseAfterBounce) return Burst();
            if (Age >= MaxAge) return Burst();
            return result;
        }

        R27Gl40Event Burst() { Ended = true; Velocity = new Float3(); return R27Gl40Event.Burst; }

        /// <summary>Deterministic deflection in [-SpinDegrees, SpinDegrees] from the round id.</summary>
        public float SpinOffsetDegrees() { return ((seed % 2001u) / 1000f - 1f) * SpinDegrees; }

        static uint Hash(string s) { unchecked { uint h = 2166136261; foreach (char c in s) { h ^= c; h *= 16777619; } return h; } }
        static Float3 Add(Float3 a, Float3 b) { return new Float3(a.X + b.X, a.Y + b.Y, a.Z + b.Z); }
        static Float3 Sub(Float3 a, Float3 b) { return new Float3(a.X - b.X, a.Y - b.Y, a.Z - b.Z); }
        static Float3 Scale(Float3 a, float s) { return new Float3(a.X * s, a.Y * s, a.Z * s); }
        static float Dot(Float3 a, Float3 b) { return a.X * b.X + a.Y * b.Y + a.Z * b.Z; }
        static float Length(Float3 a) { return (float)Math.Sqrt(Dot(a, a)); }
        static Float3 Cross(Float3 a, Float3 b) { return new Float3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X); }
        // Rodrigues rotation of v about the unit axis k.
        static Float3 Rotate(Float3 v, Float3 k, float radians)
        {
            float c = (float)Math.Cos(radians), s = (float)Math.Sin(radians);
            return Add(Add(Scale(v, c), Scale(Cross(k, v), s)), Scale(k, Dot(k, v) * (1 - c)));
        }
    }
}
