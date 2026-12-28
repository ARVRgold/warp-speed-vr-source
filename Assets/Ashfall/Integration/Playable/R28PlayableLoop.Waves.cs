#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Soundscape;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        int waveReached, wavesCleared, waveBotsAlive, waveBotsTotal, waveLives, waveMaxLives, waveMaxBots = R28WaveRules.MaxWaveBots;
        bool waveInBreather, waveAnnouncement;
        float waveBreatherRemaining;
        int waveHudRevision;

        // LAN guest read-only wave observer state (zero wire protocol changes).
        long guestWaveEpoch = -1;
        int guestObservedWave, guestObservedCleared, guestPrevAliveBots;
        double guestBreatherEndsAt, guestAnnouncementUntil;

        public bool IsWavesMatch { get { return ActualMatchRules != null && ActualMatchRules.Mode == "waves"; } }
        public int WaveReached { get { return Math.Max(1, waveReached); } }
        public int WavesCleared { get { return Math.Max(0, wavesCleared); } }
        public int WaveBotsAlive { get { return waveBotsAlive; } }
        public int WaveBotsTotal { get { return waveBotsTotal; } }
        public int WaveLivesRemaining { get { return waveLives; } }
        public int WaveMaxLives { get { return waveMaxLives; } }
        public bool WaveInBreather { get { return waveInBreather; } }
        public float WaveBreatherRemaining { get { return waveBreatherRemaining; } }
        internal int WaveHudRevision { get { return waveHudRevision; } }

        void BeginWavesMatch()
        {
            // 0.3.0: a gig of THE CIRCUIT runs on top of any match; waves are an ALL-NIGHTER, on your own and for whoever hosts a room.
            // A guest's night opens when the host's is heard (SpeedNight.Follow).
            if (!LanRoundBound && SpeedColdOpen.Owns(ActualMatchRules)) SpeedColdOpen.Begin(this);
            else if (!LanRoundBound && SpeedGigRun.Waiting(ActualMatchRules)) SpeedGigRun.Begin(this);
            else if (IsWavesMatch && localNight && (!LanRoundBound || LanSession != null && LanSession.Lobby != null && LanSession.Lobby.State == R24LanLobbyState.Hosting)) SpeedNight.Begin(this);
            else SpeedShow.End();
            if (!IsWavesMatch)
            {
                ClearWaves();
                return;
            }
            waveReached = 1;
            wavesCleared = 0;
            waveBotsAlive = 0;
            waveBotsTotal = R28WaveRules.InitialWaveBots;
            waveLives = R28WaveRules.MaxLives(1);
            waveMaxLives = waveLives;
            waveMaxBots = R28WaveRules.MaxWaveBots;
            waveInBreather = false;
            waveBreatherRemaining = 0f;
            waveAnnouncement = true;
            guestWaveEpoch = -1;
            guestObservedWave = 0;
            guestObservedCleared = 0;
            guestPrevAliveBots = 0;
            guestBreatherEndsAt = 0;
            guestAnnouncementUntil = 0;
            waveHudRevision++;
        }

        /// <summary>Tests: false runs the plain waves of 0.2.7.</summary>
        internal static bool localNight = true;
        SpeedShow Night { get { return SpeedShow.Current == null || SpeedShow.Current.Plan == null || LanRoundBound && !(SpeedShow.Current is SpeedNight) ? null : SpeedShow.Current; } }
        int WaveRespawns { get { return Night != null ? Night.Respawns : R28WaveRules.StartingRespawns; } }

        void EndWavesMatch()
        {
            SpeedShow.End();
            ClearWaves();
        }

        void ClearWaves()
        {
            waveInBreather = false;
            waveBreatherRemaining = 0f;
            waveAnnouncement = false;
            guestWaveEpoch = -1;
            guestObservedWave = 0;
            guestObservedCleared = 0;
            guestPrevAliveBots = 0;
            if (UI != null) UI.SetWavesHud(false, 0, 0, 0, 0, 0, false, 0f, false, false);
        }

        bool WaveCanRespawnNow()
        {
            if (!IsWavesMatch) return false;
            var lobby = LanSession == null ? null : LanSession.Lobby;
            if (LanRoundBound && lobby != null)
            {
                if (lobby.State == R24LanLobbyState.Hosting)
                    return lobby.NightBreak || lobby.WaveRespawnsLeft > 0;
                if (SpeedNight.Active != null && SpeedNight.Active.Mirror) return SpeedNight.Active.GuestMayReturn;
                return waveLives > 0;
            }
            var h = Gameplay == null ? null : Gameplay.LocalMatchHealth;
            int deaths = h == null ? 0 : h.Deaths;
            return deaths <= WaveRespawns;
        }

        bool WaveDefeatedOffline()
        {
            if (LanRoundBound || !MatchActive) return false;
            if (SpeedShow.Current != null && SpeedShow.Current.Over) return true;
            if (!IsWavesMatch) return false;
            var h = Gameplay == null ? null : Gameplay.LocalMatchHealth;
            return h != null && h.Life != LifeState.Alive && h.Deaths > WaveRespawns;
        }

        internal void NotifyWaveStarted(int wave, int botCount)
        {
            if (!IsWavesMatch) return;
            if (wave > waveReached) waveReached = wave;
            waveBotsTotal = Math.Max(1, botCount);
            waveInBreather = false;
            waveBreatherRemaining = 0f;
            waveAnnouncement = true;
            waveHudRevision++;
            if (Night != null) Night.WaveStarted(wave); else if (wave > 1) R26MatchStartAudio.Active?.PlayWaveCue(wave);
            Debug.Log("R28 WAVES start wave=" + wave + " bots=" + botCount + " epoch=" + MatchEpoch);
        }

        internal void NotifyWaveCleared(int cleared, int nextWave, int nextBotCount)
        {
            if (!IsWavesMatch) return;
            if (cleared > wavesCleared) wavesCleared = cleared;
            waveInBreather = true;
            waveAnnouncement = false;
            waveHudRevision++;
            if (Night != null) Night.WaveCleared(cleared); else SpeedModifierBus.RaiseSfx("killstreak_ready", Vector3.zero, .85f);
            Debug.Log("R28 WAVES cleared wave=" + cleared + " next=" + nextWave + " nextBots=" + nextBotCount + " epoch=" + MatchEpoch);
        }

        void TickWavesHud(bool hardware)
        {
            if (!IsWavesMatch || !MatchActive || !roundStarted || switchingMap)
            {
                if (UI != null) UI.SetWavesHud(false, 0, 0, 0, 0, 0, false, 0f, false, false);
                return;
            }

            int nextWave = Math.Max(Night != null ? 0 : 1, waveReached);
            int nextCleared = wavesCleared;
            int nextAlive = waveBotsAlive;
            int nextTotal = Math.Max(1, waveBotsTotal);
            int nextLives = waveLives;
            int nextMaxLives = Math.Max(1, waveMaxLives);
            int nextMaxBots = Math.Max(1, waveMaxBots);
            bool nextBreather = waveInBreather;
            float nextBreatherRem = waveBreatherRemaining;
            bool nextAnnounce = waveAnnouncement;

            var lobby = LanSession == null ? null : LanSession.Lobby;
            bool isGuest = LanRoundBound && lobby != null && lobby.State == R24LanLobbyState.Connected;

            var ours = SpeedNight.Active;
            if (isGuest && ours != null && ours.Mirror)
            {
                ours.ReadHud(out nextWave, out nextCleared, out nextAlive, out nextTotal, out nextLives, out nextMaxLives, out nextBreather, out nextBreatherRem, out nextAnnounce);
                nextMaxBots = R26BotRuntime.MaximumBots;
            }
            else if (isGuest)
            {
                ObserveGuestLanWaves(lobby, out nextWave, out nextCleared, out nextAlive, out nextTotal,
                    out nextLives, out nextMaxLives, out nextMaxBots, out nextBreather, out nextBreatherRem, out nextAnnounce);
            }
            else
            {
                var bots = R26BotRuntime.Active;
                if (bots != null && bots.WaveActive)
                {
                    nextWave = Math.Max(Night != null ? 0 : 1, bots.CurrentWave);
                    nextCleared = bots.WavesCleared;
                    nextAlive = bots.WaveAliveCount;
                    nextTotal = Math.Max(1, bots.WaveTargetCount);
                    nextBreather = bots.WaveInBreather;
                    nextBreatherRem = bots.WaveBreatherRemaining;
                    nextAnnounce = bots.WaveAnnouncementVisible;
                }
                if (LanRoundBound && lobby != null && lobby.State == R24LanLobbyState.Hosting)
                {
                    if (ours != null) { int spare; ours.ReadLives(out nextLives, out nextMaxLives, out spare); }
                    else
                    {
                        CountLanHumans(lobby, out int humans, out int deaths);
                        nextMaxLives = R28WaveRules.MaxLives(humans);
                        nextLives = R28WaveRules.LivesRemaining(humans, deaths);
                    }
                    nextMaxBots = Mathf.Clamp(lobby.HostBotCount, 1, R26BotRuntime.MaximumBots);
                }
                else
                {
                    var h = Gameplay == null ? null : Gameplay.LocalMatchHealth;
                    int deaths = h == null ? 0 : h.Deaths;
                    nextMaxLives = 1 + WaveRespawns;
                    nextLives = Math.Max(0, nextMaxLives - deaths);
                    nextMaxBots = R26BotRuntime.MaximumBots;
                }
            }

            int prevBreatherSec = Mathf.CeilToInt(waveBreatherRemaining);
            int nextBreatherSec = Mathf.CeilToInt(nextBreatherRem);
            if (nextWave != waveReached || nextCleared != wavesCleared || nextAlive != waveBotsAlive ||
                nextTotal != waveBotsTotal || nextLives != waveLives || nextMaxLives != waveMaxLives ||
                nextBreather != waveInBreather || nextBreatherSec != prevBreatherSec || nextAnnounce != waveAnnouncement)
            {
                waveReached = nextWave;
                wavesCleared = nextCleared;
                waveBotsAlive = nextAlive;
                waveBotsTotal = nextTotal;
                waveLives = nextLives;
                waveMaxLives = nextMaxLives;
                waveMaxBots = nextMaxBots;
                waveInBreather = nextBreather;
                waveBreatherRemaining = nextBreatherRem;
                waveAnnouncement = nextAnnounce;
                waveHudRevision++;
            }
            else
            {
                waveBreatherRemaining = nextBreatherRem;
            }

            if (UI != null)
            {
                UI.SetNightHud(Night, Night == null ? default : Night.Plan.Wave(Math.Max(1, waveReached)), waveReached, waveBotsAlive, waveInBreather, waveBreatherRemaining);
                UI.SetWavesHud(true, waveReached, waveBotsAlive, waveBotsTotal, waveLives, waveMaxLives,
                    waveInBreather, waveBreatherRemaining, waveAnnouncement, hardware, waveMaxBots);
            }
        }

        void CountLanHumans(R24LanLobby lobby, out int humanCount, out int totalDeaths)
        {
            humanCount = 0;
            totalDeaths = 0;
            int count = lobby.MemberCount;
            var localHealth = Gameplay == null ? null : Gameplay.LocalMatchHealth;
            for (int i = 0; i < count; i++)
            {
                var m = lobby.RosterAt(i);
                if (m == null || R24LanLobby.IsBotActor(m.Actor)) continue;
                humanCount++;
                if (m.Actor == lobby.OwnActor && localHealth != null)
                {
                    totalDeaths += localHealth.Deaths;
                }
                else
                {
                    R24LanHealthState hp;
                    if (lobby.TryReadHealth(m.Actor, out hp)) totalDeaths += hp.Deaths;
                }
            }
            if (humanCount == 0) humanCount = 1;
        }

        void ObserveGuestLanWaves(R24LanLobby lobby, out int wave, out int cleared, out int aliveBots, out int targetBots,
            out int lives, out int maxLives, out int maxBots, out bool inBreather, out float breatherRem, out bool announce)
        {
            if (guestWaveEpoch != lobby.Epoch)
            {
                guestWaveEpoch = lobby.Epoch;
                guestObservedWave = 1;
                guestObservedCleared = 0;
                guestPrevAliveBots = 0;
                guestBreatherEndsAt = 0;
                guestAnnouncementUntil = MatchClock + R28WaveRules.AnnouncementSeconds;
            }

            CountLanHumans(lobby, out int humans, out int humanDeaths);
            maxLives = R28WaveRules.MaxLives(humans);
            lives = R28WaveRules.LivesRemaining(humans, humanDeaths);

            int botPool = 0;
            aliveBots = 0;
            int maxSpawnRev = 0;
            int count = lobby.MemberCount;
            for (int i = 0; i < count; i++)
            {
                var m = lobby.RosterAt(i);
                if (m == null || !R24LanLobby.IsBotActor(m.Actor)) continue;
                botPool++;
                R24LanSpawn sp;
                if (lobby.TryReadSpawn(m.Actor, out sp) && sp.Revision > maxSpawnRev)
                    maxSpawnRev = sp.Revision;
                R24LanHealthState hp;
                if (lobby.TryReadHealth(m.Actor, out hp) && hp.Life == LifeState.Alive)
                    aliveBots++;
            }

            int observedWave = Math.Max(1, maxSpawnRev);
            if (observedWave > guestObservedWave)
            {
                guestObservedWave = observedWave;
                guestObservedCleared = Math.Max(guestObservedCleared, observedWave - 1);
                guestBreatherEndsAt = 0;
                guestAnnouncementUntil = MatchClock + R28WaveRules.AnnouncementSeconds;
                R26MatchStartAudio.Active?.PlayWaveCue(observedWave);
            }
            else if (guestPrevAliveBots > 0 && aliveBots == 0)
            {
                guestObservedCleared = Math.Max(guestObservedCleared, guestObservedWave);
                guestBreatherEndsAt = MatchClock + R28WaveRules.BreatherDuration(ActualMatchRules.RespawnDelay);
                guestAnnouncementUntil = 0;
                SpeedModifierBus.RaiseSfx("killstreak_ready", Vector3.zero, .85f);
            }
            guestPrevAliveBots = aliveBots;

            wave = guestObservedWave;
            cleared = guestObservedCleared;
            maxBots = Math.Max(1, botPool);
            targetBots = R28WaveRules.BotCountForWave(wave, maxBots);
            inBreather = aliveBots == 0 && guestObservedCleared >= wave && guestBreatherEndsAt > 0;
            breatherRem = inBreather ? (float)Math.Max(0.0, guestBreatherEndsAt - MatchClock) : 0f;
            announce = !inBreather && MatchClock < guestAnnouncementUntil;
        }
    }
}
#endif
