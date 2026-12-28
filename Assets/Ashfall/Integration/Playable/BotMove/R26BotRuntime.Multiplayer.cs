#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    public sealed partial class R26BotRuntime
    {
        struct HumanActor
        {
            public string Actor;
            public int Team;
            public Vector3 Feet, Head, Velocity;
            public bool Alive, Downed, IsLocalHost;
        }

        sealed partial class Bot
        {
            public int OnlineTeam = -1;
            public int LastSpawnRevision = -1;
            public float NextNetPublish, NextEquipPublish;
            public string PublishedWeapon;
            public float PrevOnlineTotal = BotHealth * 2f;
            public string TargetHumanActor, RescueHumanActor;
        }

        bool onlineHost;
        int hostTeamCache = -1;
        readonly List<HumanActor> humans = new List<HumanActor>(R24LanLobby.Capacity);
        float nextOnlineRosterSync;

        R24LanLobby ActiveHostLobby
        {
            get
            {
                if (!onlineHost || loop == null || loop.LanSession == null) return null;
                var lobby = loop.LanSession.Lobby;
                return lobby != null && lobby.State == R24LanLobbyState.Hosting ? lobby : null;
            }
        }

        int LocalTeam
        {
            get { return onlineHost ? hostTeamCache : (loop == null ? -1 : loop.LocalMatchTeam); }
        }

        int OnlineConfiguredTeamCount(R24LanLobby lobby)
        {
            if (lobby != null && lobby.SelectedMap != null && lobby.SelectedMap.SourceRules != null)
                return lobby.SelectedMap.SourceRules.Teams;
            if (loop != null && loop.UI != null && loop.UI.SelectedMatchRules != null)
                return loop.UI.SelectedMatchRules.Teams;
            return loop != null && loop.ActualMatchRules != null ? loop.ActualMatchRules.Teams : 0;
        }

        void SyncOnlineRoster(R24LanLobby lobby, float now)
        {
            if (lobby == null || lobby.State != R24LanLobbyState.Hosting) return;
            if (now < nextOnlineRosterSync && lobby.HostBotCount == MatchCount(OnlineConfiguredTeamCount(lobby))) return;
            nextOnlineRosterSync = now + 0.25f;
            int teamCount = OnlineConfiguredTeamCount(lobby);
            int[] desired = MatchBotTeams(0, teamCount);
            lobby.SyncHostBots(desired);
        }

        void RefreshHumans(R24LanLobby lobby)
        {
            humans.Clear();
            if (loop == null || loop.Rig == null || loop.Rig.Head == null) return;
            if (lobby == null)
            {
                var g = loop.Gameplay;
                bool alive = g != null && g.Health > 0;
                bool downed = g != null && g.LocalMatchHealth != null && g.LocalMatchHealth.Life == LifeState.Downed;
                humans.Add(new HumanActor
                {
                    Actor = "player",
                    Team = loop.LocalMatchTeam,
                    Feet = loop.Rig.transform.position,
                    Head = loop.Rig.Head.transform.position,
                    Velocity = loop.Rig.MotionVelocity,
                    Alive = alive,
                    Downed = downed,
                    IsLocalHost = true
                });
                return;
            }

            hostTeamCache = -1;
            var members = lobby.Members;
            for (int i = 0; i < members.Length; i++)
            {
                var m = members[i];
                if (m.Actor == lobby.OwnActor)
                {
                    hostTeamCache = m.Team;
                    R24LanHealthState hp;
                    bool hasHp = lobby.TryReadHealth(m.Actor, out hp);
                    bool protectedNow = lobby.IsActorProtected(m.Actor);
                    bool alive = !protectedNow && (hasHp ? hp.Life == LifeState.Alive : (loop.Gameplay == null || loop.Gameplay.Health > 0));
                    bool downed = hasHp && hp.Life == LifeState.Downed;
                    humans.Add(new HumanActor
                    {
                        Actor = m.Actor,
                        Team = m.Team,
                        Feet = loop.Rig.transform.position,
                        Head = loop.Rig.Head.transform.position,
                        Velocity = loop.Rig.MotionVelocity,
                        Alive = alive,
                        Downed = downed,
                        IsLocalHost = true
                    });
                }
                else if (!R24LanLobby.IsBotActor(m.Actor))
                {
                    R24LanPoseSnapshot snap;
                    if (!lobby.TryReadPresence(m.Actor, out snap) || snap.Pose == null || snap.Pose.Scene != scene) continue;
                    R24LanHealthState hp;
                    bool hasHp = lobby.TryReadHealth(m.Actor, out hp);
                    bool protectedNow = lobby.IsActorProtected(m.Actor);
                    bool alive = !protectedNow && (hasHp ? hp.Life == LifeState.Alive : true);
                    bool downed = hasHp && hp.Life == LifeState.Downed;
                    humans.Add(new HumanActor
                    {
                        Actor = m.Actor,
                        Team = m.Team,
                        Feet = new Vector3(snap.Pose.Root.Position.X, snap.Pose.Root.Position.Y, snap.Pose.Root.Position.Z),
                        Head = new Vector3(snap.Pose.Head.Position.X, snap.Pose.Head.Position.Y, snap.Pose.Head.Position.Z),
                        Velocity = new Vector3(snap.Pose.Velocity.X, snap.Pose.Velocity.Y, snap.Pose.Velocity.Z),
                        Alive = alive,
                        Downed = downed,
                        IsLocalHost = false
                    });
                }
            }
        }

        bool TryOnlinePatientFeet(string actor, out Vector3 feet)
        {
            feet = default;
            var lobby = ActiveHostLobby;
            if (lobby == null || !lobby.TryReadBotRescuePatient(actor, out var root))
                return false;
            feet = new Vector3(root.X, root.Y, root.Z);
            return true;
        }

        bool TryFindHuman(string actor, out HumanActor result)
        {
            for (int i = 0; i < humans.Count; i++)
                if (humans[i].Actor == actor) { result = humans[i]; return true; }
            result = default(HumanActor);
            return false;
        }

        bool SameTeam(int teamA, int teamB)
        {
            return teamA >= 0 && teamA == teamB;
        }

        R24LanRawTracking BuildBotRawTracking(Bot bot, int spawnRevision)
        {
            var pose = Pose(bot);
            byte flags = (byte)(1 | 2 | 4);
            return new R24LanRawTracking(boundHash, flags, pose.Root, pose.Head, pose.Left, pose.Right, pose.LeftGrip, pose.RightGrip, spawnRevision);
        }

        void SyncOnlineBotState(R24LanLobby lobby, Bot bot)
        {
            if (lobby == null || bot == null) return;
            int previousTeam = bot.OnlineTeam;
            var members = lobby.Members;
            for (int i = 0; i < members.Length; i++)
                if (members[i].Actor == bot.Id) { bot.OnlineTeam = members[i].Team; break; }
            if (bot.OnlineTeam != previousTeam)
                bot.Style = OutfitForBot(bot);

            R24LanSpawn spawn;
            if (!lobby.TryReadSpawn(bot.Id, out spawn))
            {
                lobby.SpawnHostBot(bot.Id);
                if (!lobby.TryReadSpawn(bot.Id, out spawn)) return;
            }
            if (bot.LastSpawnRevision != spawn.Revision)
            {
                bot.LastSpawnRevision = spawn.Revision;
                var fresh = R26Vec.From(spawn.Feet);
                bot.SpawnFeet = fresh;
                bot.Pilot.Place(fresh + new R26Vec(0, .3f, 0), bot.Body.Yaw);
                bot.HeardUntil = 0;
                bot.SeekAfter = runTime + seekDelay;
                bot.NextSeekGoal = 0;
                bot.Sight = false;
                bot.BurstLeft = 0;
                bot.SwingTime = -1;
                bot.NextNetPublish = 0;
            }

            R24LanHealthState hp;
            if (lobby.TryReadHealth(bot.Id, out hp))
            {
                if (bot.Doomed && hp.Life == LifeState.Alive) { FinishBoss(lobby, bot); return; }
                bot.Doomed = false; float total = hp.Health + hp.Shield;
                if (hp.Life == LifeState.Alive)
                {
                    if (bot.Dead)
                    {
                        bot.Dead = false;
                        bot.Downed = false;
                        bot.Pilot.DirectDrop = false;
                    }
                    else if (total < bot.PrevOnlineTotal - 0.5f)
                    {
                        AlertBotFromNearestEnemy(bot);
                    }
                    // A boss keeps its own count (GuardBlow); everybody else's is the lobby's.
                    if (!(bot.Puppet is Speed.Boss.SpeedBoss)) { bot.Health = hp.Health; bot.Shield = hp.Shield; }
                }
                else if (hp.Life == LifeState.Downed)
                {
                    if (!bot.Dead) bot.Puppet?.Fell();
                    bot.Dead = true;
                    bot.Downed = true;
                    bot.Health = 0;
                    bot.Shield = 0;
                    bot.RescueTarget = null;
                    bot.RescueHumanActor = null;
                    bot.RescuingPlayer = false;
                    bot.RescueTime = 0;
                }
                else
                {
                    if (!bot.Dead) bot.Puppet?.Fell();
                    bot.Dead = true;
                    bot.Downed = false;
                    bot.Health = 0;
                    bot.Shield = 0;
                    bot.RescueTarget = null;
                    bot.RescueHumanActor = null;
                    bot.RescuingPlayer = false;
                    bot.RescueTime = 0;
                }
                bot.Deaths = hp.Deaths;
                bot.PrevOnlineTotal = total;
            }
        }

        void AlertBotFromNearestEnemy(Bot bot)
        {
            Vector3 self = R26BotWorldUnity.U(bot.Body.Feet);
            int myTeam = Team(bot);
            float best = float.PositiveInfinity;
            Vector3 threat = self;
            bool found = false;
            for (int i = 0; i < humans.Count; i++)
            {
                var h = humans[i];
                if (!h.Alive || SameTeam(myTeam, h.Team)) continue;
                float d = (h.Feet - self).sqrMagnitude;
                if (d < best) { best = d; threat = h.Head; found = true; }
            }
            for (int i = 0; i < bots.Count; i++)
            {
                var other = bots[i];
                if (other == bot || other.Dead || SameSide(bot, other)) continue;
                Vector3 pos = R26BotWorldUnity.U(other.Body.Head);
                float d = (pos - self).sqrMagnitude;
                if (d < best) { best = d; threat = pos; found = true; }
            }
            if (found)
            {
                RememberFire(bot, threat, true);
                bot.HeardAt = threat;
                bot.HeardUntil = Mathf.Max(bot.HeardUntil, runTime + 5f);
            }
        }

        void PublishOnlineBot(R24LanLobby lobby, Bot bot)
        {
            if (lobby == null || bot == null || bot.Body == null || !bot.Body.Feet.IsFinite) return;
            float now = Time.realtimeSinceStartup;
            if (now >= bot.NextNetPublish)
            {
                bot.NextNetPublish = now + 0.04f;
                var pose = Pose(bot); if (bot.Body.Grounded) Speed.SpeedMoon.Mark(pose, R26BotWorldUnity.U(bot.Body.Feet));
                lobby.PublishBotPresence(bot.Id, pose);
                R24LanSpawn spawn;
                if (lobby.TryReadSpawn(bot.Id, out spawn))
                    lobby.PublishBotRawTracking(bot.Id, BuildBotRawTracking(bot, spawn.Revision));
            }
            string wantWeapon = !bot.Dead && armed && !bot.HandsFree ? GunOf(bot) : null;
            if (bot.PublishedWeapon != wantWeapon || now >= bot.NextEquipPublish)
            {
                if (lobby.PublishBotEquipment(bot.Id, wantWeapon))
                {
                    bot.PublishedWeapon = wantWeapon;
                    bot.NextEquipPublish = now + 0.25f;
                }
            }
        }
    }
}
#endif
