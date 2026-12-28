using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Modules.Construction;
using Ashfall.Modules.ConstructionCandidate;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.Networking;
using Ashfall.Modules.Sessions;

namespace Ashfall.Integration.Playable.Networking
{
    // Host-authoritative synthetic bot members for online multiplayer rooms (LAN & Relay).
    // Bots join the canonical Session as host-owned members with zero network sockets;
    // guests see them through the existing Roster, Presence, Health, Equipment, BulletTravel,
    // Melee, Explosives, Construction, and Score protocols with zero wire changes.
    public sealed partial class R24LanLobby
    {
        public const string BotActorPrefix = "botmove/";
        public static bool IsBotActor(string actor) { return actor != null && actor.StartsWith(BotActorPrefix, StringComparison.Ordinal); }

        sealed class HostBot
        {
            internal int Index, Team;
            internal string Connection, Actor, Name;
            internal long PoseSequence, RawSequence, SpawnSequence;
        }

        readonly List<HostBot> hostBots = new List<HostBot>();
        readonly Dictionary<string, HostBot> hostBotByActor = new Dictionary<string, HostBot>(StringComparer.Ordinal);
        int wavesRespawnsGranted;
        public int HostBotCount { get { return hostBots.Count; } }
        public int HostWavesRespawnsGranted { get { return wavesRespawnsGranted; } }
        public int HostWaveReached { get; set; }
        public int HostWavesCleared { get; set; }
        public bool IsActorProtected(string actor) { Check(); return PlatformProtected(actor); }

        void ResetHostWaves(Match.R24PlayableMatchRules matchRules)
        {
            wavesRespawnsGranted = 0; ClearNight();
            HostWaveReached = matchRules != null && matchRules.Mode == "waves" ? 1 : 0;
            HostWavesCleared = 0;
        }

        void PrepareWavesRound(Match.R24PlayableMatchRules rules)
        {
            if (State != R24LanLobbyState.Hosting || sessions == null || sessions.Stage != SessionStage.Lobby || rules == null) return;
            if (sessionTeams != 2)
            {
                if (!sessions.SetLobbyTeams(LifecycleContext(), 2, null, -1).Accepted) return;
                sessionTeams = 2;
            }
            var snapshot = sessions.CaptureMembers();
            for (int i = 0; i < snapshot.Length; i++)
            {
                var m = snapshot[i];
                if (!IsBotActor(m.ActorId) && m.Team != Match.R28WaveRules.HumanTeam)
                    sessions.SetLobbyTeams(LifecycleContext(), 2, m.ActorId, Match.R28WaveRules.HumanTeam);
            }
            int humanCount = 1 + peers.Count;
            int poolCount = Math.Min(Match.R28WaveRules.MaxWaveBots, Math.Max(0, Math.Min(rules.MaxPlayers, Capacity) - humanCount));
            var botTeams = new int[poolCount];
            for (int i = 0; i < poolCount; i++) botTeams[i] = Match.R28WaveRules.BotTeam;
            SyncHostBotsCore(botTeams, 2);
        }

        public bool SpawnOrRespawnWaveBot(string actor)
        {
            Check();
            HostBot bot;
            if (State != R24LanLobbyState.Hosting || actor == null || !hostBotByActor.TryGetValue(actor, out bot)) return false;
            if (!SpawnReady(actor) || !HostSpawnWorldReady) return false;
            R24LanSpawn existing;
            if (!TryReadSpawn(actor, out existing))
                return ApplySpawn(bot.Connection, bot.Actor, checked(++bot.SpawnSequence + 1));
            if (hostHealth == null || sessions == null || sessions.Stage != SessionStage.Match) return false;
            var member = sessions.Get(actor);
            if (member == null || !member.Loaded || !member.HasPosition) return false;
            var health = hostHealth.Read(member.CanonicalActorId);
            if (health == null || !health.Connected) return false;
            if (health.Life == LifeState.Alive) return true;
            if (health.Life != LifeState.Dead || clock.Now < health.RespawnAt) return false;
            var allMembers = sessions.CaptureMembers();
            using (spawnWorld.Begin(MapId, actor, false))
            {
                var sites = spawnWorld.Sites(MapId, false);
                if (sites == null || sites.Length == 0) return false;
                var best = Session.ChoosePlayerSite(sites, MapId, false, false, member.Team,
                    delegate(Float3 feet) { return spawnWorld.IsSafe(MapId, actor, feet); },
                    delegate(Float3 feet)
                    {
                        double score = 1000.0;
                        for (int i = 0; i < allMembers.Length; i++)
                        {
                            var other = allMembers[i];
                            if (other.ActorId == actor || !other.Loaded || !other.HasPosition || other.Team == member.Team) continue;
                            if (IsBotActor(other.ActorId) && other.Life != SessionLife.Alive) continue;
                            double dx = (double)feet.X - other.Position.X;
                            double dy = (double)feet.Y - other.Position.Y;
                            double dz = (double)feet.Z - other.Position.Z;
                            double d = Math.Sqrt(dx * dx + dy * dy + dz * dz);
                            if (d < score) score = d;
                        }
                        return score;
                    });
                if (best == null) return false;
                var result = sessions.RespawnConfiguredHealth(LifecycleContext(), actor, hostHealth, best, HealthService.MaxHealth, StartShield(actor), clock.Now + 1);
                SyncHostHealth();
                return result.Accepted;
            }
        }

