using System;
using Ashfall.Core;

namespace Ashfall.Integration.Playable.BotMove
{
    // BOTMOVE: the bot locomotion core is Unity-free (it also runs in the offline map simulator and
    // the CPU suites), so it carries its own small vector type. Unity axes, metres, seconds, radians.
    public struct R26Vec
    {
        public float X, Y, Z;
        public R26Vec(float x, float y, float z) { X = x; Y = y; Z = z; }
        public static readonly R26Vec Zero = new R26Vec(0, 0, 0), Up = new R26Vec(0, 1, 0);
        public static R26Vec operator +(R26Vec a, R26Vec b) { return new R26Vec(a.X + b.X, a.Y + b.Y, a.Z + b.Z); }
        public static R26Vec operator -(R26Vec a, R26Vec b) { return new R26Vec(a.X - b.X, a.Y - b.Y, a.Z - b.Z); }
        public static R26Vec operator -(R26Vec a) { return new R26Vec(-a.X, -a.Y, -a.Z); }
        public static R26Vec operator *(R26Vec a, float k) { return new R26Vec(a.X * k, a.Y * k, a.Z * k); }
        public static R26Vec operator *(float k, R26Vec a) { return new R26Vec(a.X * k, a.Y * k, a.Z * k); }
        public static R26Vec operator /(R26Vec a, float k) { return new R26Vec(a.X / k, a.Y / k, a.Z / k); }
        public float Length { get { return (float)Math.Sqrt((double)X * X + (double)Y * Y + (double)Z * Z); } }
        public float SqrLength { get { return X * X + Y * Y + Z * Z; } }
        public float FlatLength { get { return (float)Math.Sqrt((double)X * X + (double)Z * Z); } }
        public R26Vec Flat { get { return new R26Vec(X, 0, Z); } }
        public bool IsFinite { get { return !(float.IsNaN(X) || float.IsInfinity(X) || float.IsNaN(Y) || float.IsInfinity(Y) || float.IsNaN(Z) || float.IsInfinity(Z)); } }
        public R26Vec Normalized { get { float l = Length; return l > 1e-6f ? this / l : Zero; } }
        public R26Vec WithY(float y) { return new R26Vec(X, y, Z); }
        public static float Dot(R26Vec a, R26Vec b) { return a.X * b.X + a.Y * b.Y + a.Z * b.Z; }
        public static R26Vec Cross(R26Vec a, R26Vec b) { return new R26Vec(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X); }
        public static float Distance(R26Vec a, R26Vec b) { return (a - b).Length; }
        public static R26Vec Lerp(R26Vec a, R26Vec b, float t) { return a + (b - a) * t; }
        public static R26Vec Limit(R26Vec a, float max) { float l = a.Length; return l > max && l > 0 ? a * (max / l) : a; }
        public static R26Vec Toward(R26Vec a, R26Vec b, float step) { R26Vec d = b - a; float l = d.Length; return l <= step || l < 1e-9f ? b : a + d * (step / l); }
        // Remove the component of a that points into a surface with this normal.
        public static R26Vec Slide(R26Vec a, R26Vec normal) { float into = Dot(a, normal); return into < 0 ? a - normal * into : a; }
        // Heading 0 looks along +Z; positive turns toward +X (Unity yaw).
        public static R26Vec FromYaw(float yaw) { return new R26Vec((float)Math.Sin(yaw), 0, (float)Math.Cos(yaw)); }
        public float Yaw { get { return (float)Math.Atan2(X, Z); } }
        public static R26Vec RotateYaw(R26Vec v, float yaw)
        { float s = (float)Math.Sin(yaw), c = (float)Math.Cos(yaw); return new R26Vec(v.X * c + v.Z * s, v.Y, v.Z * c - v.X * s); }
        public Float3 F { get { return new Float3(X, Y, Z); } }
        public static R26Vec From(Float3 f) { return new R26Vec(f.X, f.Y, f.Z); }
        public override string ToString() { return "(" + X.ToString("F2") + "," + Y.ToString("F2") + "," + Z.ToString("F2") + ")"; }
    }
    public static class R26BotMath
    {
        public const float Pi = 3.14159265f, Deg = Pi / 180f;
        public static float Clamp(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }
        public static float Clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
        public static float Lerp(float a, float b, float t) { return a + (b - a) * t; }
        public static float Approach(float a, float b, float step) { return a < b ? Math.Min(b, a + step) : Math.Max(b, a - step); }
        public static float WrapAngle(float a) { while (a > Pi) a -= 2 * Pi; while (a < -Pi) a += 2 * Pi; return a; }
        public static float AngleDelta(float from, float to) { return WrapAngle(to - from); }
        public static float Smooth(float t) { t = Clamp01(t); return t * t * (3 - 2 * t); }
    }
    // Deterministic per-bot randomness (xorshift), so a simulated run can be reproduced from its seed.
    public sealed class R26BotRandom
    {
        uint state;
        public R26BotRandom(int seed) { state = (uint)seed * 2654435761u + 0x9E3779B9u; if (state == 0) state = 1; }
        public uint NextUInt() { uint x = state; x ^= x << 13; x ^= x >> 17; x ^= x << 5; state = x; return x; }
        public float Value { get { return (NextUInt() & 0xFFFFFF) / 16777216f; } }
        public float Range(float lo, float hi) { return lo + (hi - lo) * Value; }
        public int Int(int count) { return count <= 0 ? 0 : (int)(NextUInt() % (uint)count); }
        public float Signed { get { return Value * 2 - 1; } }
    }

