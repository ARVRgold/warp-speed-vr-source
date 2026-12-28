#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>
    /// 0.3.0 ALL-NIGHTER in a room: the host walks everybody on, the lobby counts what is taken off them. Bosses keep their own
    /// count here (they shrug, open up and lose a piece at a time) and the lobby only hears about the blow that ends them.
    /// </summary>
    public sealed partial class R26BotRuntime
    {
        sealed partial class Bot { public string LastHitter; public bool Doomed; }

        /// <summary>Bodies on the map at most: in a room, the places the lobby kept for them.</summary>
        int NightBodies { get { var l = onlineHost ? ActiveHostLobby : null; return l == null ? NightPool : Mathf.Min(NightPool, l.HostBotCount); } }

        /// <summary>The lobby's side of where the night is.</summary>
        void TellNight(R24LanLobby lobby)
        {
            lobby.HostWaveReached = waveTracker.WaveReached; lobby.HostWavesCleared = waveTracker.ClearedWaves; lobby.NightBreak = waveTracker.InBreather;
            if (lobby.NightGuard == null) lobby.NightGuard = GuardBlow;
        }

        /// <summary>The armor the next one stands up with, before it does.</summary>
        void DressNight(int index)
        {
            var lobby = ActiveHostLobby; if (lobby == null) return; if (nightWave.Number != waveTracker.Wave) nightWave = night.Wave(waveTracker.Wave);
            lobby.SetNightShield("botmove/" + index, NightArmor(night.Role(nightWave, nightDealt)));
        }

        bool ResendOnline(Bot bot)
        {
            var lobby = ActiveHostLobby; if (lobby == null) return false; DressNight(bot.Index); R24LanHealthState hp;
            if (!lobby.SpawnOrRespawnWaveBot(bot.Id) || !lobby.TryReadHealth(bot.Id, out hp) || hp.Life != LifeState.Alive) return false;
            LetGo(bot); bot.Dead = bot.Downed = bot.Doomed = false; bot.LastHitter = null; bot.Personality = null; CastNight(bot, nightDealt);
            SyncOnlineBotState(lobby, bot); bot.Style = OutfitForBot(bot); CombatRearm(bot);
            SpeedRoomStage.Roll(bot.Index, R26BotWorldUnity.U(bot.SpawnFeet)); try { Enter(bot, bot.SpawnFeet); } finally { SpeedRoomStage.Cut(); }
            bot.NextNetPublish = bot.NextEquipPublish = 0; PublishOnlineBot(lobby, bot); return true;
        }

        /// <summary>The lobby asks what a blow does to one of them. Below 0: what it does to anybody.</summary>
        float GuardBlow(string attacker, string target, float amount, bool head)
        {
            Bot bot = null; foreach (var b in bots) if (b.Id == target) { bot = b; break; }
            var boss = bot == null || bot.Dead ? null : bot.Puppet as SpeedBoss; if (boss == null) return -1f;
            HumanActor by; bool human = TryFindHuman(attacker, out by); if (human) { bot.LastHitter = attacker; boss.HitFrom(attacker, by.IsLocalHost ? loop.Rig.FeetWorld : by.Feet, by.Head, by.Velocity, by.IsLocalHost ? SpeedHeat.Warping : SpeedRoomPlay.Warping(attacker), by.IsLocalHost); }
            float take; SpeedRoomStage.Roll(bot.Index, boss.Feet); try { take = boss.Filter(amount, head, human ? "player" : attacker); } finally { SpeedRoomStage.Cut(); }
            if (!(take > 0f)) return 0f; bot.Health -= take; return bot.Health <= .01f ? float.PositiveInfinity : take;
        }

        /// <summary>A boss loses the rest of a piece, or a courier runs out of luck.</summary>
        void LoseOnline(Bot bot, float amount)
        {
            var lobby = ActiveHostLobby; if (lobby == null) return; string by = bot.LastHitter ?? lobby.OwnActor;
            if (!(bot.Puppet is SpeedBoss)) { lobby.ApplyClubBlow(by, bot.Id, Mathf.Min(500f, amount), Chest(bot)); return; }
            bot.Health -= amount; if (bot.Health > .01f) return; bot.Health = 0f; bot.Doomed = true; bot.Dead = true; FinishBoss(lobby, bot); bot.Puppet?.Fell();
        }
        void FinishBoss(R24LanLobby lobby, Bot bot) { string by = bot.LastHitter; if (by == null || !lobby.HostNightFinish(bot.Id, by, Chest(bot))) lobby.HostNightFinish(bot.Id, lobby.OwnActor, Chest(bot)); }
        static Float3 Chest(Bot bot) { var f = bot.Body.Feet; return new Float3(f.X, f.Y + 1.05f, f.Z); }

        bool HurtOnline(int index, float damage, Vector3 at)
        {
            var lobby = ActiveHostLobby; if (lobby == null || !HasLiveKillstreakRoster || index < 0 || index >= bots.Count) return false;
            var bot = bots[index]; if (!LiveKillstreakTarget(bot) || Allied(bot)) return false; if (!float.IsFinite(at.sqrMagnitude)) at = R26BotWorldUnity.U(bot.Body.Head);
            return lobby.ApplyClubBlow(lobby.OwnActor, bot.Id, Mathf.Min(500f, damage), F(at));
        }

        /// <summary>Everybody near a point is thrown back up into the air (a boss that just lost a piece).</summary>
        internal void TossNear(Vector3 centre, float radius, float speed)
        {
            foreach (var h in humans)
            {
                if (!h.Alive || h.Downed) continue; Vector3 away = (h.IsLocalHost ? loop.Rig.FeetWorld : h.Feet) - centre; if (away.magnitude > radius) continue;
                away.y = 0f; away = away.sqrMagnitude > .1f ? away.normalized : Vector3.forward; SpeedRoomPlay.Toss(h.Actor, (Vector3.up * 1.7f + away).normalized * speed);
            }
        }

        /// <summary>A friend holds a blade in the way of a lunge: the line from its tip to their chest passes close to that hand.</summary>
        internal bool FriendParries(int index, string actor, Vector3 tip, Vector3 chest, out Vector3 at)
        {
            at = Vector3.zero; var lobby = ActiveHostLobby; R26RemoteEquipment holds; R24LanRemoteAvatar view;
            if (lobby == null || actor == null || !lobby.TryReadRemoteEquipment(actor, out holds) || holds == null || !R24LanLoadout.Melee(holds.Profile)) return false;
            if (loop.LanSession == null || !loop.LanSession.TryReadRemoteAvatar(actor, out view) || view == null || !view.Visible) return false;
            Vector3 hand = view.HandAt(holds.Hand == 0 ? 0 : 1); if (Vector3.Dot(hand - chest, tip - chest) <= 0f || SegmentDistance(tip, chest, hand) > .62f) return false;
            at = hand + (tip - hand).normalized * .45f; return true;
        }

        /// <summary>A friend's HOLD MUSIC.</summary>
        internal void FreezeFor(Vector3 centre, float radius, float seconds) { FreezeNear(centre, Mathf.Clamp(radius, 0f, 20f), Mathf.Clamp(seconds, 0f, 5f)); }
    }
}
#endif