        string WavesEndCause()
        {
            if (roundRules == null || roundRules.Mode != "waves" || hostHealth == null || sessions == null || sessions.Stage != SessionStage.Match) return null;
            if (NightBreak || wavesRespawnsGranted < WaveRespawnLimit) return null;
            int placedHumans = 0, aliveHumans = 0;
            var all = sessions.CaptureMembers();
            for (int i = 0; i < all.Length; i++)
            {
                var m = all[i];
                if (IsBotActor(m.ActorId) || m.Life == SessionLife.Spectator || !m.Loaded || !m.HasPosition) continue;
                var h = hostHealth.Read(m.CanonicalActorId);
                if (h == null || !h.Connected) continue;
                placedHumans++;
                if (h.Life == LifeState.Alive) aliveHumans++;
            }
            return placedHumans > 0 && aliveHumans == 0 ? "waves_defeat" : null;
        }

        public void SyncHostBots(int[] desiredTeams)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || sessions == null) return;
            if (sessions.Stage != SessionStage.Lobby) return;
            var rules = GameplayRules;
            int teamCount = rules == null ? sessionTeams : rules.Teams;
            SyncHostBotsCore(desiredTeams, teamCount);
        }

        void SyncHostBotsCore(int[] desiredTeams, int teamCount)
        {
            int humanCount = 1 + peers.Count;
            int maxBots = Math.Max(0, Math.Min(RoomCapacity, Capacity) - humanCount);
            int desired = desiredTeams == null ? 0 : Math.Min(desiredTeams.Length, maxBots);

            // Preserve human team assignments in case Session.BalanceLobbyJoin runs during bot admission.
            List<KeyValuePair<string, int>> humanTeams = null;
            if (teamCount >= 2)
            {
                humanTeams = new List<KeyValuePair<string, int>>();
                foreach (var m in sessions.CaptureMembers())
                    if (!IsBotActor(m.ActorId) && m.Team >= 0 && m.Team < teamCount)
                        humanTeams.Add(new KeyValuePair<string, int>(m.ActorId, m.Team));
            }

            bool rosterChanged = false;
            while (hostBots.Count > desired)
            {
                RemoveHostBot(hostBots[hostBots.Count - 1]);
                rosterChanged = true;
            }
            for (int i = hostBots.Count; i < desired; i++)
            {
                int team = teamCount > 0 ? NormalizeBotTeam(desiredTeams[i], teamCount) : -1;
                if (AdmitHostBot(i, team)) rosterChanged = true;
            }
            for (int i = 0; i < hostBots.Count; i++)
            {
                var bot = hostBots[i];
                int wantedTeam = teamCount > 0 ? NormalizeBotTeam(desiredTeams[i], teamCount) : -1;
                bot.Team = wantedTeam;
                var member = sessions.Get(bot.Actor);
                if (member != null && teamCount >= 2 && member.Team != wantedTeam)
                {
                    if (sessions.SetLobbyTeams(LifecycleContext(), teamCount, bot.Actor, wantedTeam).Accepted)
                        rosterChanged = true;
                }
            }
            if (humanTeams != null)
            {
                for (int i = 0; i < humanTeams.Count; i++)
                {
                    var m = sessions.Get(humanTeams[i].Key);
                    if (m != null && m.Team != humanTeams[i].Value)
                    {
                        if (sessions.SetLobbyTeams(LifecycleContext(), teamCount, humanTeams[i].Key, humanTeams[i].Value).Accepted)
                            rosterChanged = true;
                    }
                }
            }
            if (SelectedMap != null && !SelectedMap.Home && !SelectedMap.Cancelled && hostWorldReady)
            {
                for (int i = 0; i < hostBots.Count; i++)
                {
                    var bot = hostBots[i];
                    var m = sessions.Get(bot.Actor);
                    if (m != null && !m.Loaded && ApplyMapLoaded(bot.Connection, bot.Actor, MapManifestHash))
                        rosterChanged = true;
                }
            }
            if (rosterChanged) PublishRoster();
        }

        static int NormalizeBotTeam(int team, int teamCount)
        {
            if (teamCount <= 0) return -1;
            int t = team % teamCount;
            return t < 0 ? t + teamCount : t;
        }

        bool AdmitHostBot(int index, int team)
        {
            string connection = "bot-host/" + index.ToString(System.Globalization.CultureInfo.InvariantCulture);
            string actor = BotActorPrefix + index.ToString(System.Globalization.CultureInfo.InvariantCulture);
            string name = BotMove.R26BotRuntime.BandName(index);
            principals[connection] = actor;
            string token;
            var result = sessions.Admit(connection, Packet(PacketKind.Hello, Join, actor, new byte[0], 0),
                new JoinRequest(Protocol.Name, Protocol.Schema, content, name, null, false), ++tick, out token);
            if (!result.Accepted)
            {
                principals.Remove(connection);
                return false;
            }
            var bot = new HostBot { Index = index, Connection = connection, Actor = actor, Name = name, Team = team };
            hostBots.Add(bot);
            hostBotByActor[actor] = bot;
            return true;
        }

        void RemoveHostBot(HostBot bot)
        {
            if (bot == null) return;
            hostBots.Remove(bot);
            hostBotByActor.Remove(bot.Actor);
            if (sessions != null && sessions.Get(bot.Actor) != null)
                sessions.Disconnect(bot.Connection, ++tick, false);
            principals.Remove(bot.Connection);
            RemovePresence(bot.Actor);
            RemoveHealth(bot.Actor);
            equipment.Remove(bot.Actor);
        }

        partial void RebindHostBots()
        {
            for (int i = 0; i < hostBots.Count; i++)
            {
                var bot = hostBots[i];
                principals[bot.Connection] = bot.Actor;
                string ignored;
                var r = sessions.Admit(bot.Connection, Packet(PacketKind.Hello, Join, bot.Actor, new byte[0], 0),
                    new JoinRequest(Protocol.Name, Protocol.Schema, content, bot.Name, null, false), ++tick, out ignored);
                if (!r.Accepted)
                {
                    hostBotByActor.Remove(bot.Actor);
                    principals.Remove(bot.Connection);
                    hostBots.RemoveAt(i--);
                    continue;
                }
                bot.PoseSequence = 0;
                bot.RawSequence = 0;
                bot.SpawnSequence = 0;
            }
        }

        partial void MarkHostBotsLoaded(string hash)
        {
            for (int i = 0; i < hostBots.Count; i++)
            {
                var bot = hostBots[i];
                ApplyMapLoaded(bot.Connection, bot.Actor, hash);
            }
        }

        partial void TrimHostBotsForCapacity(int maxMembers)
        {
            if (hostBots.Count == 0 || sessions == null) return;
            bool removed = false;
            while (hostBots.Count > 0 && sessions.CaptureMembers().Length > maxMembers)
            {
                RemoveHostBot(hostBots[hostBots.Count - 1]);
                removed = true;
            }
            if (removed) PublishRoster();
        }

        partial void ClearHostBotsOnDispose()
        {
            hostBots.Clear();
            hostBotByActor.Clear();
        }

        partial void ReadBotPing(string actor, ref int ping)
        {
            if (IsBotActor(actor)) ping = 0;
        }

        public bool SpawnHostBot(string actor)
        {
            Check();
            HostBot bot;
            if (State != R24LanLobbyState.Hosting || actor == null || !hostBotByActor.TryGetValue(actor, out bot)) return false;
            if (!SpawnReady(actor) || !HostSpawnWorldReady) return false;
            R24LanSpawn existing;
            if (TryReadSpawn(actor, out existing)) return true;
            return ApplySpawn(bot.Connection, bot.Actor, checked(++bot.SpawnSequence + 1));
        }

        public bool PublishBotPresence(string actor, R24LanPose pose)
        {
            Check();
            HostBot bot;
            if (State != R24LanLobbyState.Hosting || actor == null || !hostBotByActor.TryGetValue(actor, out bot) || pose == null || !pose.Valid) return false;
            long seq = checked(++bot.PoseSequence);
            var frame = Packet(PacketKind.Delta, Presence, actor, pose.Encode(0), seq);
            poses[actor] = new R24LanPoseSnapshot(actor, seq, clock.Now, pose, 0, frame);
            return true;
        }

        public bool PublishBotRawTracking(string actor, R24LanRawTracking pose)
        {
            Check();
            HostBot bot;
            if (State != R24LanLobbyState.Hosting || actor == null || !hostBotByActor.TryGetValue(actor, out bot) || pose == null || !pose.BodyValid) return false;
            if (!RawTrackingMapReady(actor, pose.MapHash)) return false;
            R24LanSpawn current;
            var member = ReadAuthorityMember(actor);
            if (!TryReadSpawn(actor, out current) || pose.SpawnRevision != current.Revision || member == null || !member.Loaded || !member.HasPosition || member.SpawnRevision != pose.SpawnRevision) return false;
            long seq = checked(++bot.RawSequence);
            var rules = SelectedMap.Rules;
            bool match = rules != null && RoundCountdown <= 0;
            float multiplier = rules == null ? 1 : Math.Max(1, Math.Max(rules.Fling, Math.Max(rules.Flight, Math.Max(rules.Walk, rules.Run))));
            R24LanRawTrackingHistory history;
            if (!rawTracking.TryGetValue(actor, out history)) { history = new R24LanRawTrackingHistory(); rawTracking.Add(actor, history); }
            if (!history.Accept(seq, clock.Now, pose, match, multiplier, rawWorldClear, 0))
                history.Rebase(seq, clock.Now, pose, multiplier, 0);
            if (roundRules == null)
            {
                R24LanRawTrackingHistory inv;
                if (!inventoryTracking.TryGetValue(actor, out inv)) { inv = new R24LanRawTrackingHistory(); inventoryTracking.Add(actor, inv); }
                if (!inv.Accept(seq, clock.Now, pose, true, multiplier, rawWorldClear, 0))
                    inv.Rebase(seq, clock.Now, pose, multiplier, 0);
            }
            return true;
        }

        public bool PublishBotEquipment(string actor, string weaponProfile)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || !InventoryLive || actor == null || !hostBotByActor.ContainsKey(actor)) return false;
            EnsureCombatActor(actor);
            CombatActor owner;
            if (!combat.TryGetValue(actor, out owner)) return false;
            if (string.IsNullOrEmpty(weaponProfile))
                return ApplyEquipment(actor, null, 1, true, false);
            EnsureBotWeapon(owner, weaponProfile);
            return ApplyEquipment(actor, weaponProfile, 1, false, false);
        }

        static CombatWeapon EnsureBotWeapon(CombatActor owner, string profile)
        {
            CombatWeapon weapon;
            if (!owner.Weapons.TryGetValue(profile, out weapon))
            {
                int capacity = Math.Max(1, R24LanLoadout.Capacity(profile, 1));
                weapon = new CombatWeapon
                {
                    Profile = profile,
                    Family = R24LanLoadout.Family(profile),
                    Stars = 1,
                    Capacity = capacity,
                    Ammo = capacity,
                    RocketReloads = R24LanLoadout.LauncherReloads(profile)
                };
                if (R24LanLoadout.Paired(profile)) weapon.Hands = new[] { (capacity + 1) / 2, capacity / 2 };
                owner.Weapons[profile] = weapon;
            }
            return weapon;
        }

        static float BotPelletSpread(string profile)
        {
            var definition = Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(profile);
            return definition != null && definition.PelletSpread > 0 ? definition.PelletSpread : HandsWeapons.R27PelletPattern.DefaultSpreadDegrees;
        }

        public bool SubmitBotShot(string actor, string profile, Float3 origin, Float3 direction)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || !InventoryLive || ballisticTrace == null || actor == null || !hostBotByActor.ContainsKey(actor)) return false;
            R24LanBallisticProfile gun;
            if (string.IsNullOrEmpty(profile) || !R24LanBallisticProfile.TryRead(profile, out gun)) return false;
            var member = sessions.Get(actor);
            var health = member == null ? null : hostHealth.Read(member.CanonicalActorId);
            if (member == null || !member.Loaded || !member.HasPosition || member.Life != SessionLife.Alive || health == null || !health.Connected || health.Life != LifeState.Alive) return false;
            EnsureCombatActor(actor);
            CombatActor owner;
            if (!combat.TryGetValue(actor, out owner)) return false;
            var weapon = EnsureBotWeapon(owner, profile);
            weapon.Ammo = weapon.Capacity;
            if (weapon.Hands != null) { weapon.Hands[0] = (weapon.Capacity + 1) / 2; weapon.Hands[1] = weapon.Capacity / 2; }
            // 0.2.0 E1: a pellet gun fans its full volley (it used to send one ray, so bot shotguns did 1/Pellets damage).
            var rays = gun.Pellets > 1 ? HandsWeapons.R27PelletPattern.Directions(direction, gun.Pellets, BotPelletSpread(profile)) : new[] { direction };
            var shot = new R24LanShot(profile, 0, clock.Now, origin, rays, profile);
            if (!shot.Valid) return false;
            AcceptedShots++;
            if (HandsWeapons.R33StageRound.Is(profile)) LaunchStage(actor, shot, gun, 1, false); else LaunchVolley(actor, shot, gun, 1, false);
            return true;
        }

        public bool ApplyBotMeleeDamage(string attackerBot, string targetActor, float rawAmount, Float3 origin)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || !CombatLive || attackerBot == null || targetActor == null || !hostBotByActor.ContainsKey(attackerBot)) return false;
            return ApplyCombatDamageAt(attackerBot, targetActor, rawAmount, false, int.MinValue, 1, origin, null, null);
        }

        public bool ApplyBotZoneDamage(string botActor, float amount)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || hostHealth == null || botActor == null || !hostBotByActor.ContainsKey(botActor) || amount <= 0) return false;
            R24LanHealthState hp;
            if (!TryReadHealth(botActor, out hp) || hp.Life != LifeState.Alive) return false;
            return ApplyHostHealthLoss(botActor, hp.Revision, amount, 0, true).Accepted;
        }

        public bool ApplyBotFallDeath(string botActor)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || hostHealth == null || botActor == null || !hostBotByActor.ContainsKey(botActor)) return false;
            R24LanHealthState hp;
            if (!TryReadHealth(botActor, out hp) || hp.Life == LifeState.Dead) return false;
            return ApplyHostHealthFall(botActor, hp.Revision).Accepted;
        }

        public bool TryPlaceBotWall(string botActor, Float3 origin, Float3 direction, Float3 eyes, out Panel placed)
        {
            Check();
            placed = default(Panel);
            if (State != R24LanLobbyState.Hosting || !InventoryLive || GameplayRules == null || !GameplayRules.Builds || constructionWorld == null) return false;
            if (botActor == null || !hostBotByActor.ContainsKey(botActor)) return false;
            var member = sessions.Get(botActor);
            CombatActor owner;
            if (member == null || member.Life != SessionLife.Alive || !combat.TryGetValue(botActor, out owner)) return false;
            if (sharedConstruction == null)
            {
                sharedConstruction = new CandidateService(SessionId, Epoch, new ConstructionGate(this), new ConstructionWorld(this), GameplayRules.InfiniteBuilds);
                constructionAt = clock.Now;
            }
            var builder = new BuilderState(origin, direction, eyes, true, true, 0, GameplayRules.BuildPieces, 0);
            CandidateService.PreparedChange change;
            var c = ConstructionContext(botActor);
            var result = sharedConstruction.PreparePlace(new ConstructionCommand(c, c.Tick), builder, out change);
            if (!result.Accepted || change == null) return false;
            try
            {
                if (!change.Validate() || (!GameplayRules.InfiniteBuilds && change.Cost > owner.Builds)) return false;
                if (!GameplayRules.InfiniteBuilds) owner.Builds -= change.Cost;
                change.CommitValidated();
                bool found = false;
                foreach (var p in sharedConstruction.Snapshot())
                {
                    if (!sharedPanels.ContainsKey(p.Id)) { placed = p.Shape; found = true; break; }
                }
                PublishConstruction();
                return found;
            }
            finally { change.Abort(); }
        }
    }
}
