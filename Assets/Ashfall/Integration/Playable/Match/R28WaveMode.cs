using System;

namespace Ashfall.Integration.Playable.Match
{
    /// <summary>
    /// Shared, Unity-free rules and formulas for the WAVES game mode.
    /// Humans fight on Team 0 against escalating waves of bots on Team 1.
    /// </summary>
    public static class R28WaveRules
    {
        /// <summary>Quest-safe active bot cap (matches R26BotRuntime.MaximumBots).</summary>
        public const int MaxWaveBots = 12;
        public const int InitialWaveBots = 3;
        public const int BotsPerWaveStep = 2;
        public const float BreatherSeconds = 8f;
        public const float AnnouncementSeconds = 3.5f;
        /// <summary>
        /// Shared team respawns per run. Solo = 1 active life + 2 respawns = 3 lives;
        /// LAN co-op with H humans = H + 2 total lives.
        /// </summary>
        public const int StartingRespawns = 2;
        public const float DifficultyPerWave = 0.06f;
        public const float MaxDifficultyBonus = 0.42f;
        public const int HumanTeam = 0;
        public const int BotTeam = 1;
        /// <summary>Fallback timeout (s) if a sparse map cannot place every bot of a wave.</summary>
        public const double PartialSpawnTimeoutSeconds = 5.0;

        public static int BotCountForWave(int wave, int maxBots = MaxWaveBots)
        {
            int cap = Math.Max(1, Math.Min(MaxWaveBots, maxBots));
            int raw = InitialWaveBots + Math.Max(0, wave - 1) * BotsPerWaveStep;
            return Math.Min(cap, raw);
        }

        public static float DifficultyBonusForWave(int wave)
        {
            return Math.Min(MaxDifficultyBonus, Math.Max(0, wave - 1) * DifficultyPerWave);
        }

        public static float BreatherDuration(float respawnDelay)
        {
            float safe = float.IsNaN(respawnDelay) || float.IsInfinity(respawnDelay) ? 0f : respawnDelay;
            return Math.Max(BreatherSeconds, safe);
        }

        public static int MaxLives(int humanCount)
        {
            return Math.Max(1, humanCount) + StartingRespawns;
        }

        public static int LivesRemaining(int humanCount, int totalHumanDeaths)
        {
            return Math.Max(0, MaxLives(humanCount) - Math.Max(0, totalHumanDeaths));
        }
    }

    public enum R28WaveEvent
    {
        None = 0,
        WaveStarted = 1,
        WaveCleared = 2,
    }

    /// <summary>
    /// Allocation-free wave progression state machine owned by the match host / offline runtime.
    /// </summary>
    public sealed class R28WaveTracker
    {
        public bool Active { get; private set; }
        public int Wave { get; private set; }
        public int ClearedWaves { get; private set; }
        public int MaxBots { get; private set; }
        public int TargetCount { get; private set; }
        public int SpawnedInWave { get; private set; }
        public int AliveInWave { get; private set; }
        public bool InBreather { get; private set; }
        public double WaveStartedAt { get; private set; }
        public double BreatherEndsAt { get; private set; }
        public double AnnouncementUntil { get; private set; }
        public int Revision { get; private set; }

        public int WaveReached { get { return Active ? Math.Max(1, Wave) : Math.Max(1, Wave); } }
        public float DifficultyBonus { get { return !Active ? 0f : BonusFor != null ? BonusFor(Wave) : R28WaveRules.DifficultyBonusForWave(Wave); } }

        /// <summary>ALL-NIGHTER: how many come in a wave, in all (null: the old 3, 5, 7 ...), and what they add to the difficulty.</summary>
        public Func<int, int> CountFor;
        public Func<int, float> BonusFor;
        /// <summary>The breather does not run out while this is set (a poster is still up).</summary>
        public bool Hold;
        /// <summary>Lets the next wave come after this many seconds.</summary>
        public void Release(double now, float seconds) { Hold = false; if (Active && InBreather) { BreatherEndsAt = now + Math.Max(0f, seconds); Revision++; } }
        int CountOf(int wave) { return CountFor != null ? Math.Max(1, CountFor(wave)) : R28WaveRules.BotCountForWave(wave, MaxBots); }

