#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    public sealed partial class R26BotRuntime
    {
        sealed partial class Bot
        {
            public int WaveNumber;
        }

        readonly R28WaveTracker waveTracker = new R28WaveTracker();
        long waveBoundEpoch = -1;
        int waveBoundRound = -1;
        int configuredWaveScoreCount = -1;
        static int[][] waveTeamArrays;

        public bool WaveActive { get { return waveTracker.Active; } }
        public int CurrentWave { get { return waveTracker.Wave; } }
        public int WavesCleared { get { return waveTracker.ClearedWaves; } }
        public int WaveTargetCount { get { return waveTracker.TargetCount; } }
        public int WaveSpawnedCount { get { return waveTracker.SpawnedInWave; } }
        public int WaveAliveCount { get { return night != null ? NightLeft : waveTracker.AliveInWave; } }
        public bool WaveInBreather { get { return waveTracker.InBreather; } }
        public int WaveRevision { get { return waveTracker.Revision; } }
        public float WaveDifficultyBonus { get { return IsWaveMatch ? waveTracker.DifficultyBonus : 0f; } }

        public float WaveBreatherRemaining
        {
            get
            {
                if (!waveTracker.Active || !waveTracker.InBreather) return 0f;
                return waveTracker.BreatherRemaining(WaveClockNow());
            }
        }

        public bool WaveAnnouncementVisible
        {
            get
            {
                if (!waveTracker.Active || waveTracker.InBreather) return false;
                return waveTracker.AnnouncementVisible(WaveClockNow());
            }
        }

        bool IsWaveMatch
        {
            get
            {
                if (onlineHost)
                {
                    var l = ActiveHostLobby;
                    return l != null && l.SelectedMap != null && l.SelectedMap.Active && !l.SelectedMap.Cancelled &&
                        l.SelectedMap.Rules != null && l.SelectedMap.Rules.Mode == "waves" && !l.SelectedMap.Results;
                }
                return loop != null && loop.ActualMatchRules != null && loop.ActualMatchRules.Mode == "waves" && loop.MatchActive;
            }
        }

        double WaveClockNow()
        {
            if (onlineHost)
            {
                var l = ActiveHostLobby;
                return l != null ? l.RoundElapsed : 0.0;
            }
            return loop != null ? loop.MatchClock : 0.0;
        }

        static int[] CachedWaveTeams(int count)
        {
            if (waveTeamArrays == null)
            {
                waveTeamArrays = new int[MaximumBots + 1][];
                for (int n = 0; n <= MaximumBots; n++)
                {
                    var arr = new int[n];
                    for (int i = 0; i < n; i++) arr[i] = R28WaveRules.BotTeam;
                    waveTeamArrays[n] = arr;
                }
            }
            return waveTeamArrays[Mathf.Clamp(count, 0, MaximumBots)];
        }

        void ResetWaveRuntime()
        {
            waveTracker.Reset(); night = null; nightWave = default; nightDealt = 0;
            waveBoundEpoch = -1;
            waveBoundRound = -1;
            configuredWaveScoreCount = -1;
        }

        int PrepareWaveTick(R24LanLobby lobby, long targetEpoch, int targetRound)
        {
            bool hosting = lobby != null && lobby.State == R24LanLobbyState.Hosting;
            int maxPool = hosting ? Mathf.Clamp(lobby.HostBotCount, 1, MaximumBots) : MaximumBots;
            // The bots may be a frame ahead of the evening: once it is there, it counts.
            if (!waveTracker.Active || waveBoundEpoch != targetEpoch || waveBoundRound != targetRound || hosting && night == null && Speed.AllNighter.SpeedNight.Active != null)
            {
                waveBoundEpoch = targetEpoch;
                waveBoundRound = targetRound;
                configuredWaveScoreCount = -1;
                for (int i = 0; i < bots.Count; i++) bots[i].WaveNumber = 0;
                double now = hosting ? lobby.RoundElapsed : loop.MatchClock;
                BindNight(hosting);
                if (night != null) { waveTracker.BeginNight(now, n => night.Wave(n).Total, night.Difficulty); if (hosting) TellNight(lobby); return waveTracker.TargetCount; }
                waveTracker.Begin(now, maxPool);
                if (hosting)
                {
                    lobby.HostWaveReached = waveTracker.WaveReached;
                    lobby.HostWavesCleared = waveTracker.ClearedWaves;
                }
                loop?.NotifyWaveStarted(waveTracker.Wave, waveTracker.TargetCount);
            }
            return waveTracker.TargetCount;
        }

        void SyncOfflineWaveScores()
        {
            if (loop == null || !loop.MatchActive || loop.OfflineScores == null) return;
            int count = night != null ? NightPool : waveTracker.TargetCount;
            if (configuredWaveScoreCount == count) return;
            configuredWaveScoreCount = count;
            loop.OfflineScores.ConfigureBots(CachedWaveTeams(count), loop.MatchClock);
        }

        void StepWaveLifecycle(R24LanLobby lobby, float now)
        {
            if (!waveTracker.Active) return;
            bool hosting = lobby != null && lobby.State == R24LanLobbyState.Hosting;
            var rules = hosting ? lobby.SelectedMap.Rules : loop.ActualMatchRules;
            if (rules == null || rules.Mode != "waves") return;
            if (night != null) { StepNight(hosting ? lobby : null); return; }

            int wave = waveTracker.Wave;
            int target = waveTracker.TargetCount;

            if (!waveTracker.InBreather)
            {
                // 1) Redeploy already-pooled bots from previous waves (one per frame to avoid Quest spikes).
                int limit = Mathf.Min(bots.Count, target);
                for (int i = 0; i < limit; i++)
                {
                    Bot bot = bots[i];
                    if (bot.WaveNumber >= wave) continue;
                    if (RedeployWaveBot(lobby, bot, wave))
                        break;
                }

                // 2) Grow the pool if this wave needs more bots than have been instantiated yet.
                if (bots.Count < target && (pendingSpawn != null || now >= nextSpawn))
                {
                    int before = bots.Count;
                    Spawn();
                    if (bots.Count > before)
                    {
                        Bot spawned = bots[bots.Count - 1];
                        spawned.WaveNumber = wave;
                        spawned.SeekAfter = runTime + 1.5f;
                    }
                    nextSpawn = !hosting && bots.Count > before ? now : now + .25f;
                }
            }

            // Count how many bots of the current wave have been deployed and how many remain alive.
            int spawnedCount = 0;
            int aliveCount = 0;
            int checkLimit = Mathf.Min(bots.Count, target);
            for (int i = 0; i < checkLimit; i++)
            {
                Bot bot = bots[i];
                if (bot.WaveNumber != wave) continue;
                spawnedCount++;
                if (!bot.Dead) aliveCount++;
            }

            double waveClock = hosting ? lobby.RoundElapsed : loop.MatchClock;
            float breather = R28WaveRules.BreatherDuration(rules.RespawnDelay);
            R28WaveEvent ev = waveTracker.Step(waveClock, spawnedCount, aliveCount, breather);
            if (hosting)
            {
                lobby.HostWaveReached = waveTracker.WaveReached;
                lobby.HostWavesCleared = waveTracker.ClearedWaves;
            }
            if (ev == R28WaveEvent.WaveCleared)
            {
                loop?.NotifyWaveCleared(waveTracker.ClearedWaves, waveTracker.Wave + 1, R28WaveRules.BotCountForWave(waveTracker.Wave + 1, waveTracker.MaxBots));
            }
            else if (ev == R28WaveEvent.WaveStarted)
            {
                if (!hosting) SyncOfflineWaveScores();
                loop?.NotifyWaveStarted(waveTracker.Wave, waveTracker.TargetCount);
            }
        }

        bool RedeployWaveBot(R24LanLobby lobby, Bot bot, int wave)
        {
            if (lobby != null)
            {
                if (!lobby.SpawnOrRespawnWaveBot(bot.Id)) return false;
                R24LanHealthState hp;
                if (!lobby.TryReadHealth(bot.Id, out hp) || hp.Life != LifeState.Alive) return false;
                bot.WaveNumber = wave;
                bot.Dead = false;
                bot.Downed = false;
                bot.Personality = Temper(bot, wave * 131);
                bot.SeekAfter = runTime + 1.5f;
                bot.NextSeekGoal = 0;
                bot.Sight = false;
                bot.BurstLeft = 0;
                bot.SwingTime = -1;
                bot.HeardUntil = 0;
                bot.ThreatUntil = 0;
                SyncOnlineBotState(lobby, bot);
                PublishOnlineBot(lobby, bot);
                return true;
            }

            R26Vec fresh;
            if (!SpawnSite(bot, out fresh, respawn: true)) return false;
            bot.WaveNumber = wave;
            bot.Dead = false;
            bot.Downed = false;
            bot.Personality = Temper(bot, wave * 131);
            RestoreBot(bot);
            bot.SeekAfter = runTime + 1.5f;
            bot.NextSeekGoal = 0;
            bot.Sight = false;
            bot.BurstLeft = 0;
            bot.SwingTime = -1;
            bot.HeardUntil = 0;
            bot.ThreatUntil = 0;
            SetColliders(bot, true);
            bot.Pilot.Place(fresh + new R26Vec(0, .3f, 0), bot.Random.Range(-3.14f, 3.14f));
            bot.Pilot.Goal = fresh;
            bot.GoalTimer = 0;
            if (bot.Avatar != null) bot.Avatar.SetVisible(true);
            return true;
        }
    }
}
#endif
