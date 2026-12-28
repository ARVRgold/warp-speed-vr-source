#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using Ashfall.Core;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.HealthStates;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        internal Vector3 LastDeploymentFeet { get { return spawn; } }
    }
    public sealed partial class R23PlayableLoop
    {
        // BOTMOVE: the player is in a loaded map with the round running (not the lobby, not a map switch).
        internal bool BotMoveWorldLive { get { return Ready && roundStarted && !switchingMap && Map != null && Map.IsLoaded && Lobby != null && !Lobby.Visible; } }
    }
}
namespace Ashfall.Integration.Playable.BotMove
{
    // BOTMOVE: in-game bots (not extra copies of the game). Each bot is an R26BotBody driven by an R26BotPilot
    // and shown with the same avatar a remote player gets, posed from the bot's own head and hands.
    //
    // Offline only. The solo controls live in Match Rules / Combat. Debug overrides:
    //   the file  <persistentDataPath>/bots.on   holding a number (how many; empty means 4)
    //   the Android launch extra  ashfall_bots=<n>
    //   the command line  -ashfallBots <n>            (desktop and the Linux rig)
    // A mode can follow the count: "6 zombie" (swords only, they come for you) or "4 guns:fal" (any gun; default ump).
    // Command line: -ashfallBotMode zombie | guns[:weapon]. With no mode the debug bots use guns.
    // Rig extras: -ashfallBotCam <index> follows one bot with a chase camera (XR off only);
    //             -ashfallBotLog <folder> writes each bot's path for campaign/botmove/tools/plot_tour.py;
    //             -ashfallBotAnchor game|<x,y,z> keeps the bots around the map's game spawn or a map point instead of the player
    //             (the rig's scripted player waits on the warm-up platform, where there is nothing to fling from).
    [DefaultExecutionOrder(500)]
    public sealed partial class R26BotRuntime : MonoBehaviour
    {
        public const string MarkerFile = "bots.on"; public const int MaximumBots = 12, MaximumTeams = 8;
        static readonly CultureInfo C = CultureInfo.InvariantCulture;
        static int launchCount, cameraBot = -1; static string logFolder, launchMode; string markerMode = ""; static bool anchorGame, anchorFixed; static Vector3 anchorPoint;
        public static R26BotRuntime Active { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            try
            {
#if UNITY_ANDROID && !UNITY_EDITOR
                using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer")) using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity")) using (var intent = activity.Call<AndroidJavaObject>("getIntent"))
                {
                    int.TryParse(intent.Call<string>("getStringExtra", "ashfall_bots"), NumberStyles.Integer, C, out launchCount);
                    launchMode=intent.Call<string>("getStringExtra","ashfall_bot_mode");
                }
#else
                string[] args = Environment.GetCommandLineArgs();
                for (int i = 0; i + 1 < args.Length; i++)
                {
                    if (args[i] == "-ashfallBots") int.TryParse(args[i + 1], NumberStyles.Integer, C, out launchCount);
                    if (args[i] == "-ashfallBotCam") int.TryParse(args[i + 1], NumberStyles.Integer, C, out cameraBot);
                    if (args[i] == "-ashfallBotLog") logFolder = args[i + 1];
                    if (args[i] == "-ashfallBotMode") launchMode = args[i + 1];
                    if (args[i] == "-ashfallBotSelfTest") SelfTest = args[i + 1] == "true";
                    if (args[i] == "-ashfallBotAnchor")
                    {
                        anchorGame = args[i + 1] == "game"; string[] xyz = args[i + 1].Split(','); float x, y, z;
                        if (xyz.Length == 3 && float.TryParse(xyz[0], NumberStyles.Float, C, out x) && float.TryParse(xyz[1], NumberStyles.Float, C, out y) && float.TryParse(xyz[2], NumberStyles.Float, C, out z)) { anchorPoint = new Vector3(x, y, z); anchorFixed = true; }
                    }
                }
#endif
            }
            catch (Exception e) { Debug.LogWarning("R26 BOTMOVE launch option unreadable: " + e.Message); }
            var go = new GameObject("R26 in-game bots"); DontDestroyOnLoad(go); Active = go.AddComponent<R26BotRuntime>();
        }

        sealed partial class Bot
        {
            public IEnumerator<Ashfall.Modules.Sessions.SpawnSite> WarmupScan;
            public R26Vec SpawnFeet; public int Index; public R26BotBody Body; public R26BotPilot Pilot; public R26BotRandom Random; public R24LanRemoteAvatar Avatar; public float GoalTimer,NextSiteAttempt,LobbyRepick; public int Style;
            public StringBuilder Path; public float MaxSpeed; public double SpeedSum; public int Samples;
        }
        Bot pendingSpawn;int spawnCandidates;
        readonly List<Bot> bots = new List<Bot>(MaximumBots);
        R23PlayableLoop loop; R26BotWorldUnity world; R26BotNav nav; R26BotTuning tuning; string boundMap,boundHash,scene,markerPath;int boundRound;
        float nextFind, nextMarker, nextSpawn, nextReport, logTimer, runTime; long boundEpoch=-1; int wanted, markerCount, failures; bool failed;
        readonly Stopwatch watch = new Stopwatch(); double tickMs, worstMs; int tickFrames; long reportQueries;
        Camera chase; Vector3 chaseAt;
        public int Count { get { return bots.Count; } }
        public double LastAverageMs { get; private set; }

        static readonly string[] modes = { "off", "guns", "move", "zombie" };
        readonly List<string> guns = new List<string> { "ump" };
        readonly int[] teamCounts = new int[MaximumTeams];
        int modeIndex, gunIndex, localCount, spawnAttempt, outfitSeed, lastOutfitTeams = -1;
        float deploymentBlockedAt = -1;
        public string SelectedMode { get { return modes[modeIndex]; } }
        public string SelectedGun { get { return guns[gunIndex]; } }
        public int SelectedCount { get { return localCount; } }
        public int TeamCount(int team) { return team >= 0 && team < MaximumTeams ? teamCounts[team] : 0; }
        public int EffectiveTeamCount(int team, int teams)
        {
            int clampedTeams = Mathf.Clamp(teams, 0, MaximumTeams);
            if (clampedTeams <= 0 || team < 0 || team >= clampedTeams) return 0;
            int remaining = MaximumBots;
            for (int t = 0; t < clampedTeams; t++)
            {
                int assigned = Mathf.Clamp(teamCounts[t], 0, remaining);
                if (t == team) return assigned;
                remaining -= assigned;
            }
            return 0;
        }
        public int TeamTotal(int teams)
        {
            int clampedTeams = Mathf.Clamp(teams, 0, MaximumTeams);
            int total = 0;
            for (int t = 0; t < clampedTeams; t++) total += EffectiveTeamCount(t, clampedTeams);
            return total;
        }
        public void SetTeamCount(int team, int value, int teams)
        {
            int clampedTeams = Mathf.Clamp(teams, 1, MaximumTeams);
            if (team < 0 || team >= clampedTeams) return;
            int other = 0;
            for (int t = 0; t < clampedTeams; t++) if (t != team) other += EffectiveTeamCount(t, clampedTeams);
            int limit = Mathf.Max(0, MaximumBots - other);
            teamCounts[team] = Mathf.Clamp(value, 0, limit);
            SaveSelection();
        }
        public void AdjustTeamCount(int team, int delta, int teams)
        {
            if (delta == 0) return;
            SetTeamCount(team, EffectiveTeamCount(team, teams) + delta, teams);
        }
        internal int ConfiguredCount {get{return DebugOverride?Mathf.Clamp(Mathf.Max(launchCount,markerCount),0,MaximumBots):SelectedMode=="off"?0:localCount;}}
        internal int MatchCount(int teams)
        {
            var crew = teams == 2 ? Speed.SpeedGigRun.CrewFor(loop.ActualMatchRules) : null; if (crew != null) return Mathf.Min(MaximumBots, crew[0] + crew[1]); // 0.3.0: a gig brings its own
            if (Speed.SpeedMixtape.Runs(loop.ActualMatchRules)) return Mathf.Min(MaximumBots, Speed.SpeedMixtape.Bots); // the whole band plays every song
            if (Speed.SpeedRoomTape.Band >= 0) return Mathf.Min(MaximumBots, Speed.SpeedRoomTape.Band); // in a room, whoever of them has a place left
            if (DebugOverride)
            {
                int count = ConfiguredCount;
                return teams == 2 && count > 0 && count % 2 == 0
                    ? count + (count < MaximumBots ? 1 : -1) : count;
            }
            if (SelectedMode == "off") return 0;
            return teams > 0 ? TeamTotal(teams) : localCount;
        }
        internal int BotTeam(int index, int localTeam, int teams)
        {
            if (teams <= 0) return -1; var crew = teams == 2 ? Speed.SpeedGigRun.CrewFor(loop.ActualMatchRules) : null; if (crew != null) return index < crew[0] ? localTeam : (localTeam + 1) % 2;
            if (DebugOverride) return (localTeam + index + 1) % teams;
            int clampedTeams = Mathf.Clamp(teams, 1, MaximumTeams);
            int cursor = 0;
            for (int slot = 0; slot < clampedTeams; slot++)
            {
                int count = EffectiveTeamCount(slot, clampedTeams);
                if (index < cursor + count) return (localTeam + slot) % clampedTeams;
                cursor += count;
            }
            return (localTeam + index + 1) % clampedTeams;
        }
        internal int[] MatchBotTeams(int localTeam, int teams)
        {
            int count = MatchCount(teams);
            var assigned = new int[count];
            for (int i = 0; i < count; i++) assigned[i] = BotTeam(i, localTeam, teams);
            return assigned;
        }
        public bool DebugOverride { get { return launchCount > 0 || markerCount > 0; } }
        public void CycleMode() { modeIndex = (modeIndex + 1) % modes.Length; SaveSelection(); }
        public void CycleGun() { gunIndex = (gunIndex + 1) % guns.Count; SaveSelection(); }
        public void CycleCount() { localCount = localCount % MaximumBots + 1; SaveSelection(); }
        void SaveSelection()
        {
            PlayerPrefs.SetString("botmove.mode", SelectedMode); PlayerPrefs.SetString("botmove.gun", SelectedGun);
            PlayerPrefs.SetInt("botmove.count", localCount);
            for (int t = 0; t < MaximumTeams; t++) PlayerPrefs.SetInt("botmove.team." + t, teamCounts[t]);
            PlayerPrefs.Save(); nextMarker = 0; nextOnlineRosterSync = 0;
        }
        void Awake()
        {
            markerPath = Path.Combine(Application.persistentDataPath, MarkerFile);
            foreach (string id in Match.R24PlayableMatchRules.StartWeapons)
            {
                R24LanBallisticProfile profile;
                if (id != "ump" && id != "scorch" && !R24LanLoadout.IsExplosiveLauncher(id) && R24LanBallisticProfile.TryRead(id, out profile)) guns.Add(id); // 0.2.1: bots have no beam presentation; SCORCHLINE stays a player gun
            }
            string defaultMode = "guns";
            modeIndex = Array.IndexOf(modes, PlayerPrefs.GetString("botmove.mode", defaultMode));
            if (modeIndex < 0) modeIndex = Array.IndexOf(modes, defaultMode);
            gunIndex = Mathf.Max(0, guns.IndexOf(PlayerPrefs.GetString("botmove.gun", "ump")));
            localCount = Mathf.Clamp(PlayerPrefs.GetInt("botmove.count", 6), 1, MaximumBots);
            bool savedTeams = PlayerPrefs.HasKey("botmove.team.0");
            for (int t = 0; t < MaximumTeams; t++)
            {
                int fallback = t == 0 ? 2 : t == 1 ? 4 : 2;
                teamCounts[t] = Mathf.Clamp(savedTeams ? PlayerPrefs.GetInt("botmove.team." + t, fallback) : fallback, 0, MaximumBots);
            }
        }
        void OnDestroy() { Clear(); if (Active == this) Active = null; }
        void OnApplicationQuit() { WriteLog(); }
        void Update()
        {
            if (failed) return;
            try { Tick(Mathf.Min(Time.deltaTime, .1f)); }
            catch (Exception e)
            {
                // A bot fault must never take the game with it. Three strikes and the bots stay off for this run.
                Debug.LogWarning("R26 BOTMOVE fault: " + e); try { Clear(); } catch (Exception) { bots.Clear(); }
                if (++failures >= 3) { failed = true; Debug.LogWarning("R26 BOTMOVE disabled for this run"); }
            }
        }
        void Tick(float dt)
        {
            float now = Time.realtimeSinceStartup;
            if (now >= nextMarker)
            {
                nextMarker = now + 3; markerCount = 0;
                markerMode = "";
                if (File.Exists(markerPath))
                {
                    // "<count> [zombie|guns[:weapon]]", for example "6 zombie" or "4 guns:fal".
                    string[] words = File.ReadAllText(markerPath).Trim().Split(new[] { ' ', '\n', '\t', '\r' }, StringSplitOptions.RemoveEmptyEntries);
                    if (words.Length == 0 || !int.TryParse(words[0], NumberStyles.Integer, C, out markerCount) || markerCount <= 0) markerCount = 4;
                    markerMode = words.Length > 1 ? words[1] : "guns";
                }
            }
            if (loop == null) { if (now < nextFind) return; nextFind = now + 1; loop = FindAnyObjectByType<R23PlayableLoop>(); if (loop == null) return; }
            var lobby = loop.LanSession == null ? null : loop.LanSession.Lobby;
            bool offline = lobby == null;
            bool hosting = lobby != null && lobby.State == R24LanLobbyState.Hosting;
            onlineHost = hosting;
            SyncBotMode(lobby);
            if (hosting) SyncOnlineRoster(lobby, now);
            bool waveMatch = IsWaveMatch;
            int configuredTeams = EffectiveTeamCount();
            wanted = waveMatch ? (hosting ? Mathf.Clamp(lobby.HostBotCount, 0, MaximumBots) : MaximumBots) : (hosting ? lobby.HostBotCount : MatchCount(configuredTeams));
            if(offline && loop.MatchActive && !waveMatch)loop.OfflineScores?.ConfigureBots(MatchBotTeams(loop.LocalMatchTeam,loop.ActualMatchRules.Teams),loop.MatchClock);
            bool worldLive = loop.BotMoveWorldLive && loop.Rig != null && loop.Rig.Head != null &&
                (!hosting || (lobby.SelectedMap != null && lobby.SelectedMap.Active && !lobby.SelectedMap.Cancelled && lobby.HostSpawnWorldReady));
            if (wanted == 0 || (!offline && !hosting) || !worldLive) { if (bots.Count > 0 || pendingSpawn!=null) { WriteLog(); Clear(); } else if (!waveMatch && waveTracker.Active) ResetWaveRuntime(); return; }
            if(dt<=0)return; // Pausing a frame must retain the live roster, its health and its ghosts.
            long targetEpoch = hosting ? lobby.Epoch : loop.MatchEpoch;
            int targetRound = hosting ? lobby.SelectedMap.Round : loop.MatchRound;
            if(world==null||boundMap!=loop.Map.MapId||boundHash!=loop.Map.ManifestSha256||boundEpoch!=targetEpoch||boundRound!=targetRound||boundBoosts!=BoostRevision)
                {bool keepWaves=world!=null&&boundMap==loop.Map.MapId&&boundEpoch==targetEpoch&&boundRound==targetRound;WriteLog();Clear(keepWaves);Bind(targetEpoch,targetRound);}
            if(offline && loop.ActualMatchRules!=null&&!loop.MatchActive){DiscardRounds();return;}
            if(hosting && lobby.RoundCountdown>0)return;
            if (waveMatch)
            {
                wanted = PrepareWaveTick(hosting ? lobby : null, targetEpoch, targetRound);
                if (offline) SyncOfflineWaveScores();
            }
            else if (waveTracker.Active) ResetWaveRuntime();
            watch.Restart(); int queriesBefore = world.Queries;
            ApplyRules();
            if (bots.Count > 0 && EffectiveTeamCount() != lastOutfitTeams)
            {
                AssignRoundOutfits();
                for (int i = 0; i < bots.Count; i++) bots[i].Style = OutfitForBot(bots[i]);
            }
            RefreshHumans(hosting ? lobby : null);
            spawnCandidates=8;
            if (waveMatch)
            {
                StepWaveLifecycle(hosting ? lobby : null, now);
            }
            else
            {
                if (bots.Count < wanted && (pendingSpawn != null || now >= nextSpawn))
                {
                    int before = bots.Count;
                    Spawn();
                    // Stage successful local deployments on consecutive frames. Back off when a
                    // spawn site is blocked, and keep the host roster on its own pacing.
                    nextSpawn = offline && loop.MatchActive && bots.Count > before ? now : now + .35f;
                }
                while (bots.Count > wanted) Remove(bots.Count - 1);
            }
            nav.Advance(dt); nav.Tick(160,64);
            Vector3 player = Centre; runTime += dt; logTimer += dt; bool sample = logFolder != null && logTimer >= .1f; if (sample) logTimer = 0;
            StepWarpRam();
            CombatFrame(dt);
            var skyRoads = Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.Active;
            bool finished = hosting ? lobby.SelectedMap.Results : (loop.OfflineScores?.Finished == true);
            for (int i = 0; i < bots.Count; i++)
            {
                Bot bot = bots[i];
                if (hosting) { SpeedRoomStage.Roll(i, R26BotWorldUnity.U(bot.Body.Feet)); SyncOnlineBotState(lobby, bot); SpeedRoomStage.Cut(); }
                if (finished) { if (hosting) PublishOnlineBot(lobby, bot); else Present(bot); continue; }
                if (!bot.Dead && Frozen(bot)) { if (hosting) PublishOnlineBot(lobby, bot); else Present(bot); continue; }   // 0.3.0 HOLD MUSIC
                if (DrivePuppet(bot, dt)) { if (hosting) PublishOnlineBot(lobby, bot); else Present(bot); continue; }   // 0.3.0: a boss
                if (HasCombatBody) { if (!CombatThink(bot, dt)) { if (hosting) PublishOnlineBot(lobby, bot); else Present(bot); continue; } } else Think(bot, player, dt);
                ApplySquadGoal(bot);
                if (!bot.Dead)
                {
                    PrioritizeSquadOrder(bot);
                    bot.Body.Boosts = world.Boosts; bot.Body.Roads = hosting ? null : skyRoads;   // sky roads are not networked: guests would see bots ride air
                    bot.Pilot.Tick(dt);
                    BoostFx(bot);
                    CheckMatchFall(bot); ComeInside(bot);
                }
                if (hosting) PublishOnlineBot(lobby, bot); else Present(bot);
                float speed = bot.Body.Velocity.Length; if (speed > bot.MaxSpeed) bot.MaxSpeed = speed; bot.SpeedSum += speed; bot.Samples++;
                if (sample) Sample(bot, speed);
            }
            watch.Stop(); double ms = watch.Elapsed.TotalMilliseconds; tickMs += ms; if (ms > worstMs) worstMs = ms; tickFrames++; reportQueries += world.Queries - queriesBefore;
            if (now >= nextReport) Report(now);
            ChaseCamera(dt);
        }
        void PrioritizeSquadOrder(Bot bot)
        {
            var marks=loop.TeamMarks;
            bot.Pilot.OrderedGoal=bot.EscapingZone||bot.RescuingPlayer||bot.RescueTarget!=null||
                Allied(bot)&&marks!=null&&marks.Current!=null&&marks.Remaining>0;
        }
        float seekDelay;
        int boundBoosts = -1;
        int BoostRevision { get { var b = loop != null ? loop.SpeedBoosts : null; return b != null && b.Pads != null ? b.Pads.Revision : 0; } }
        // F2: what a bot took this frame flashes and sparks like the player's own boost.
        void BoostFx(Bot bot)
        {
            var system = loop.SpeedBoosts; var pads = system != null ? system.Pads : null; if (pads == null) return;
            var body = bot.Body; Vector3 dir = R26BotWorldUnity.U(body.Velocity.Normalized);
            if (body.JustBoosted) pads.BotTouched(body.BoostKind, body.BoostIndex, dir, system);
            if (body.JustPadded && body.LastPadIndex >= world.AuthoredPadCount) pads.BotTouched(3, body.LastPadIndex - world.AuthoredPadCount, dir, system);
        }
        void Bind(long epoch, int round)
        {
            deploymentBlockedAt = -1;
            nextSpawn = 0;
            seekDelay = loop.BotSearchDelay();
            boundMap=loop.Map.MapId;boundHash=loop.Map.ManifestSha256;boundRound=round;boundEpoch=epoch;
            // F2: SPEED's jump launchers join the route finder's pads; floor pads and rings go to the bodies.
            var speedPads = loop.SpeedBoosts != null ? loop.SpeedBoosts.Pads : null; boundBoosts = BoostRevision;
            world = new R26BotWorldUnity(); world.Bind(loop.Map, loop.JumpPads, speedPads); nav = NewNav(loop.Map, world); tuning = new R26BotTuning();
            string hash = loop.Map.ManifestSha256; bool hex = hash != null && hash.Length == 64; if (hex) foreach (char c in hash) hex &= c >= '0' && c <= '9' || c >= 'a' && c <= 'f';
            scene = hex ? "map:" + hash : "menu"; runTime = 0;
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BOTMOVE map {0}: nav {1} cells of {2:F1} m, pads {3}", loop.Map.MapId, nav.CellCount, nav.Cell, world.PadCount);
        }
        /// <summary>The route grid of a map: 6 m under open sky, finer and lined up with the doors in maps made of rooms.</summary>
        public static R26BotNav NewNav(World.R23PlayableMap map, IR26BotWorld world)
        {
            var g = map != null ? map.ForgeGameplay : null;
            return g != null && g.Close ? new R26BotNav(world, g.RouteCell, g.RouteOrigin) : new R26BotNav(world, 6);
        }
        // Bots play under the same movement rules as the player.
        void ApplyRules()
        {
            var rules = loop.ActualMatchRules; var settings = loop.UI == null ? null : loop.UI.Settings;
            float personal = settings == null ? 2.5f : settings.WalkMultiplier;
            tuning.WalkMultiplier = rules == null ? personal : Mathf.Min(1, personal) * rules.Walk; tuning.FlightMultiplier = 1;
            tuning.FlingPower = rules == null ? (settings == null ? 3 : settings.FlingPower) : rules.Fling; tuning.Jetpack = rules == null || rules.Jetpack;
        }
        void Spawn()
        {
            int index = bots.Count; R26Vec at;
            var bot=pendingSpawn;
            if(bot==null||bot.Index!=index)bot=new Bot{Index=index,Id="botmove/"+index,Name=BandName(index),Random=new R26BotRandom(index*7919+17+spawnAttempt++)};
            var random=bot.Random;
            var lobby = ActiveHostLobby;
            if (lobby != null)
            {
                if (IsWaveMatch) lobby.SpawnOrRespawnWaveBot(bot.Id);
                else lobby.SpawnHostBot(bot.Id);
                R24LanSpawn spawn;
                if (!lobby.TryReadSpawn(bot.Id, out spawn)) return;
                bot.LastSpawnRevision = spawn.Revision;
                bot.OnlineTeam = spawn.Team;
                at = bot.SpawnFeet = R26Vec.From(spawn.Feet);
            }
            else if (!SpawnSite(bot,out at)){
                pendingSpawn=bot.WarmupScan==null?null:bot;
                if (MatchActors && (loop.ArchiveWorldReady || !loop.Map.MapId.StartsWith("archive:", StringComparison.Ordinal)))
                {
                    if (deploymentBlockedAt < 0) deploymentBlockedAt = runTime;
                    if (runTime - deploymentBlockedAt >= 3)
                        loop.OfflineScores?.ReportBlockedDeployment(index, loop.MatchClock);
                }
                return;
            }
            pendingSpawn=null; deploymentBlockedAt = -1;
            bot.Body = new R26BotBody(tuning, world, feet => loop.Map.GroundSpeedMultiplier(R26BotWorldUnity.U(feet)) * bot.Pace); bot.Pilot = new R26BotPilot(bot.Body, world, nav, new R26BotSkill(), index * 104729 + 3);
            bot.Pilot.UseMatchFallFailsafe = MatchActors;
            bot.Pilot.Place(at + new R26Vec(0, .3f, 0), random.Range(-3.14f, 3.14f)); bot.Pilot.Goal = at; bot.GoalTimer = 0;
            if (index == 0) AssignRoundOutfits();
            if (night != null) CastNight(bot, nightDealt);
            bot.Style = OutfitForBot(bot); // Share one decoded outfit kit per team (or round in FFA).
            if (logFolder != null) bot.Path = new StringBuilder(1 << 16);
            if (lobby == null)
            {
                var go = new GameObject("R26 bot " + index); go.transform.SetParent(transform, false);
                bot.Avatar = go.AddComponent<R24LanRemoteAvatar>(); bot.Avatar.Initialize("botmove-" + index, BandName(index), loop.Rig.Head, Pose(bot));
            }
            bots.Add(bot); CombatSpawn(bot);
            if (lobby != null) { bot.NextNetPublish = 0; PublishOnlineBot(lobby, bot); }
        }
        int EffectiveTeamCount()
        {
            if (onlineHost) return Mathf.Clamp(OnlineConfiguredTeamCount(ActiveHostLobby), 0, MaximumTeams);
            var rules = loop == null ? null : (loop.ActualMatchRules ?? loop.OfflineMatchRules);
            return rules == null ? 0 : Mathf.Clamp(rules.Teams, 0, MaximumTeams);
        }

        int OutfitTeam(Bot bot)
        {
            if (onlineHost) return bot.OnlineTeam;
            var rules = loop == null ? null : (loop.ActualMatchRules ?? loop.OfflineMatchRules);
            if (rules != null && rules.Mode == "waves") return Match.R28WaveRules.BotTeam;
            int teams = EffectiveTeamCount();
            return teams <= 0 ? -1 : BotTeam(bot.Index, loop == null ? 0 : loop.LocalMatchTeam, teams);
        }

        void AssignRoundOutfits()
        {
            int mapHash = R26BotOutfits.DeterministicStringHash(boundMap);
            outfitSeed = mapHash ^ unchecked((int)(boundEpoch * 1103515245L)) ^ unchecked(boundRound * 265443576);
            lastOutfitTeams = EffectiveTeamCount();
        }

        int OutfitForBot(Bot bot)
        {
            int teams = EffectiveTeamCount();
            int team = OutfitTeam(bot);
            if (night != null && bot.NightIndex >= 0) return NightStyle(bot, team, teams);
            return modeName == "zombie" ? R26BotOutfits.PickStyle(outfitSeed, bot.Index, team, teams, true) : R26BotOutfits.PickNamed(outfitSeed, bot.Index, team, teams);
        }

        public string ReadBotGun(int index) { return index >= 0 && index < bots.Count ? bots[index].Gun ?? "" : ""; }
        public int ReadBotStyle(int index) { return index >= 0 && index < bots.Count ? bots[index].Style : -1; }
        public int ReadBotOutfitTeam(int index) { return index >= 0 && index < bots.Count ? OutfitTeam(bots[index]) : -1; }
        /// <summary>The body you see: the bots' own offline, the session's in a room.</summary>
        public R24LanRemoteAvatar ReadBotAvatar(int index)
        {
            if (index < 0 || index >= bots.Count) return null; var bot = bots[index]; R24LanRemoteAvatar view;
            if (bot.Avatar != null || !onlineHost || loop == null || loop.LanSession == null) return bot.Avatar;
            return loop.LanSession.TryReadRemoteAvatar(bot.Id, out view) ? view : null;
        }

        bool HasLiveKillstreakRoster => loop != null && loop.BotMoveWorldLive && world != null &&
            boundMap == loop.Map.MapId && boundHash == loop.Map.ManifestSha256 &&
            (onlineHost || (boundEpoch == loop.MatchEpoch && boundRound == loop.MatchRound));

        static bool LiveKillstreakTarget(Bot bot) => !bot.Dead && !bot.Downed &&
            bot.Body.Feet.IsFinite && bot.Body.Head.IsFinite && bot.Body.Velocity.IsFinite;

        public void CollectLiveTargets(List<SpeedTargetInfo> results)
        {
            results.Clear();
            if (!HasLiveKillstreakRoster) return;
            foreach (var bot in bots)
            {
                if (!LiveKillstreakTarget(bot) || Allied(bot)) continue;
                results.Add(new SpeedTargetInfo
                {
                    BotIndex = bot.Index,
                    Id = bot.Id,
                    Team = Team(bot),
                    Position = R26BotWorldUnity.U(bot.Body.Feet),
                    HeadPosition = R26BotWorldUnity.U(bot.Body.Head),
                    Velocity = R26BotWorldUnity.U(bot.Body.Velocity),
                    Alive = true,
                });
            }
        }

        public void CollectFlyingTrails(List<SpeedTrailSample> results)
        {
            results.Clear();
            if (!HasLiveKillstreakRoster) return;
            foreach (var bot in bots)
            {
                if (!LiveKillstreakTarget(bot)) continue;
                var b = bot.Body;
                if (bot.Puppet != null && bot.Puppet.Paints)
                {
                    // A hoverbike sprays its road out of the back.
                    Vector3 go = R26BotWorldUnity.U(b.Velocity), way = go.sqrMagnitude > .25f ? go.normalized : Vector3.forward, across = Vector3.Cross(Vector3.up, way); across = across.sqrMagnitude > .01f ? across.normalized : Vector3.right;
                    Vector3 tail = R26BotWorldUnity.U(b.Feet) - way * 1.3f, high = tail + Vector3.up; results.Add(new SpeedTrailSample { EmitterId = bot.Index + 1, Team = Team(bot), PatternId = bot.Index, PrimaryColor = bot.Puppet.RoadInk, AccentColor = bot.Puppet.RoadEdge, Feet = tail, LeftHand = high - across * 1.35f, RightHand = high + across * 1.35f, Velocity = go, Flying = true, Stretch = 1.6f, NoWing = true });
                    continue;
                }
                bool flying = !b.Grounded && b.Mode != R26BotMode.Climb && b.Mode != R26BotMode.Mantle &&
                    (b.Gliding || b.Mode == R26BotMode.Jet || b.Mode == R26BotMode.Dive || b.Velocity.Length > 7.5f) && (bot.Puppet == null || bot.Puppet.Gliding);
                if (!flying) continue;
                Vector3 feet = R26BotWorldUnity.U(b.Feet);
                Vector3 left = R26BotWorldUnity.U(b.HandWorld(0));
                Vector3 right = R26BotWorldUnity.U(b.HandWorld(1));
                Vector3 vel = R26BotWorldUnity.U(b.Velocity);
                // If bot arms are tucked during fast air/dive, project a natural wingspan perpendicular to travel
                if ((right - left).sqrMagnitude < 0.36f * 0.36f)
                {
                    Vector3 fwd = vel.sqrMagnitude > 0.25f ? vel.normalized : Vector3.forward;
                    Vector3 side = Vector3.Cross(Vector3.up, fwd);
                    if (side.sqrMagnitude < 0.01f) side = Vector3.right;
                    side.Normalize();
                    Vector3 mid = feet + Vector3.up * 1.15f;
                    left = mid - side * 0.65f;
                    right = mid + side * 0.65f;
                }
                int botTeam = Team(bot);
                int pat = bot.Personality != null ? bot.Personality.TrailPatternOverride : bot.Index;
                var trailStyle = Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.ResolveBot(bot.Index, botTeam, pat);
                results.Add(new SpeedTrailSample
                {
                    EmitterId = bot.Index + 1,
                    Team = botTeam,
                    PatternId = trailStyle.PatternId,
                    PrimaryColor = trailStyle.Primary,
                    AccentColor = trailStyle.Accent,
                    Feet = feet,
                    LeftHand = left,
                    RightHand = right,
                    Velocity = vel,
                    Flying = true,
                });
            }
        }

        bool SpawnSite(Bot bot,out R26Vec at,bool respawn=false)
        {
            if(DebugOverride&&(anchorGame||anchorFixed)&&!MatchActors)
                return GroundNear(Centre,bot.Random,8,24,out at);
            if(loop.ActualMatchRules==null && loop.Map.MapId.StartsWith("archive:",StringComparison.Ordinal))
            {
                at=R26Vec.Zero;
                if(!loop.ArchiveWorldReady||spawnCandidates==0)return false;
                if(bot.WarmupScan==null)bot.WarmupScan=R24LanSession.ScanBotWarmup(loop,bot.Id,bot.Index+1,SpawnRoster(bot));
                while(spawnCandidates>0){
                    spawnCandidates--;
                    if(!bot.WarmupScan.MoveNext()){bot.WarmupScan.Dispose();bot.WarmupScan=null;return false;}
                    var site=bot.WarmupScan.Current;if(site==null)continue;
                    bot.WarmupScan.Dispose();bot.WarmupScan=null;
                    if(!R24LanSession.BotWarmupStillSafe(loop,bot.Id,bot.Index+1,SpawnRoster(bot),site.Feet))return false;
                    at=bot.SpawnFeet=R26Vec.From(site.Feet);return true;
                }
                return false;
            }
            var members=SpawnRoster(bot);string actor=bot.Id;
            Float3 feet;
            bool accepted=R24LanSession.TryLocalPlayerSite(loop,actor,bot.Index+1,Team(bot),!respawn,members,out feet);
            if (!accepted && MatchActors && !respawn)
                accepted = R24LanSession.TryLocalPlayerSite(loop, actor, bot.Index + 1, Team(bot), false, members, out feet);
            at=R26Vec.From(feet);
            // Sparse Forge spawn lists can fill up before all six bots deploy.
            // Keep authored and safe respawn selection first, then fan out near a
            // loaded actor on the same side (any actor in free-for-all).
            if (!accepted && MatchActors && loop.Map.IsForge)
                accepted = ForgeBotFallback(bot, members, out at);
            if(accepted)bot.SpawnFeet=at;
            return accepted;
        }
        bool ForgeBotFallback(Bot bot, List<R24LanSession.SpawnParticipant> members, out R26Vec at)
        {
            int team = Team(bot);
            var bounds = loop.Map.Bounds;
            foreach (var member in members)
            {
                if (!member.Alive || !member.Position.HasValue || (team >= 0 && member.Team != team)) continue;
                var position = member.Position.Value;
                if (!GroundNear(new Vector3(position.X, position.Y, position.Z), bot.Random, 2, 9, out var site)) continue;
                var feet = R26BotWorldUnity.U(site);
                if (!bounds.Contains(feet) || loop.Map.IsBelowFallFailsafe(feet.y) ||
                    !loop.Map.SpawnClearsShell(feet + Vector3.up * .12f)) continue;
                if (loop.MatchZone != null && loop.MatchZone.TrySafeGoal(feet, feet, out _)) continue;
                bool occupied = false;
                foreach (var other in members)
                {
                    if (!other.Alive || !other.Position.HasValue) continue;
                    var nearby = other.Position.Value;
                    if ((feet - new Vector3(nearby.X, nearby.Y, nearby.Z)).sqrMagnitude < 2.25f)
                    {
                        occupied = true;
                        break;
                    }
                }
                if (occupied) continue;
                at = site;
                return true;
            }
            at = R26Vec.Zero;
            return false;
        }

        bool TryReplacementSite(Bot bot,out R26Vec at)
        {
            at=R26Vec.Zero;
            if(runTime<bot.NextSiteAttempt)return false;
            if(SpawnSite(bot,out at,true))return true;
            bot.NextSiteAttempt=runTime+.35f;
            return false;
        }
        internal void AppendSpawnRoster(List<R24LanSession.SpawnParticipant> members)
        {
            if (members == null) return;
            foreach (var bot in bots)
            {
                if (bot == null || bot.Body == null || !bot.Body.Feet.IsFinite) continue;
                members.Add(new R24LanSession.SpawnParticipant(bot.Id, Team(bot), F(R26BotWorldUnity.U(bot.Body.Feet)), F(R26BotWorldUnity.U(bot.SpawnFeet)), !bot.Dead));
            }
        }
        List<R24LanSession.SpawnParticipant> SpawnRoster(Bot bot)
        {
            var members=new List<R24LanSession.SpawnParticipant>();
            var human=loop.Rig.transform.position;
            members.Add(new R24LanSession.SpawnParticipant("player",loop.LocalMatchTeam,F(human),F(loop.Rig.LastDeploymentFeet),loop.Gameplay.Health>0,loop.Rig.CarrierActive));
            foreach(var other in bots)
            {
                if(other==bot)continue;
                members.Add(new R24LanSession.SpawnParticipant("botmove/"+other.Index,Team(other),F(R26BotWorldUnity.U(other.Body.Feet)),F(R26BotWorldUnity.U(other.SpawnFeet)),!other.Dead));
            }
            string actor=bot.Id;
            members.Add(new R24LanSession.SpawnParticipant(actor,Team(bot),null,null,true));
            return members;
        }
        // What the bots gather round: the player, or (rig option) the map's game spawn.
        Vector3 Centre { get { return anchorFixed ? loop.Map.transform.TransformPoint(anchorPoint) : anchorGame ? loop.Map.GameSpawn : loop.Rig.transform.position; } }
        // A standable spot at a random bearing and distance from a point.
        bool GroundNear(Vector3 centre, R26BotRandom random, float near, float far, out R26Vec ground)
        {
            ground = R26Vec.Zero;
            for (int attempt = 0; attempt < 8; attempt++)
            {
                float bearing = random.Range(0, 6.2832f), distance = random.Range(near, far); R26Vec over = R26BotWorldUnity.V(centre) + new R26Vec(Mathf.Sin(bearing) * distance, 3, Mathf.Cos(bearing) * distance); R26BotHit hit, head;
                if (!world.Ray(over, over - new R26Vec(0, 40, 0), out hit) || hit.Normal.Y < .75f) continue;
                if (world.Touching(hit.Point + new R26Vec(0, 1.2f, 0), .5f) || world.Ray(hit.Point + new R26Vec(0, .3f, 0), hit.Point + new R26Vec(0, 2.2f, 0), out head)) continue;
                ground = hit.Point; return true;
            }
            return false;
        }
        // Where the bot wants to be. For now: keep moving around the player, so its movement can be watched.
        void Think(Bot bot, Vector3 player, float dt)
        {
            bot.GoalTimer -= dt; R26Vec goal;
            // Trapped somewhere it cannot get out of: the bot's stuck respawn, to a fresh spot near the player.
            if (bot.Pilot.WantsRespawn) { if (TryReplacementSite(bot,out goal)) { bot.Pilot.Place(goal + new R26Vec(0, .3f, 0), bot.Body.Yaw); bot.GoalTimer = 0; } else return; }
            if (bot.GoalTimer > 0 && !bot.Pilot.Arrived && !bot.Pilot.NoRoute) return;
            if (GroundNear(player, bot.Random, 6, anchorGame || anchorFixed ? 110 : 45, out goal)) bot.Pilot.Goal = goal;
            bot.GoalTimer = bot.Random.Range(6, 14);
        }
        // 0.1.0 (playtest 2: "six bots flying around your head like a swarm of bees"): before a match is live
        // (lobby, warm-up, countdown) Think's goals followed the player. Now a bot keeps to its own spot: it wanders
        // 3-10 m round where it spawned, on foot, never takes a goal within LobbyStandoff of a person, and gives up a
        // goal a person has moved onto. Rig anchors (bots.anchor) keep Think. Match play never comes here.
        const float LobbyStandoff = 8f;
        void LobbyWander(Bot bot, float dt)
        {
            if (anchorGame || anchorFixed) { Think(bot, Centre, dt); return; }
            bot.Pilot.Skill.UseJetpack = false; bot.Pilot.ArriveRadius = 1.5f;
            bot.GoalTimer -= dt; R26Vec goal;
            if (bot.Pilot.WantsRespawn) { if (TryReplacementSite(bot, out goal)) { bot.Pilot.Place(goal + new R26Vec(0, .3f, 0), bot.Body.Yaw); bot.GoalTimer = 0; } else return; }
            bool crowded = runTime >= bot.LobbyRepick && NearHuman(R26BotWorldUnity.U(bot.Pilot.Goal), LobbyStandoff);
            if (bot.GoalTimer > 0 && !crowded && !bot.Pilot.NoRoute) return;
            bot.LobbyRepick = runTime + 1f; bot.Pilot.Goal = bot.Body.Feet;   // hold here unless a clear spot turns up
            Vector3 home = R26BotWorldUnity.U(bot.SpawnFeet);
            for (int attempt = 0; attempt < 3; attempt++)
                if (GroundNear(home, bot.Random, 3, 10, out goal) && !NearHuman(R26BotWorldUnity.U(goal), LobbyStandoff)) { bot.Pilot.Goal = goal; break; }
            bot.GoalTimer = bot.Random.Range(6, 14);
        }
        bool NearHuman(Vector3 point, float radius)
        {
            for (int i = 0; i < humans.Count; i++) if (humans[i].Alive && (humans[i].Feet - point).sqrMagnitude < radius * radius) return true;
            return false;
        }
        R24LanPose Pose(Bot bot)
        {
            R26BotBody body = bot.Body; Quaternion facing = Quaternion.Euler(0, body.Yaw * Mathf.Rad2Deg, 0); Vector3 feet = R26BotWorldUnity.U(body.Feet), velocity = Vector3.ClampMagnitude(R26BotWorldUnity.U(body.Velocity), 400);
            float flat = new Vector2(velocity.x, velocity.z).magnitude, pitch = Mathf.Clamp(-Mathf.Atan2(velocity.y, Mathf.Max(4, flat)) * Mathf.Rad2Deg * .5f, -30, 30);
            var root = new R24LanTransform(F(feet), Q(facing)); var head = new R24LanTransform(F(feet + Vector3.up * body.EyeHeight), Q(facing * Quaternion.Euler(pitch, 0, 0)));
            byte flags = (byte)(1 | 2 | 4 | (body.Grounded ? 8 : 0) | (body.Gliding ? 16 : 0) | (body.Jetting ? 32 : 0) | (Mounted(bot) ? 64 : 0) | (bot.Puppet != null && bot.Puppet.Diving ? 128 : 0));
            R24LanTransform leftHand = Hand(bot, 0, facing), rightHand = Hand(bot, 1, facing);
            PaddleHands(bot, facing, ref leftHand, ref rightHand);
            return new R24LanPose(scene, bot.Style, flags, root, head, leftHand, rightHand, F(velocity), body.GripLeft ? 1 : 0, body.GripRight ? 1 : 0);
        }
        // The glove art sits where the bot's hand is, pointing along its forearm.
        R24LanTransform Hand(Bot bot, int hand, Quaternion facing)
        {
            var body = bot.Body;
            Vector3 at = R26BotWorldUnity.U(body.HandWorld(hand)), shoulder = R26BotWorldUnity.U(body.Feet) + facing * R26BotWorldUnity.U(body.Shoulder(hand)), forearm = at - shoulder;
            Quaternion raw = forearm.sqrMagnitude > .01f ? Quaternion.LookRotation(forearm.normalized, facing * (hand == 0 ? Vector3.right : Vector3.left) * .6f + Vector3.up) : facing;
            var rotation=raw*R23TrackedGripPose.GloveLocalRotation(hand);
            bool holdingWeapon = hand == 1 && armed && !body.RightAnchored && !body.Gliding && !body.Jetting;
            if (hand == 1 && bot.Puppet != null)
            {
                // A boss points its right hand itself; without an aim the weapon hangs low.
                var hold = R23WeaponGripFit.ForProfile(GunOf(bot)); Vector3 way = bot.Puppet.Aim.sqrMagnitude > .001f ? bot.Puppet.Aim : facing * new Vector3(-.10f, -.28f, .95f);
                rotation = R23TrackedGripPose.SupportArtRotation(Quaternion.LookRotation(way, Mathf.Abs(way.normalized.y) > .97f ? facing * Vector3.back : Vector3.up) * Quaternion.AngleAxis(hold.PitchRadians * Mathf.Rad2Deg, Vector3.right), hand);
            }
            else if(hand==1 && bot.Pilot.FaceTarget)
            {
                Vector3 target = loop.Rig.Head.transform.position;
                if (bot.TargetBot != null) target = R26BotWorldUnity.U(bot.TargetBot.Body.Head);
                else if (bot.TargetHumanActor != null && TryFindHuman(bot.TargetHumanActor, out var hTarget)) target = hTarget.Head;
                else if (bot.TargetDrone != null && bot.TargetDrone.Alive) target = bot.TargetDrone.AimPoint + Vector3.up * .30f;
                var direction=target-Vector3.up*.3f-at;
                if(direction.sqrMagnitude>.001f)
                {
                    var fit=R23WeaponGripFit.ForProfile(GunOf(bot));
                    var grip=Quaternion.LookRotation(direction,Vector3.up)*Quaternion.AngleAxis(fit.PitchRadians*Mathf.Rad2Deg,Vector3.right);
                    rotation=R23TrackedGripPose.SupportArtRotation(grip,hand);
                }
            }
            else if(holdingWeapon)
            {
                // Keep the carried weapon upright in a natural low-ready pose whether
                // running or stopped, instead of falling through to forearm*GloveLocal
                // (which flips the weapon upside down when idle/stopped).
                var fit=modeName.Length!=0&&!MeleeBot(bot)?R23WeaponGripFit.ForProfile(GunOf(bot)):default(R23WeaponGripFit);
                var carry=facing*new Vector3(-.10f,-.28f,.95f);
                var grip=Quaternion.LookRotation(carry,Vector3.up)*Quaternion.AngleAxis(fit.PitchRadians*Mathf.Rad2Deg,Vector3.right);
                rotation=R23TrackedGripPose.SupportArtRotation(grip,hand);
                if(body.Grounded && bot.Pilot.Act==R26BotAct.Run && body.Velocity.FlatLength<.4f && !bot.Pilot.HoldRight)
                    at=R26BotWorldUnity.U(body.Feet)+facing*new Vector3(.23f,1.10f,.27f);
            }
            else if(body.Grounded && bot.Pilot.Act==R26BotAct.Run && !(hand==1 && bot.Pilot.HoldRight))
            {
                // Remote arm IK reads the glove mesh's +Z as the wrist-to-knuckle axis.
                // Follow the hanging forearm when stopped so WristBendLimit does not kink the elbow,
                // and pitch smoothly forward into the running swing as speed increases.
                float stride=Mathf.Clamp01(body.Velocity.FlatLength/2.5f);
                var restDir=forearm.sqrMagnitude>.01f?forearm.normalized:(facing*new Vector3(0,-.88f,.47f));
                var runDir=(facing*new Vector3(0,-.45f,.85f)).normalized;
                var fingers=Vector3.Slerp(restDir,runDir,stride);
                rotation=Quaternion.LookRotation(fingers,facing*(hand==0?Vector3.left:Vector3.right));
            }
            return new R24LanTransform(F(at), Q(rotation));
        }
        void Present(Bot bot)
        {
            if (bot.Avatar == null) return;
            if (!bot.Body.Feet.IsFinite)
            {
                bot.Avatar.SetVisible(false);
                return;
            }
            bool inMatch = loop.ActualMatchRules != null;
            bool ally = Allied(bot);
            var life = bot.Downed ? LifeState.Downed : bot.Dead ? LifeState.Dead : LifeState.Alive;
            bool showSilhouette = inMatch && ally && life == LifeState.Alive &&
                (!onlineHost || (ActiveHostLobby != null && R26TeamVisibility.Match(ActiveHostLobby) && ActiveHostLobby.SelectedMap.Rules.Teams > 0));
            // 1.0.4: in-match name and vitals (drawn through walls) only for living allies;
            // 1.0.5: in the pre-match lobby, show name tags for all bots so everyone is identifiable.
            bool showName = (!inMatch || ally) && life == LifeState.Alive;
            bool showBars = inMatch && ally && life == LifeState.Alive;
            bot.Avatar.ReceiveTeamVitals(showName, showBars, bot.Health, bot.Shield);
            bot.Avatar.ReceiveTeamSilhouette(ally ? Team(bot) : -1, showSilhouette);
            bot.Avatar.Receive(Pose(bot));
            bot.Avatar.ReceivePresentation(loop.Gameplay, bot.Equipment, life);
            bot.Avatar.SetVisible(R26TeamVisibility.ShowAvatar(loop.ActualMatchRules != null, ally, true, life));
            PresentBotPaddles(bot);
        }
        void Remove(int index) { Bot bot = bots[index]; LetGo(bot); bot.WarmupScan?.Dispose();CombatRemove(bot); if (bot.Avatar != null) Destroy(bot.Avatar.gameObject); bots.RemoveAt(index); }
        // keepWaves: a same-match rebind (e.g. boost pads rebuilt) keeps the WAVES run; its bots regrow for the current wave.
        void Clear(bool keepWaves = false) { if (!keepWaves) ResetWaveRuntime(); pendingSpawn?.WarmupScan?.Dispose();pendingSpawn=null;for (int i = bots.Count - 1; i >= 0; i--) Remove(i); world = null; nav = null; boundMap = null; if (chase != null) { Destroy(chase.gameObject); chase = null; } }
        void Report(float now)
        {
            nextReport = now + 10; if (tickFrames == 0) return; int flings = 0, stuck = 0, falls = 0, attempts = 0; double distance = 0;
            int respawns = 0; foreach (Bot bot in bots) { flings += bot.Pilot.FlingsLanded; attempts += bot.Pilot.FlingAttempts; stuck += bot.Pilot.StuckEvents; falls += bot.Pilot.Falls; respawns += bot.Pilot.Respawns; distance += bot.Body.DistanceMoved; }
            LastAverageMs = tickMs / tickFrames;
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BOTMOVE bots={0} t={1:F0}s cost avg {2:F3} ms/frame worst {3:F2} ms, {4:F1} physics queries/frame, nav {5}+{6} probes | distance {7:F0} m flings {8}/{9} stuck {10} falls {11} respawns {12} | mode {13}: shots {14} hits on player {15} damage to player {16:F0}, hits taken {17} deaths {18}, self-test {19}/{20}, player health {21:F0}",
                bots.Count, runTime, LastAverageMs, worstMs, reportQueries / (double)tickFrames, nav.CellQueries, nav.PassQueries, distance, flings, attempts, stuck, falls, respawns, armed ? modeName + (modeName == "guns" ? ":" + modeWeapon : "") : "none", ShotsFired, HitsOnPlayer, DamageToPlayer, HitsTaken, BotDeaths, SelfTestHits, SelfTestRays, loop.Gameplay == null ? 0 : loop.Gameplay.Health);
            tickMs = worstMs = 0; tickFrames = 0; reportQueries = 0;
        }
        // ---- rig evidence: bot paths in the simulator's format, and a chase camera ----
        void Sample(Bot bot, float speed)
        {
            R26Vec f = bot.Body.Feet, g = bot.Pilot.Goal;
            bot.Path.Append(runTime.ToString("F2", C)).Append(',').Append(f.X.ToString("F2", C)).Append(',').Append(f.Y.ToString("F2", C)).Append(',').Append(f.Z.ToString("F2", C)).Append(',').Append((int)bot.Body.Mode).Append(',').Append((int)bot.Pilot.Act).Append(',')
                .Append(speed.ToString("F2", C)).Append(',').Append(g.X.ToString("F1", C)).Append(',').Append(g.Y.ToString("F1", C)).Append(',').Append(g.Z.ToString("F1", C)).Append(',').Append(bot.Body.JetFuel.ToString("F2", C)).Append('\n');
        }
        void WriteLog()
        {
            if (logFolder == null || bots.Count == 0 || loop == null || loop.Map == null) return;
            try
            {
                Directory.CreateDirectory(logFolder); double distance = 0, ground = 0, air = 0, glide = 0, jet = 0, climb = 0, flingSpeed = 0; int stuck = 0, falls = 0, flings = 0, attempts = 0, respawns = 0; var per = new StringBuilder();
                for (int i = 0; i < bots.Count; i++)
                {
                    Bot b = bots[i]; R26BotPilot p = b.Pilot; File.WriteAllText(Path.Combine(logFolder, "path-" + i + ".csv"), "t,x,y,z,mode,act,speed,gx,gy,gz,fuel\n" + b.Path); File.WriteAllText(Path.Combine(logFolder, "events-" + i + ".txt"), "");
                    distance += p.Body.DistanceMoved; stuck += p.StuckEvents; falls += p.Falls; respawns += p.Respawns; flings += p.FlingsLanded; attempts += p.FlingAttempts; ground += p.GroundSeconds; air += p.AirSeconds; glide += p.GlideSeconds; jet += p.JetSeconds; climb += p.ClimbSeconds; flingSpeed += p.FlingSpeedSum;
                    per.Append("    {\"distance\": " + p.Body.DistanceMoved.ToString("F0", C) + ", \"meanSpeed\": " + (b.SpeedSum / Math.Max(1, b.Samples)).ToString("F2", C) + ", \"maxSpeed\": " + b.MaxSpeed.ToString("F1", C) + ", \"stuck\": " + p.StuckEvents + ", \"falls\": " + p.Falls + ", \"flings\": " + p.FlingsLanded + ", \"flingAttempts\": " + p.FlingAttempts + "}" + (i + 1 < bots.Count ? "," : "") + "\n");
                }
                double seconds = Math.Max(1, ground + air + glide + jet + climb), minutes = Math.Max(.01, bots.Count * runTime / 60.0); Bounds bounds = loop.Map.Bounds;
                File.WriteAllText(Path.Combine(logFolder, "metrics.json"), "{\n  \"map\": \"" + loop.Map.MapId + "\", \"title\": \"" + loop.Map.Title + " (in engine)\", \"bots\": " + bots.Count + ", \"minutes\": " + (runTime / 60).ToString("F2", C) + ", \"seed\": 0, \"options\": \"engine\",\n"
                    + "  \"boundsMin\": [" + bounds.min.x.ToString("F1", C) + ", " + bounds.min.y.ToString("F1", C) + ", " + bounds.min.z.ToString("F1", C) + "], \"boundsMax\": [" + bounds.max.x.ToString("F1", C) + ", " + bounds.max.y.ToString("F1", C) + ", " + bounds.max.z.ToString("F1", C) + "],\n"
                    + "  \"botTickMsPerFrame\": " + LastAverageMs.ToString("F4", C) + ",\n  \"perBot\": [\n" + per + "  ],\n  \"total\": {\"distance\": " + distance.ToString("F0", C) + ", \"metresPerMinute\": " + (distance / minutes).ToString("F0", C) + ", \"goals\": 0, \"timeouts\": 0, \"stuck\": " + stuck + ", \"stuckPerBotMinute\": " + (stuck / minutes).ToString("F3", C)
                    + ", \"falls\": " + falls + ", \"respawns\": " + respawns + ", \"flings\": " + flings + ", \"flingAttempts\": " + attempts + ", \"flingsPerMinute\": " + (flings / minutes).ToString("F2", C) + ", \"meanFlingSpeed\": " + (flings > 0 ? flingSpeed / flings : 0).ToString("F1", C)
                    + ",\n    \"share\": {\"ground\": " + (ground / seconds).ToString("F3", C) + ", \"air\": " + (air / seconds).ToString("F3", C) + ", \"glide\": " + (glide / seconds).ToString("F3", C) + ", \"jet\": " + (jet / seconds).ToString("F3", C) + ", \"climb\": " + (climb / seconds).ToString("F3", C) + "}}\n}\n");
            }
            catch (Exception e) { Debug.LogWarning("R26 BOTMOVE log not written: " + e.Message); }
        }
        void ChaseCamera(float dt)
        {
            if (cameraBot < 0 || UnityEngine.XR.XRSettings.isDeviceActive || bots.Count == 0) return;
            Bot bot = bots[Mathf.Min(cameraBot, bots.Count - 1)]; Vector3 feet = R26BotWorldUnity.U(bot.Body.Feet), velocity = R26BotWorldUnity.U(bot.Body.Velocity);
            if (chase == null)
            {
                var go = new GameObject("R26 bot chase camera"); go.transform.SetParent(transform, false); chase = go.AddComponent<Camera>(); chase.depth = 60; chase.nearClipPlane = .1f; chase.farClipPlane = 2500; chase.fieldOfView = 70;
                var view = loop.Rig.Head; chase.clearFlags = view.clearFlags; chase.backgroundColor = view.backgroundColor; chase.cullingMask = view.cullingMask | 1 << 10 | 1 << 18; chaseAt = feet - Vector3.forward * 7 + Vector3.up * 3;
            }
            Vector3 back = new Vector3(velocity.x, 0, velocity.z); back = back.sqrMagnitude > 4 ? -back.normalized : -(Quaternion.Euler(0, bot.Body.Yaw * Mathf.Rad2Deg, 0) * Vector3.forward);
            Vector3 want = feet + back * 7.5f + Vector3.up * 3.2f; RaycastHit hit; Vector3 chest = feet + Vector3.up * 1.2f;
            if (Physics.Linecast(chest, want, out hit, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) want = hit.point + (chest - want).normalized * .4f;
            chaseAt = Vector3.Lerp(chaseAt, want, 1 - Mathf.Exp(-4 * dt)); chase.transform.position = chaseAt; chase.transform.rotation = Quaternion.LookRotation(chest + Vector3.up * .4f - chaseAt, Vector3.up);
        }
        static Float3 F(Vector3 v) { return new Float3(v.x, v.y, v.z); }
        static R24LanRotation Q(Quaternion q) { q.Normalize(); return new R24LanRotation(q.x, q.y, q.z, q.w); }
    }
}
#endif