        public float BreatherRemaining(double now)
        {
            return Active && InBreather ? (float)Math.Max(0.0, BreatherEndsAt - now) : 0f;
        }

        public bool AnnouncementVisible(double now)
        {
            return Active && !InBreather && now < AnnouncementUntil;
        }

        public void Reset()
        {
            Active = false; CountFor = null; BonusFor = null; Hold = false;
            Wave = 0;
            ClearedWaves = 0;
            MaxBots = R28WaveRules.MaxWaveBots;
            TargetCount = 0;
            SpawnedInWave = 0;
            AliveInWave = 0;
            InBreather = false;
            WaveStartedAt = 0;
            BreatherEndsAt = 0;
            AnnouncementUntil = 0;
            Revision++;
        }

        public R28WaveEvent Begin(double now, int maxBots)
        {
            Active = true;
            MaxBots = Math.Max(1, Math.Min(R28WaveRules.MaxWaveBots, maxBots));
            Wave = 1;
            ClearedWaves = 0;
            TargetCount = R28WaveRules.BotCountForWave(Wave, MaxBots);
            SpawnedInWave = 0;
            AliveInWave = 0;
            InBreather = false;
            WaveStartedAt = now;
            BreatherEndsAt = 0;
            AnnouncementUntil = now + R28WaveRules.AnnouncementSeconds;
            Revision++;
            return R28WaveEvent.WaveStarted;
        }

        /// <summary>An ALL-NIGHTER starts in a breather, with a poster to pick before anybody shows up.</summary>
        public void BeginNight(double now, Func<int, int> count, Func<int, float> bonus)
        {
            Begin(now, R28WaveRules.MaxWaveBots);
            CountFor = count; BonusFor = bonus; Hold = true;
            Wave = 0; TargetCount = 0; InBreather = true; AnnouncementUntil = 0; BreatherEndsAt = now + 1.0;
        }

        public R28WaveEvent Step(double now, int spawnedInWave, int aliveInWave, float breatherSeconds)
        {
            if (!Active) return R28WaveEvent.None;

            if (InBreather)
            {
                if (SpawnedInWave != 0 || AliveInWave != 0)
                {
                    SpawnedInWave = 0;
                    AliveInWave = 0;
                    Revision++;
                }
                if (Hold || now < BreatherEndsAt) return R28WaveEvent.None;

                Wave++;
                TargetCount = CountOf(Wave);
                SpawnedInWave = 0;
                AliveInWave = 0;
                InBreather = false;
                WaveStartedAt = now;
                BreatherEndsAt = 0;
                AnnouncementUntil = now + R28WaveRules.AnnouncementSeconds;
                Revision++;
                return R28WaveEvent.WaveStarted;
            }

            if (spawnedInWave != SpawnedInWave || aliveInWave != AliveInWave)
            {
                SpawnedInWave = spawnedInWave;
                AliveInWave = aliveInWave;
                Revision++;
            }

            bool fullWaveSpawned = spawnedInWave >= TargetCount;
            bool partialTimedOut = CountFor == null && spawnedInWave > 0 && now - WaveStartedAt >= R28WaveRules.PartialSpawnTimeoutSeconds;
            if ((fullWaveSpawned || partialTimedOut) && aliveInWave == 0)
            {
                ClearedWaves = Wave;
                InBreather = true; Hold = CountFor != null;
                BreatherEndsAt = now + Math.Max(0.5, breatherSeconds);
                AnnouncementUntil = 0;
                Revision++;
                return R28WaveEvent.WaveCleared;
            }

            return R28WaveEvent.None;
        }
    }
}