    public struct R26BotHit
    {
        public R26Vec Point, Normal;
        // Distance travelled along the query before contact.
        public float Distance;
    }
    // A map's jump pad: touching it launches along its normal at its speed (FlightMachine.Launch).
    public struct R26BotPad
    {
        public R26Vec Centre, Normal; public float Radius, Speed;
        // F2: SPEED jump launchers throw along a tilted direction (normal .92 + forward .34); zero means along the normal.
        public R26Vec Launch;
        public R26Vec LaunchDir { get { return Launch.SqrLength > .01f ? Launch : Normal; } }
        // LaunchPad.Contains: within the radius, from 0.28 m below the face to 0.75 m above it.
        public bool Contains(R26Vec point)
        { R26Vec d = point - Centre; float along = R26Vec.Dot(d, Normal); return along >= -.28f && along <= .75f && (d - Normal * along).SqrLength <= Radius * Radius; }
        // Where a launch tops out: the pad's flight runs gravity-free for the first 0.3 s, then rises under the
        // freefall ascent gravity (F2: was 16.2, the walking gravity; the body's freefall uses 9.8).
        public R26Vec Apex { get { R26Vec l = LaunchDir; float g = Ashfall.Modules.Flight.R26FreefallTuning.AscentGravity * Ashfall.Modules.Flight.R26FreefallTuning.Pull; float up = Speed * l.Y; float rise = up > 0 ? up * .3f + up * up / (2 * g) : 0, t = up > 0 ? .3f + up / g : 0; return Centre + new R26Vec(l.X * Speed * t, rise, l.Z * Speed * t); } }
    }
    // What a bot can ask of the map. All queries are against solid, static-enough geometry (the map and
    // player-built panels), hit both faces of thin surfaces, and never see the bot itself.
    public interface IR26BotWorld
    {
        bool Ray(R26Vec from, R26Vec to, out R26BotHit hit);
        // A sphere swept from one centre to another. Surfaces it already overlaps at the start are
        // ignored (as PhysX does), so callers keep a skin and sweep a slightly smaller sphere.
        bool Sphere(R26Vec from, R26Vec to, float radius, out R26BotHit hit);
        // An upright capsule (the spheres centred at `low` and `high` and everything between) swept by `delta`.
        bool Capsule(R26Vec low, R26Vec high, float radius, R26Vec delta, out R26BotHit hit);
        bool Touching(R26Vec centre, float radius);
        // Below this height a body has fallen out of the map.
        float FloorLimit { get; }
        // The map's horizontal extent (min x, min z, max x, max z); bots turn back at the edge.
        void Extent(out R26Vec min, out R26Vec max);
        // The map's jump pads (may be empty, never null). The array is the world's own; do not change it.
        R26BotPad[] Pads { get; }
    }
}
