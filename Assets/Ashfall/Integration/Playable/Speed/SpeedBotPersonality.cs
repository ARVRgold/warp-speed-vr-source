#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    public enum SpeedBotArchetype
    {
        SkyAce = 0,
        Daredevil = 1,
        CoverSniper = 2,
        TimidMedic = 3,
        GroundRusher = 4,
        FlankStalker = 5,
        TacticalAnchor = 6,
    }

    public enum SpeedBotStance
    {
        Default = 0,
        SkyHunt = 1,
        CoverHold = 2,
        EvadeAndRegen = 3,
        VengeanceRush = 4,
        FlankSweep = 5,
        MedicUrgent = 6,
    }

    /// <summary>
    /// Trait-driven bot personality with dynamic, condition-reactive stance shifts + controlled randomness.
    /// Drives whether a bot flies aggressively, sticks to cover, ground-rushes, flanks, or prioritizes revives,
    /// and adapts its behavior in real time as health, altitude, kills, and squad state change.
    /// </summary>
    public sealed class SpeedBotPersonality
    {
        public SpeedBotArchetype Archetype { get; private set; }
        public SpeedBotStance Stance { get; private set; }

        // Core continuous personality traits (0..1)
        public float Aggression { get; private set; }
        public float AerialBias { get; private set; }
        public float CoverBias { get; private set; }
        public float RevivePriority { get; private set; }
        public float Courage { get; private set; }
        public float FlankBias { get; private set; }
        public float Volatility { get; private set; }

        // Preferred engagement distances & cadence
        public float PreferredMinRange { get; private set; }
        public float PreferredMaxRange { get; private set; }
        public int TrailPatternOverride { get; private set; }

        float nextShiftAt;
        float flankSign = 1f;
        int recentDamageEvents;
        float lastHitTime = -99f;

        public float FlankSign => flankSign;

        public static SpeedBotPersonality Create(int botIndex, int teamIndex, int seed)
        {
            var rng = new System.Random(seed ^ (botIndex * 7919) ^ (teamIndex * 104729));
            // Shuffle archetypes per team so each squad has varied playstyles rather than clones.
            int archCount = 7;
            int offset = ((teamIndex < 0 ? 0 : teamIndex) * 3 + Math.Abs(seed % archCount)) % archCount;
            var arch = (SpeedBotArchetype)((botIndex + offset) % archCount);
            return new SpeedBotPersonality(arch, rng, botIndex);
        }

        /// <summary>HYMN NOUGHT §4: a church bot type pins its archetype instead of the round-robin deal.</summary>
        public static SpeedBotPersonality CreatePinned(SpeedBotArchetype archetype, int botIndex, int seed)
        {
            return new SpeedBotPersonality(archetype, new System.Random(seed ^ (botIndex * 7919)), botIndex);
        }

        SpeedBotPersonality(SpeedBotArchetype arch, System.Random rng, int botIndex)
        {
            Archetype = arch;
            Stance = SpeedBotStance.Default;
            flankSign = rng.NextDouble() < 0.5 ? -1f : 1f;
            TrailPatternOverride = (botIndex + rng.Next(0, 8)) % 8;

            float J(float center, float spread = 0.14f) =>
                Mathf.Clamp01(center + ((float)rng.NextDouble() * 2f - 1f) * spread);

            switch (arch)
            {
                case SpeedBotArchetype.SkyAce:
                    Aggression = J(0.72f); AerialBias = J(0.90f, 0.08f); CoverBias = J(0.28f);
                    RevivePriority = J(0.45f); Courage = J(0.78f); FlankBias = J(0.58f); Volatility = J(0.55f);
                    PreferredMinRange = 14f; PreferredMaxRange = 36f;
                    break;
                case SpeedBotArchetype.Daredevil:
                    Aggression = J(0.90f, 0.08f); AerialBias = J(0.76f); CoverBias = J(0.16f);
                    RevivePriority = J(0.32f); Courage = J(0.92f, 0.06f); FlankBias = J(0.44f); Volatility = J(0.86f);
                    PreferredMinRange = 7f; PreferredMaxRange = 22f;
                    break;
                case SpeedBotArchetype.CoverSniper:
                    Aggression = J(0.40f); AerialBias = J(0.20f, 0.10f); CoverBias = J(0.88f, 0.08f);
                    RevivePriority = J(0.52f); Courage = J(0.46f); FlankBias = J(0.35f); Volatility = J(0.28f);
                    PreferredMinRange = 22f; PreferredMaxRange = 46f;
                    break;
                case SpeedBotArchetype.TimidMedic:
                    Aggression = J(0.28f); AerialBias = J(0.52f); CoverBias = J(0.76f);
                    RevivePriority = J(0.94f, 0.05f); Courage = J(0.26f, 0.10f); FlankBias = J(0.42f); Volatility = J(0.40f);
                    PreferredMinRange = 16f; PreferredMaxRange = 34f;
                    break;
                case SpeedBotArchetype.GroundRusher:
                    Aggression = J(0.86f, 0.08f); AerialBias = J(0.18f, 0.10f); CoverBias = J(0.30f);
                    RevivePriority = J(0.42f); Courage = J(0.84f); FlankBias = J(0.48f); Volatility = J(0.68f);
                    PreferredMinRange = 6f; PreferredMaxRange = 17f;
                    break;
                case SpeedBotArchetype.FlankStalker:
                    Aggression = J(0.68f); AerialBias = J(0.62f); CoverBias = J(0.56f);
                    RevivePriority = J(0.48f); Courage = J(0.64f); FlankBias = J(0.90f, 0.08f); Volatility = J(0.60f);
                    PreferredMinRange = 11f; PreferredMaxRange = 28f;
                    break;
                default: // TacticalAnchor
                    Aggression = J(0.56f); AerialBias = J(0.52f); CoverBias = J(0.64f);
                    RevivePriority = J(0.68f); Courage = J(0.62f); FlankBias = J(0.52f); Volatility = J(0.48f);
                    PreferredMinRange = 14f; PreferredMaxRange = 30f;
                    break;
            }
        }

        public void OnTookDamage(float now, float totalVitality)
        {
            recentDamageEvents++;
            lastHitTime = now;
            if (totalVitality < 85f) nextShiftAt = Mathf.Min(nextShiftAt, now + 0.25f);
        }

        public void OnScoredKill(float now)
        {
            recentDamageEvents = 0;
            nextShiftAt = Mathf.Min(nextShiftAt, now + 0.4f);
        }

        public void Evaluate(
            float now,
            float health,
            float shield,
            bool hasSight,
            bool enemyAirborne,
            bool allyDowned,
            float targetDeltaY,
            Func<float> nextRandom01)
        {
            if (now < nextShiftAt) return;
            float r = nextRandom01 != null ? nextRandom01() : 0.5f;
            float r2 = nextRandom01 != null ? nextRandom01() : 0.5f;
            nextShiftAt = now + Mathf.Lerp(2.4f, 4.8f, r2) * (1.15f - Volatility * 0.35f);

            float vitality = health + shield; // 0..200
            bool wounded = vitality < 85f || health < 55f;
            bool underRecentFire = (now - lastHitTime) < 3.5f;

            // 1. Downed ally -> high RevivePriority / TimidMedic shifts urgently to MedicUrgent
            if (allyDowned && (RevivePriority > 0.62f || r < RevivePriority * 0.85f))
            {
                Stance = SpeedBotStance.MedicUrgent;
                return;
            }

            // 2. Wounded or under heavy fire -> trait-weighted split between EvadeAndRegen, CoverHold, or VengeanceRush
            if (wounded)
            {
                float panicWeight = (1f - Courage) * 1.1f + CoverBias * 0.7f + (underRecentFire ? 0.35f : 0f);
                float berserkWeight = Volatility * Aggression * Courage * 0.95f;
                float roll = r * (panicWeight + berserkWeight + 0.25f);
                if (roll < panicWeight)
                {
                    Stance = (r2 < 0.62f) ? SpeedBotStance.EvadeAndRegen : SpeedBotStance.CoverHold;
                }
                else if (roll < panicWeight + berserkWeight)
                {
                    Stance = SpeedBotStance.VengeanceRush;
                }
                else
                {
                    Stance = SpeedBotStance.FlankSweep;
                    if (r2 < 0.45f) flankSign = -flankSign;
                }
                return;
            }

            // 3. Enemy airborne or holding high ground -> SkyAce/high-AerialBias launches to dogfight; CoverSniper holds cover
            if (hasSight && (enemyAirborne || targetDeltaY > 3.5f))
            {
                if (r < AerialBias * 0.95f + 0.12f)
                {
                    Stance = SpeedBotStance.SkyHunt;
                    return;
                }
                if (r < AerialBias + CoverBias * 0.75f)
                {
                    Stance = SpeedBotStance.CoverHold;
                    return;
                }
            }

            // 4. General dynamic selection weighted by personality traits + controlled randomness
            float wSky = AerialBias * (hasSight ? 1.1f : 0.95f);
            float wCover = CoverBias * (underRecentFire ? 1.25f : 0.85f);
            float wFlank = FlankBias * (hasSight ? 1.0f : 0.8f);
            float wRush = Aggression * Courage * (vitality > 130f ? 1.15f : 0.65f);
            float wDefault = 0.38f;
            float sum = wSky + wCover + wFlank + wRush + wDefault;
            float pick = r * sum;

            if (pick < wSky) Stance = SpeedBotStance.SkyHunt;
            else if ((pick -= wSky) < wCover) Stance = SpeedBotStance.CoverHold;
            else if ((pick -= wCover) < wFlank)
            {
                Stance = SpeedBotStance.FlankSweep;
                if (r2 < 0.35f) flankSign = -flankSign;
            }
            else if ((pick -= wFlank) < wRush) Stance = SpeedBotStance.VengeanceRush;
            else Stance = SpeedBotStance.Default;

            if (recentDamageEvents > 0 && !underRecentFire) recentDamageEvents = 0;
        }

        public bool WantsJetpackHabit()
        {
            if (Stance == SpeedBotStance.SkyHunt || Stance == SpeedBotStance.MedicUrgent) return true;
            if (Stance == SpeedBotStance.CoverHold) return AerialBias > 0.65f;
            return AerialBias >= 0.42f;
        }

        public int PreferredSprintTier()
        {
            if (Stance == SpeedBotStance.VengeanceRush || Stance == SpeedBotStance.MedicUrgent || Stance == SpeedBotStance.EvadeAndRegen) return 2;
            if (Stance == SpeedBotStance.CoverHold) return 0;
            return Aggression > 0.65f ? 2 : 1;
        }

        public float EffectiveMinRange()
        {
            switch (Stance)
            {
                case SpeedBotStance.VengeanceRush: return Mathf.Max(5f, PreferredMinRange * 0.55f);
                case SpeedBotStance.CoverHold:
                case SpeedBotStance.EvadeAndRegen: return Mathf.Min(42f, PreferredMinRange * 1.4f);
                case SpeedBotStance.SkyHunt: return 12f;
                default: return PreferredMinRange;
            }
        }

        public float EffectiveMaxRange()
        {
            switch (Stance)
            {
                case SpeedBotStance.VengeanceRush: return Mathf.Max(14f, PreferredMaxRange * 0.6f);
                case SpeedBotStance.CoverHold:
                case SpeedBotStance.EvadeAndRegen: return Mathf.Min(54f, PreferredMaxRange * 1.25f);
                case SpeedBotStance.SkyHunt: return 38f;
                default: return PreferredMaxRange;
            }
        }

        public float DesiredAltitudeBias()
        {
            if (Stance == SpeedBotStance.SkyHunt) return 8f + AerialBias * 10f;
            if (Stance == SpeedBotStance.FlankSweep && AerialBias > 0.5f) return 4f + AerialBias * 5f;
            return 0f;
        }

        public float PauseMultiplier()
        {
            if (Stance == SpeedBotStance.VengeanceRush) return 0.68f;
            if (Stance == SpeedBotStance.CoverHold || Stance == SpeedBotStance.EvadeAndRegen) return 1.25f;
            return Mathf.Lerp(1.22f, 0.78f, Aggression);
        }

        public float BurstMultiplier()
        {
            if (Stance == SpeedBotStance.VengeanceRush) return 1.35f;
            if (Stance == SpeedBotStance.CoverHold) return 0.85f;
            return Mathf.Lerp(0.85f, 1.25f, Aggression);
        }
    }
}
#endif
