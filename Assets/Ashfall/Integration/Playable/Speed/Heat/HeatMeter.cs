using System;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>One-time things that raise HEAT.</summary>
    public enum HeatEvent
    {
        Ring, GoldRing, RivalHit, HazardPass, Dodge, Kill, SpeedKill, Boost, Parry,
    }

    /// <summary>Things that raise HEAT for as long as they last.</summary>
    public enum HeatFlow { Groove, Slipstream, Road, Skim }

    /// <summary>
    /// HEAT and WARP (0.3.0 spec section 3): one meter from 0 to 100 that rises when you fly with nerve. Pure rules, no Unity:
    /// tools/speed-progression/test.sh runs it offline, and tools/speed-progression/heat_model.py holds the tuning model.
    /// </summary>
    public sealed class HeatMeter
    {
        public const float Full = 100f, StepSize = 25f, HoldSeconds = 3f, StandardWarpSeconds = 4f, DeathKeeps = .5f;
        public const float DamagePer100 = 18f, RaceHitCost = 10f;
        public const float FastSpeed = 30f, SlowSpeed = 12f, FastDrain = 1f, MidDrain = 1.5f, SlowDrain = 2f;
        /// <summary>A kill at this speed (m/s) or faster is a speed kill.</summary>
        public const float SpeedKillSpeed = 40f;

        public float Value { get; private set; }
        public float WarpLeft { get; private set; }
        /// <summary>Length of the running (or last) WARP, for bars and fades.</summary>
        public float WarpLength { get; private set; } = StandardWarpSeconds;
        public bool Warping { get { return WarpLeft > 0f; } }
        public bool Ready { get { return !Warping && Value >= Full; } }
        /// <summary>0 cold, 1 to 3 warm, 4 full or warping.</summary>
        public int Step { get { return Warping ? 4 : Math.Min(4, (int)(Value / StepSize)); } }
        /// <summary>What gloves, road and music show: the meter, or the WARP running out.</summary>
        public float Shown01 { get { return Warping ? Math.Max(0f, Math.Min(1f, WarpLeft / Math.Max(.01f, WarpLength))) : Value / Full; } }

        // Modifiers (glider, riffs, loud rules, the last minute of a match).
        public float GainScale = 1f, DrainScale = 1f, HitScale = 1f, WarpSeconds = StandardWarpSeconds, Floor;
        public bool NoDrain;
        // Rooms and corridors are played at walking and sliding speed: maps of that kind lower what counts as fast.
        public float FastAt = FastSpeed, SlowAt = SlowSpeed, SpeedKillAt = SpeedKillSpeed;
        public const float CloseFast = 9f, CloseSlow = 3f;
        /// <summary>Sets the speed limits for a map: speedKill 0 (or less) is the open sky.</summary>
        public void SetPace(float speedKill)
        {
            bool close = speedKill > 0f;
            FastAt = close ? CloseFast : FastSpeed; SlowAt = close ? CloseSlow : SlowSpeed; SpeedKillAt = close ? speedKill : SpeedKillSpeed;
        }

        public int Warps { get; private set; }
        public float Earned { get; private set; }
        float hold;

        public static float Points(HeatEvent what)
        {
            switch (what)
            {
                case HeatEvent.Ring: return 2f;
                case HeatEvent.GoldRing: return 10f;
                case HeatEvent.RivalHit: return 8f;
                case HeatEvent.HazardPass: return 7f;
                case HeatEvent.Dodge: return 5f;
                case HeatEvent.Kill: return 12f;
                case HeatEvent.SpeedKill: return 18f;
                case HeatEvent.Boost: return 5f;
                case HeatEvent.Parry: return 10f;
                default: return 0f;
            }
        }

        public static float PerSecond(HeatFlow what) { return what == HeatFlow.Road ? 5f : 3f; }

        /// <summary>Adds points; nothing is earned while a WARP burns. Returns what was added.</summary>
        public float Add(float points)
        {
            if (!(points > 0f) || float.IsInfinity(points) || Warping) return 0f;
            float before = Value;
            Value = Math.Min(Full, Value + points * Math.Max(0f, GainScale));
            Earned += Value - before;
            hold = HoldSeconds;
            return Value - before;
        }

        public float Add(HeatEvent what) { return Add(Points(what)); }
        public float Flow(HeatFlow what, float dt) { return dt > 0f ? Add(PerSecond(what) * dt) : 0f; }
        public float Damage(float dealt) { return Add(dealt * DamagePer100 / 100f); }

        /// <summary>A hit taken in a race. WARP shrugs it off.</summary>
        public void Hit(float cost = RaceHitCost)
        {
            if (Warping || !(cost > 0f)) return;
            Value = Math.Max(Math.Min(Value, Floor), Value - cost * Math.Max(0f, HitScale));
        }

        public void Die()
        {
            WarpLeft = 0f;
            Value = Math.Max(Floor, Value * DeathKeeps);
            hold = HoldSeconds;
        }

        public void Reset()
        {
            Value = Math.Min(Full, Math.Max(0f, Floor)); WarpLeft = 0f; hold = 0f; Warps = 0; Earned = 0f;
        }

        /// <summary>Sets the meter directly (cold open, tests, a restored life).</summary>
        public void Set(float value) { Value = Math.Max(0f, Math.Min(Full, value)); hold = HoldSeconds; }

        /// <summary>Spends a full meter. False when it is not full or a WARP already runs.</summary>
        public bool TryWarp(bool free = false)
        {
            if (Warping || !free && Value < Full) return false;
            Value = Math.Max(0f, Math.Min(Full, Floor));
            WarpLeft = WarpLength = Math.Max(.5f, WarpSeconds);
            Warps++;
            return true;
        }

        /// <summary>CHAIN REACTION: more time on a running WARP, never beyond three times its length.</summary>
        public void Extend(float seconds)
        {
            if (!Warping || !(seconds > 0f)) return;
            WarpLeft = Math.Min(WarpSeconds * 3f, WarpLeft + seconds);
            WarpLength = Math.Max(WarpLength, WarpLeft);
        }

        /// <summary>Advances the clock. Returns true on the frame a WARP runs out.</summary>
        public bool Tick(float dt, float speed)
        {
            if (!(dt > 0f)) return false;
            if (Warping)
            {
                WarpLeft = Math.Max(0f, WarpLeft - dt);
                if (WarpLeft > 0f) return false;
                hold = HoldSeconds;
                return true;
            }
            if (Value < Floor) Value = Math.Min(Full, Floor);
            // A full meter waits for you: the choice of when to spend it is the point.
            if (NoDrain || Value >= Full) return false;
            if (hold > 0f) { hold -= dt; return false; }
            float rate = speed >= FastAt ? FastDrain : speed >= SlowAt ? MidDrain : SlowDrain;
            Value = Math.Max(Math.Min(Value, Floor), Value - rate * Math.Max(0f, DrainScale) * dt);
            return false;
        }
    }
}
