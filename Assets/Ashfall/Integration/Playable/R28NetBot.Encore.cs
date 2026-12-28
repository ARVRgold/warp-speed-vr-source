#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using System.Text;
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;

// ENCORE online HARNESS (campaign/speed/encore-online/BRIEF.md): NetBot routine "encore".
//   -ashfallNetBotRoutine encore         every bot flies ENCORE like SkyjackSmoke's pro pilot and shoots rivals
//   -ashfallNetBotMembers N              host: start ENCORE for the room once N members are in (default 3)
//   -ashfallNetBotName NAME              player name for this process (rooms and the race roster read it)
//   -ashfallNetBotDuel FOLDER            pilots go for each other with the sword, and take pictures of every spin (0.5.6)
// Log lines (NetBot jsonl "detail" and Player.log):
//   ENCORE-MP-ROSTER seed= own= isHost= count= slots=slot:H|B:name:actor,...
//   ENCORE-MP t=<RaceTime> slot= progress= lap= place= clock=<world clock> utc=<unix s>   (1 Hz while racing)
//   ENCORE-MP-PEERS t= slot= peers=slot:progress:finish:age,...                          (1 Hz)
//   ENCORE-MP-EVT dir=send|recv kind= racer= target= id= t= val= acc=0|1 (Hit accept)     (every network event)
//   ENCORE-MP-RESULTS own= place= seconds= retries= laps= ... finishEvents=slot:s,... board=place:slot:name:finish|DNF:progress,...
// Online the board is the room's results board (R24LanSession.EncoreResults, sent by the host when the race ends) and
// events come from R24LanSession.EncoreEvent (NET, Networking/R28LanSession.Encore.cs). Offline the board is built here.
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        // Runtime equivalent of SkyjackSmoke.Drive: head yaw/pitch, jetpack (X = left primary), glide (Y = left
        // secondary), catapult stick-Y, plus right-hand aim and trigger for the cx4.
        public void NetBotSkyjackSample(float yaw, float pitch, bool jet, bool glide, float stickY,
            Quaternion? rightAim, float trigger, float seconds)
        {
            if (!R25NetBot.Requested || UnityEngine.XR.XRSettings.isDeviceActive)
                throw new InvalidOperationException("Netbot requires explicit opt-in and XR disabled");
            enabled = false;
            Tracking = SessionFocused = DisplayRunning = true;
            Paused = false;
            TraversalInputAllowed = true;
            var head = Head.transform;
            head.localPosition = new Vector3(0f, 1.7f, 0f);
            head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(transform.eulerAngles.y, yaw), 0f);
            var look = head.rotation;
            Left.SetPositionAndRotation(head.position + look * new Vector3(-.19f, -.24f, .34f), look);
            Right.SetPositionAndRotation(head.position + look * new Vector3(.17f, -.20f, .38f), rightAim ?? look);
            LeftInput = new HandSample { Tracked = true, Primary = jet, Secondary = glide, StickY = stickY, Position = F(transform.InverseTransformPoint(Left.position)) };
            RightInput = new HandSample { Tracked = true, Trigger = trigger, Position = F(transform.InverseTransformPoint(Right.position)) };
            LeftAimTracked = RightAimTracked = true;
            LeftAimPosition = Left.position; RightAimPosition = Right.position;
            LeftAimRotation = Left.rotation; RightAimRotation = Right.rotation;
            if (UseSourceHeadHull && !CarrierActive) SynchronizeSourceHead();
            if (Calibration != null) Calibration.Tick(true, true, false, seconds);
            var sample = R23InputProjection.Sample(true, true, F(transform.InverseTransformPoint(head.position)), LeftInput, RightInput,
                MotionPaused, PrimaryHand, ReservePrimaryMarkTurn, gripSprint);
            Advance(sample, seconds);
            TickHeadRecovery();
            Physics.SyncTransforms();
        }
    }

    public sealed partial class R25NetBot
    {
        int encoreTargetMembers = 3;
        bool encoreGatePriority = true; // -ashfallNetBotEncoreSmokePilot true: exactly SkyjackSmoke's rule
        bool encoreStartRequested, encoreLoggedRoomCode;
        bool encoreSawRace, encoreCompleted, encoreLoggedResults, encoreRaceEnded, encoreReturned;
        float encoreHostReadyAt = -1, encoreFinishedAt = -1, encoreEndedAt = -1;
        float encoreNextLog, encoreNextLobbyLog, encoreNextPedal, encoreNextEquip;
        float encoreNeutralTimer;
        // Last frame's flight, for the respawn diagnostic.
        bool encoreWasDodging; float encoreGoalDist, encoreLineDist, encoreSpeed, encoreFuel, encoreAboveLine;
        int encoreRetries, encorePassed = -1, encoreChasing = -1, encoreTriedLap;
        int encoreLapsCompleted, encoreLastPlace = 6, encoreSwings, encorePedals;
        float encoreLastSeconds, encoreMinFuel = 1f;
        float encoreWedged, encoreNextWedgeLog;
        readonly HashSet<int> encoreTriedGold = new HashSet<int>();
        uint encoreSeed = 13371337u;
        SkyjackRun encoreRun;
        ISkyjackNet encoreNet;
        bool encoreEventsHooked;
        int encoreFrames; float encoreFramesSince = -1, encoreMaxDt;
        // World clock sampled at the end of the frame that animated it (LateUpdate), with its UTC: read in Update it is a
        // frame old, and a frame hitch then looks like a clock offset.
        float encoreClock = float.NaN; double encoreClockUtc;

        void LateUpdate()
        {
            if (routine != "encore" || closed || root == null || root.Heist == null) return;
            encoreClock = ReadWorldClock(root.Heist, encoreNet);
            encoreClockUtc = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0;
        }
        int encoreSent, encoreReceived, encoreOwnSlot, encoreGold, encoreHits, encoreHitsTaken;
        float encoreResultsAt = -1;
        readonly Dictionary<int, float> encoreFinishes = new Dictionary<int, float>();
        readonly List<(int slot, string name, float finish, float progress)> encoreBoard = new List<(int, string, float, float)>();
        static FieldInfo encoreWorldField;
        static bool encoreReflectionInit;

        bool ReadEncoreOptions()
        {
            if (routine != "encore") return true;
            string m = Arg("-ashfallNetBotMembers");
            if (m.Length > 0 && (!Int32.TryParse(m, NumberStyles.Integer, CultureInfo.InvariantCulture, out encoreTargetMembers) ||
                                 encoreTargetMembers < 1 || encoreTargetMembers > 8))
                return false;
            encoreGatePriority = Arg("-ashfallNetBotEncoreSmokePilot") != "true";
            string name = Arg("-ashfallNetBotName");
            if (name.Length > 0 && !R26PlayerName.Set(name)) return false;
            if (Arg("-ashfallNetBotSeconds").Length == 0 && Arg("-ashfallNetBotMinutes").Length == 0) duration = 540f;
            if (Arg("-ashfallNetBotFps").Length == 0) { QualitySettings.vSyncCount = 0; Application.targetFrameRate = 72; }
            encoreSeed = unchecked((uint)Guid.NewGuid().GetHashCode()) | 1u;
            return true;
        }

        void StartEncoreSolo()
        {
            root.UI.ClearMatchSelection();
            root.Gameplay.NotifyFocus(true);
            root.StartSkyjack();
            Write("encore-solo-start", "heist=" + (root.Heist != null));
        }

        // Host: NET's room start (Networking/R28LanSession.Encore.cs); false while the room cannot start a race yet.
        bool TryStartOnlineEncore()
        {
            var track = SkyjackCourses.Find(Arg("-ashfallNetBotTrack")); if (track != null) SkyjackCourses.Selected = track; // default: what the career has selected
            bool ok = root.LanSession.StartEncoreForRoom();
            LogEncore("encore-host-start", "ENCORE-MP-START ok=" + (ok ? 1 : 0) + " notice=" + Token(root.UI.RoomNotice));
            return ok;
        }

        void LogEncore(string kind, string line)
        {
            Write(kind, line);
        }

        static string Inv(float v, string fmt = "F3") => v.ToString(fmt, CultureInfo.InvariantCulture);
        static string Inv(double v, string fmt = "F3") => v.ToString(fmt, CultureInfo.InvariantCulture);
        static string Token(string s) => string.IsNullOrEmpty(s) ? "-" : s.Replace(' ', '_').Replace(',', '_').Replace(':', '_').Replace('=', '_');

        float EncoreRandom()
        {
            encoreSeed ^= encoreSeed << 13; encoreSeed ^= encoreSeed >> 17; encoreSeed ^= encoreSeed << 5;
            return (encoreSeed & 0xffffu) / 65535f;
        }

        static void EnsureEncoreReflection()
        {
            if (encoreReflectionInit) return;
            encoreReflectionInit = true;
            const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
            encoreWorldField = typeof(SkyjackRun).GetField("world", F);
        }

        float ReadWorldClock(SkyjackRun run, ISkyjackNet net)
        {
            EnsureEncoreReflection();
            var world = run != null && encoreWorldField != null ? encoreWorldField.GetValue(run) as SkyjackWorld : null;
            if (world != null) return world.Clock;
            return float.NaN;
        }

        void OnEncoreNetEvent(bool sent, SkyjackNetEvent e)
        {
            if (sent) encoreSent++; else encoreReceived++;
            if (e.Kind == SkyjackNetEventKind.Finish && e.Racer != 255) encoreFinishes[e.Racer] = e.Value;
            LogEncore("encore-mp-evt", "ENCORE-MP-EVT dir=" + (sent ? "send" : "recv") + " kind=" + e.Kind + " racer=" + e.Racer +
                " target=" + e.Target + " id=" + e.Id + " t=" + Inv(e.Time) + " val=" + Inv(e.Value) +
                " acc=" + (e.Kind == SkyjackNetEventKind.Hit && e.Dir.y == 1 ? 1 : 0)); // Hit: claim (Dir 0) or accept (Dir.y 1)
        }

        void BindEncoreRun(SkyjackRun run, float now)
        {
            encoreRun = run;
            encoreNet = root.LanSession != null ? root.LanSession.EncoreNet : null;
            encoreOwnSlot = encoreNet != null ? encoreNet.OwnSlot : 0;
            encoreSawRace = true;
            encoreCompleted = encoreLoggedResults = encoreRaceEnded = encoreReturned = false;
            encoreFinishedAt = encoreEndedAt = encoreResultsAt = -1;
            encoreRetries = run.Retries;
            encorePassed = encoreChasing = -1;
            encoreTriedLap = 0;
            encoreTriedGold.Clear();
            encoreFinishes.Clear();
            encoreNeutralTimer = .14f;
            encoreNextPedal = 0f;
            encoreNextLog = encoreNextEquip = now;
            encoreMinFuel = 1f;
            encoreSwings = encorePedals = 0;
            played = true;
            if (playBegan < 0) { playBegan = now; origin = root.Rig.transform.position; if (probe != null) probe.PlayBegan = now; }
            if (encoreNet == null && mode != "solo") Write("encore-offline-race", "a race started without the room's net");
            LogEncoreRoster(encoreNet, run);
        }

        void LogEncoreRoster(ISkyjackNet net, SkyjackRun run)
        {
            var sb = new StringBuilder();
            if (net != null && net.Roster != null)
            {
                var r = net.Roster;
                sb.Append("ENCORE-MP-ROSTER seed=").Append(net.Seed).Append(" own=").Append(net.OwnSlot)
                  .Append(" isHost=").Append(net.IsHost ? 1 : 0).Append(" count=").Append(r.Count).Append(" slots=");
                for (int i = 0; i < r.Count; i++)
                {
                    if (i > 0) sb.Append(',');
                    sb.Append(r[i].Slot).Append(':').Append(r[i].Human ? 'H' : 'B').Append(':').Append(Token(r[i].Name)).Append(':').Append(Token(r[i].Actor));
                }
            }
            else
            {
                sb.Append("ENCORE-MP-ROSTER seed=0 own=0 isHost=1 count=").Append(1 + run.RivalCount).Append(" slots=0:H:YOU:-");
                for (int i = 0; i < run.RivalCount; i++) sb.Append(',').Append(i + 1).Append(":B:").Append(Token(run.RivalName(i))).Append(":-");
            }
            LogEncore("encore-mp-roster", sb.ToString());
        }

        // Progress of another racer as this member sees it: the room's latest state, else (host bots, offline rivals) the
        // local race. Offline, slot i+1 is rival i.
        bool EncoreRacer(SkyjackRun run, ISkyjackNet net, byte slot, out float progress, out float finish, out double age)
        {
            progress = finish = -1; age = 0;
            if (net != null)
            {
                SkyjackNetRacerState st;
                if (net.TryReadRacer(slot, out st, out age)) { progress = st.Progress; finish = st.Finish; return true; }
                return false;
            }
            int i = slot - 1;
            if (run == null || i < 0 || i >= run.RivalCount) return false;
            progress = run.RivalProgress(i); finish = run.RivalFinish(i); return true;
        }

        void LogEncoreTick(SkyjackRun run, ISkyjackNet net)
        {
            double raceTime = net != null ? net.RaceTime : run.Seconds;
            int own = net != null ? net.OwnSlot : 0;
            double utc = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0;
            float realNow = Time.realtimeSinceStartup, fps = encoreFramesSince > 0 && realNow > encoreFramesSince ? encoreFrames / (realNow - encoreFramesSince) : 0;
            encoreFrames = 0; encoreFramesSince = realNow;
            float maxDt = encoreMaxDt; encoreMaxDt = 0;
            LogEncore("encore-mp", "ENCORE-MP t=" + Inv(raceTime) + " slot=" + own + " progress=" + Inv(run.Progress, "F1") +
                " lap=" + run.Lap + " place=" + run.Place + " clock=" + Inv(encoreClock) + " clockUtc=" + Inv(encoreClockUtc) + " utc=" + Inv(utc) +
                " racing=" + (run.Racing ? 1 : 0) + " complete=" + (run.Complete ? 1 : 0) + " fps=" + Inv(fps, "F0") + " maxDt=" + Inv(maxDt, "F3") +
                " v=" + Inv(root.Rig.MotionVelocity.magnitude, "F1"));
            var peers = new StringBuilder("ENCORE-MP-PEERS t=").Append(Inv(raceTime)).Append(" slot=").Append(own).Append(" peers=");
            int count = net != null && net.Roster != null ? net.Roster.Count : 1 + run.RivalCount;
            bool any = false;
            for (int i = 0; i < count; i++)
            {
                byte slot = net != null ? net.Roster[i].Slot : (byte)i;
                if (slot == own) continue;
                if (any) peers.Append(',');
                any = true;
                float p, f; double age;
                if (EncoreRacer(run, net, slot, out p, out f, out age))
                    peers.Append(slot).Append(':').Append(Inv(p, "F1")).Append(':').Append(Inv(f, "F2")).Append(':').Append(Inv(age, "F2"));
                else peers.Append(slot).Append(":na:na:na");
            }
            LogEncore("encore-mp-peers", peers.ToString());
        }

        // Results board as this member knows it: finishers by their Finish events (sent and received; the racer's owner
        // decides the time), the rest by progress (DNF).
        void BuildEncoreBoard(SkyjackRun run, ISkyjackNet net)
        {
            encoreBoard.Clear();
            int own = net != null ? net.OwnSlot : 0;
            int count = net != null && net.Roster != null ? net.Roster.Count : 1 + (run != null ? run.RivalCount : 0);
            for (int i = 0; i < count; i++)
            {
                int slot = net != null ? net.Roster[i].Slot : i;
                string name = net != null ? net.Roster[i].Name : i == 0 ? "YOU" : run.RivalName(i - 1);
                float progress = -64, finish = -1, f; double age;
                if (slot == own) { if (run != null) { progress = run.Progress; if (run.Complete) finish = run.Seconds; } }
                else if (EncoreRacer(run, net, (byte)slot, out progress, out f, out age)) finish = f;
                float evt;
                if (net != null) finish = encoreFinishes.TryGetValue(slot, out evt) ? evt : slot == own ? finish : -1;
                encoreBoard.Add((slot, name, finish, progress));
            }
            encoreBoard.Sort((a, b) =>
            {
                bool af = a.finish >= 0, bf = b.finish >= 0;
                if (af && bf) { int c = a.finish.CompareTo(b.finish); return c != 0 ? c : a.slot.CompareTo(b.slot); }
                if (af != bf) return af ? -1 : 1;
                int p = b.progress.CompareTo(a.progress);
                return p != 0 ? p : a.slot.CompareTo(b.slot);
            });
        }

        // Online: the room's board (host's, identical everywhere by design); offline or when the room has none, our own.
        bool RoomEncoreBoard()
        {
            var results = root.LanSession != null ? root.LanSession.EncoreResults : null;
            if (results == null || results.Length == 0) return false;
            encoreBoard.Clear();
            foreach (var r in results) encoreBoard.Add((r.Slot, r.Name, r.Finish, r.Progress));
            return true;
        }

        void LogEncoreResults(SkyjackRun run, ISkyjackNet net, string why)
        {
            if (encoreLoggedResults) return;
            encoreLoggedResults = true;
            encoreResultsAt = Time.realtimeSinceStartup;
            bool room = mode != "solo" && RoomEncoreBoard();
            if (!room) BuildEncoreBoard(run, net);
            int own = encoreOwnSlot, place = encoreLastPlace;
            for (int i = 0; i < encoreBoard.Count; i++) if (encoreBoard[i].slot == own) { place = i + 1; break; }
            var sb = new StringBuilder("ENCORE-MP-RESULTS own=").Append(own).Append(" why=").Append(why).Append(" place=").Append(place)
                .Append(" seconds=").Append(Inv(encoreLastSeconds)).Append(" retries=").Append(encoreRetries)
                .Append(" laps=").Append(encoreLapsCompleted).Append(" gold=").Append(encoreGold)
                .Append(" swings=").Append(encoreSwings).Append(" pedals=").Append(encorePedals)
                .Append(" hits=").Append(encoreHits).Append(" hitsTaken=").Append(encoreHitsTaken)
                .Append(" minFuel=").Append(Inv(encoreMinFuel, "F2"));
            sb.Append(" sent=").Append(encoreSent).Append(" recv=").Append(encoreReceived).Append(" boardSource=").Append(room ? "room" : "local");
            sb.Append(" finishEvents=");
            bool first = true;
            foreach (var kv in encoreFinishes) { if (!first) sb.Append(','); first = false; sb.Append(kv.Key).Append(':').Append(Inv(kv.Value)); }
            if (first) sb.Append('-');
            sb.Append(" count=").Append(encoreBoard.Count).Append(" board=");
            for (int i = 0; i < encoreBoard.Count; i++)
            {
                if (i > 0) sb.Append(',');
                var row = encoreBoard[i];
                sb.Append(i + 1).Append(':').Append(row.slot).Append(':').Append(Token(row.name)).Append(':')
                  .Append(row.finish >= 0 ? Inv(row.finish) : "DNF").Append(':').Append(Inv(row.progress, "F1"));
            }
            LogEncore("encore-mp-results", sb.ToString());
        }

        void TickEncore(float now, float dt)
        {
            var lobby = root.LanSession != null ? root.LanSession.Lobby : null;
            bool live = lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected);
            if (mode == "host" && !encoreLoggedRoomCode && root.LanSession != null && !string.IsNullOrEmpty(root.LanSession.OnlineCode))
            {
                encoreLoggedRoomCode = true;
                LogEncore("encore-mp-room", "ENCORE-MP-ROOM code=" + root.LanSession.OnlineCode);
            }
            // Humans only: a host room also lists its BOTMOVE shooter bots ("botmove/N") as members; ENCORE skips them.
            int humans = 0;
            if (live) foreach (var member in lobby.Members) if (!R24LanLobby.IsBotActor(member.Actor)) humans++;
            if (live && humans > 1)
            {
                connected = true;
                if (lobby.OwnActor != admittedActor) { admittedActor = lobby.OwnActor; admittedJoins++; Write("admitted", "humans=" + humans + " members=" + lobby.Members.Length); }
            }

            // Host: start ENCORE for the room once the target number of humans has been in the room for 2 s.
            if (mode == "host" && live && root.Heist == null && !encoreStartRequested)
            {
                int needed = alone ? 1 : encoreTargetMembers;
                if (humans < needed) encoreHostReadyAt = -1;
                else if (encoreHostReadyAt < 0) { encoreHostReadyAt = now; Write("encore-room-ready", "humans=" + humans + "/" + needed + " members=" + lobby.Members.Length); }
                else if (now - encoreHostReadyAt >= 2f)
                {
                    if (TryStartOnlineEncore()) encoreStartRequested = true;
                    else encoreHostReadyAt = now + 3f; // retry every 5 s
                }
            }

            if (!encoreEventsHooked && root.LanSession != null) { root.LanSession.EncoreEvent += OnEncoreNetEvent; encoreEventsHooked = true; }
            var run = root.Heist;
            if (run != null && !ReferenceEquals(run, encoreRun)) BindEncoreRun(run, now);
            // ReferenceEquals: the closed race's SkyjackRun is destroyed, and a destroyed Unity object compares equal to null.
            if (!ReferenceEquals(encoreRun, null) && run == null)
            {
                encoreReturned = true;
                Write("encore-returned", "race closed; lobby=" + (lobby == null ? "none" : lobby.State.ToString()) + " results=" + encoreLoggedResults);
                encoreRun = null;
                if (mode == "solo") LogEncoreResults(null, null, "left-race");
            }

            if (run != null)
            {
                var net = encoreNet;
                encoreFrames++; encoreMaxDt = Mathf.Max(encoreMaxDt, Time.unscaledDeltaTime);
                DriveEncorePilot(run, net, now, dt);
                encoreLapsCompleted = run.LapSeconds.Length;
                encoreLastPlace = run.Place;
                encoreLastSeconds = run.Seconds;
                encoreGold = run.Gold; encoreHits = run.HitsOnRivals; encoreHitsTaken = run.HitsTakenFromRivals;
                if (now >= encoreNextLog) { encoreNextLog = now + 1f; LogEncoreTick(run, net); }
                if (net != null && run.Racing && roomShots < 6 && run.Seconds > 9f + roomShots * 17f) ClubShoot("friend-flies-" + roomShots++);
                if (run.Complete && !encoreCompleted)
                {
                    encoreCompleted = true; encoreFinishedAt = now;
                    Write("encore-finished", "seconds=" + Inv(run.Seconds) + " place=" + run.Place + " laps=" + run.LapSeconds.Length + " retries=" + run.Retries);
                    LogEncoreTick(run, net);
                    if (mode == "solo") LogEncoreResults(run, null, "finished");
                }
            }
            else
            {
                // Waiting in the room lobby: keep a tracked, standing rig so presence and the room stay healthy.
                Vector3 head = root.Rig.transform.position + Vector3.up * 1.7f;
                Vector3 left = head + root.Rig.transform.rotation * new Vector3(-.32f, -.35f, .35f);
                Vector3 right = head + root.Rig.transform.rotation * new Vector3(.32f, -.35f, .35f);
                root.Rig.NetBotSample(Vector2.zero, 1.7f, left, right, root.Rig.transform.rotation, 0f, 0f, dt, 0f);
                if (now >= encoreNextLobbyLog) { encoreNextLobbyLog = now + 2f; Observe(); }
            }

            // Online: the host ended the race and the room's board arrived (in the race, or already back in the room lobby:
            // a guest's race closes ~8 s after its own finish while the host still runs the bots for the others).
            if (mode != "solo" && encoreSawRace && !encoreLoggedResults && root.LanSession.EncoreResults.Length > 0)
            {
                encoreRaceEnded = true; encoreEndedAt = now;
                if (run != null) LogEncoreTick(run, encoreNet);
                LogEncoreResults(run, encoreNet, "ended");
            }

            // Done: results logged and the race closed back to the room (or a grace period passed: solo 2 s after the
            // finish, online 15 s after the board arrived while the room returns to its lobby).
            if (encoreLoggedResults && (encoreReturned || mode == "solo" && encoreFinishedAt > 0 && now - encoreFinishedAt >= 2f ||
                                        encoreResultsAt > 0 && now - encoreResultsAt >= 15f))
            {
                Finish(null);
                return;
            }
            if (now - began >= duration)
            {
                if (encoreSawRace) LogEncoreResults(encoreRun, encoreNet, "timeout");
                Finish("encore-timeout");
            }
        }

        string duelFolder; float duelNext, duelNextOwn; int duelShots, duelOwnShots;
        // A friend is posed after everything else: the picture waits for the end of the frame.
        System.Collections.IEnumerator DuelLater(SkyjackRun run, int n)
        {
            yield return new WaitForEndOfFrame(); if (run == null || !run.NearestFriend(out Vector3 at, out Vector3 going, out float rolling)) yield break;
            Vector3 way = going.sqrMagnitude > 4f ? going.normalized : root.Rig.Head.transform.forward; DuelPicture("friend", n, at + way * 3.4f + Vector3.up * .9f, at - Vector3.up * .3f, rolling);
        }
        void DuelPicture(string what, int n, Vector3 from, Vector3 at, float spin)
        {
            var camera = new GameObject("Duel picture").AddComponent<Camera>(); camera.CopyFrom(root.Rig.Head); camera.stereoTargetEye = StereoTargetEyeMask.None; camera.fieldOfView = 80f;
            camera.transform.SetPositionAndRotation(from, Quaternion.LookRotation(at - from, Vector3.up));
            var rt = RenderTexture.GetTemporary(900, 700, 24); var was = RenderTexture.active; camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt;
            var p = new Texture2D(900, 700, TextureFormat.RGB24, false); p.ReadPixels(new Rect(0, 0, 900, 700), 0, 0); p.Apply();
            System.IO.Directory.CreateDirectory(duelFolder);
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(duelFolder, Arg("-ashfallNetBotName") + "-" + what + "-" + n.ToString("00") + "-" + spin.ToString("000") + ".png"), p.EncodeToPNG());
            RenderTexture.active = was; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); UnityEngine.Object.Destroy(p); UnityEngine.Object.Destroy(camera.gameObject);
        }

        // SkyjackSmoke's pro pilot (v0.2.6: ~95 s laps, every gold ring, hazards read with a 46 m look-ahead, jets
        // below 54 m/s) on the real rig; it swings its blade at whoever is beside it and stomps every pedal it holds (0.5.5).
        void DriveEncorePilot(SkyjackRun run, ISkyjackNet net, float now, float dt)
        {
            if (run.Passed != encorePassed || run.Retries != encoreRetries)
            {
                if (run.Retries != encoreRetries)
                {
                    Write("encore-respawn", "ring=" + run.Passed + " lap=" + run.Lap + " t=" + Inv(run.Seconds, "F2") + " dodging=" + encoreWasDodging +
                        " goal=" + Inv(encoreGoalDist, "F1") + " offLine=" + Inv(encoreLineDist, "F1") + " aboveLine=" + Inv(encoreAboveLine, "F1") +
                        " v=" + Inv(encoreSpeed, "F1") + " fuel=" + Inv(encoreFuel, "F2") + " chasingGold=" + encoreChasing);
                    encoreNeutralTimer = .14f; encoreChasing = -1;
                }
                encoreRetries = run.Retries; encorePassed = run.Passed;
                Write("encore-ring", "ring=" + encorePassed + " lap=" + run.Lap + " place=" + run.Place + " retry=" + encoreRetries + " t=" + Inv(run.Seconds, "F2"));
            }
            if (!root.Gameplay.HasWeapon && now >= encoreNextEquip) { encoreNextEquip = now + .5f; root.NetBotEquipOwned(Speed.SpeedStartingLoadout.RaceBlade); }

            Vector3 eye = root.Rig.Head.transform.position, vel = root.Rig.MotionVelocity, d;
            bool dodging = false;
            if (!run.Racing || !run.Airborne) d = run.Goal - eye;
            else
            {
                d = run.PilotAim(46f, out dodging) - eye;
                Vector3 g = run.Goal - eye;
                // SkyjackSmoke aims at the ring inside 30 m unless dodging. Its dodge line on the turn south after the
                // chicane (ring 16) left the pilot 30 m wide 30 m before the ring (harness run solo-2), too late to
                // recover. A bonk costs speed, a missed ring a respawn: while dodging, the ring wins inside 70 m.
                if (g.magnitude < 30f && !dodging || encoreGatePriority && dodging && g.magnitude < 70f) d = g;
            }
            if (run.Lap != encoreTriedLap) { encoreTriedGold.Clear(); encoreTriedLap = run.Lap; }
            if (run.Airborne && !dodging)
                for (int k = 0; k < run.GoldCount; k++)
                {
                    Vector3 to = run.GoldCentre(k) - eye;
                    if (!run.GoldUsedThisLap(k) && (encoreChasing == k || !encoreTriedGold.Contains(k)) && to.magnitude < 90f &&
                        (run.Goal - eye).magnitude > to.magnitude + 5f && Vector3.Dot(to.normalized, vel.normalized) > .35f)
                    { d = to; encoreTriedGold.Add(k); encoreChasing = k; break; }
                }
            float pace = 54f;
            if (duelFolder == null) duelFolder = Arg("-ashfallNetBotDuel");
            if (duelFolder.Length > 0 && run.Racing && run.Airborne)
            {
                bool friend = run.NearestFriend(out Vector3 at, out Vector3 going, out float rolling); Vector3 to = at - eye; float ahead = Vector3.Dot(to, run.Facing);
                if (friend && !dodging && to.magnitude < 45f && ahead > -3f && (run.Goal - eye).magnitude > 24f) d = to + going * .25f;
                if (friend && Mathf.Abs(ahead) < 160f) pace = ahead > 4f ? 62f : ahead < -4f ? 38f : 48f;
                if (friend && rolling > 60f && to.magnitude < 40f && now >= duelNext && duelShots < 14) { duelNext = now + .12f; duelShots++; StartCoroutine(DuelLater(run, duelShots)); }
                if (run.Spinning > 60f && now >= duelNextOwn && duelOwnShots < 14) { duelNextOwn = now + .12f; duelOwnShots++; Vector3 f = root.Rig.Head.transform.forward; int n = duelOwnShots; DuelPicture("mine", n, eye, eye + f, run.Spinning); DuelPicture("behind", n, eye - f * 5f + Vector3.up * 1f, eye, run.Spinning); }
            }
            float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            float pitch = Mathf.Clamp(Mathf.Atan2(d.y, Mathf.Max(14f, new Vector2(d.x, d.z).magnitude)) * Mathf.Rad2Deg + 2.3f, -40f, 36f);
            bool jet = false, glide = false;
            float stickY = 0f;
            if (!run.Racing) { encoreNeutralTimer = .14f; pitch = 0; }
            else if (encoreNeutralTimer > 0f) { encoreNeutralTimer -= dt; pitch = 0; }
            else if (!run.Airborne) { stickY = 1f; pitch = 0; }
            else { jet = vel.magnitude < pace; glide = true; }

            if (run.Racing && run.Airborne && !run.Complete)
            {
                if (run.TrySwing()) encoreSwings++;
                if (!string.IsNullOrEmpty(run.HeldPedal) && run.Seconds >= encoreNextPedal) { encoreNextPedal = run.Seconds + 3f; encorePedals++; run.UsePedal(false); }
            }
            root.Rig.NetBotSkyjackSample(yaw, pitch, jet, glide, stickY, null, 0f, dt);
            // Stopped dead in open air: say what is touching the rig, so a wall that should not be there has a name.
            encoreWedged = run.Racing && run.Airborne && !run.Complete && vel.magnitude < 10f ? encoreWedged + dt : 0f;
            if (encoreWedged > .5f && now >= encoreNextWedgeLog)
            {
                encoreNextWedgeLog = now + 1f; var touching = new List<string>();
                foreach (var c in Physics.OverlapSphere(eye - Vector3.up * .8f, 2.6f, ~0, QueryTriggerInteraction.Collide))
                {
                    if (c.transform.IsChildOf(root.Rig.transform)) continue;
                    string path = c.name; for (var up = c.transform.parent; up != null; up = up.parent) path = up.name + "/" + path;
                    touching.Add(path + (c.isTrigger ? " (trigger)" : "")); if (touching.Count >= 8) break;
                }
                Write("encore-wedged", "ring=" + run.Passed + " at=" + eye.ToString("F1") + " race=" + (eye - run.transform.position).ToString("F1") + " v=" + vel.ToString("F1") + " fuel=" + Inv(root.Rig.JetpackFuel, "F2") +
                    " glide=" + root.Rig.ButtonGlideActive + " held=" + root.Rig.BeingGrappled + " touching=" + (touching.Count > 0 ? string.Join(" | ", touching.ToArray()) : "nothing"));
            }
            encoreWasDodging = dodging; encoreGoalDist = (run.Goal - eye).magnitude; encoreSpeed = vel.magnitude; encoreFuel = root.Rig.JetpackFuel;
            Vector3 line = run.Ahead(0) - eye; encoreLineDist = line.magnitude; encoreAboveLine = -line.y;
            if (run.Airborne) encoreMinFuel = Mathf.Min(encoreMinFuel, root.Rig.JetpackFuel);
            moved |= Vector3.ProjectOnPlane(root.Rig.transform.position - origin, Vector3.up).magnitude > .5f;
        }

        // Nearest racer ahead within 4..110 m: local rivals (bots or puppets) and, online, remote humans' latest states.
        void FinishEncoreChecks(List<string> pass, List<string> fail)
        {
            if (encoreEventsHooked && root != null && root.LanSession != null) { root.LanSession.EncoreEvent -= OnEncoreNetEvent; encoreEventsHooked = false; }
            if (mode != "solo" && !alone) Check(pass, fail, "room-connected", connected);
            Check(pass, fail, "race-started", encoreSawRace);
            Check(pass, fail, "movement", moved);
            Check(pass, fail, "results-logged", encoreLoggedResults);
            Check(pass, fail, "race-completed", encoreCompleted);
            Check(pass, fail, "three-laps", encoreLapsCompleted >= 3);
            Check(pass, fail, "no-respawns", encoreRetries == 0);
            Check(pass, fail, "fought", encoreSwings + encorePedals > 0);
            if (mode != "solo") { Check(pass, fail, "room-board", encoreRaceEnded); Check(pass, fail, "events-seen", encoreSent > 0 && encoreReceived > 0); }
        }
    }
}
#endif
