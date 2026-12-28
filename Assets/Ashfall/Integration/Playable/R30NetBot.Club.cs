#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// The scripted player's evening with friends (0.3.0 spec 6), for tools/encore-mp.sh --routine club: the host waits for everybody,
    /// then plays a MIXTAPE (-ashfallNetBotShow "tape:R|soundhole;B|forge:screamline;...") or one match ("match:bootleg:forge:screamline",
    /// "match:waves:forge:amp-sky"); everybody flies, holds the tape, and writes down what their own headset says about it.
    /// </summary>
    public sealed partial class R25NetBot
    {
        string clubShow = "", clubState = "", clubStage = "", clubFinal = ""; float clubNext, clubReadyAt = -1, clubDoneAt = -1, clubEquip, clubPicture; int clubShots, clubMost, clubSongs = -1; float clubHop, clubPosterAt = -1, clubHelpAt, clubBossAt = -1; float nightHelpAt; int nightHelpWave = -1, nightWaves, nightSeen = -1, nightPicks, nightCleared, nightDeaths; bool nightBoss, nightMirror, nightEnded; string nightHeld = "", nightLives = ""; bool clubBegun, clubSawTape, clubTape, clubRace, clubMatch, clubCarried, clubFriendCarried, clubAllBooked, clubNight; float clubTurn, clubFree, clubStillAt; Vector3 clubStill, clubWay; readonly HashSet<string> clubSeen = new HashSet<string>();

        float clubLiveAt;
        void TickClub(float now, float dt)
        {
            var session = root.LanSession; var lobby = session == null ? null : session.Lobby; bool live = lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected); int humans = 0;
            if (live) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) humans++; if (humans > 1) { connected = true; presence |= SpeedRoom.Friends > 0; }
            if (clubShow.Length == 0) { clubShow = Arg("-ashfallNetBotShow"); if (clubShow.Length == 0) clubShow = "tape:B|forge:screamline;L|forge:amp-sky|low_gravity;F|forge:screamline"; int.TryParse(Arg("-ashfallNetBotMembers"), NumberStyles.Integer, CultureInfo.InvariantCulture, out encoreTargetMembers); float limit; if (float.TryParse(Arg("-ashfallNetBotSongSeconds"), NumberStyles.Float, CultureInfo.InvariantCulture, out limit)) SpeedRoomTape.SongSeconds = limit; }
            var stage = session == null ? R26RoomStage.None : session.Room.Stage; if (stage.ToString() != clubStage) { clubStage = stage.ToString(); Write("club-stage", clubStage + " " + (lobby == null ? "" : lobby.MapId)); }

            if (mode == "host" && live && !clubBegun) { if (humans < Mathf.Max(1, encoreTargetMembers) || stage != R26RoomStage.Lobby) clubReadyAt = -1; else if (clubReadyAt < 0) clubReadyAt = now; else if (now - clubReadyAt > 4f) clubBegun = ClubBegin(); }
            if (mode == "host" && clubBegun && clubShow.StartsWith("match:", StringComparison.Ordinal) && stage == R26RoomStage.FreeRoam && lobby.WarmupPlayersPlaced && !session.Room.Busy && !clubMatch && now > clubReadyAt) { clubReadyAt = now + 4f; session.RouteRoundRequest(ClubRules()); }

            // What this headset knows.
            if (SpeedRoomTape.On) { clubTape = true; var t = SpeedRoomTape.Tape; if (t.Done != clubSongs) { clubSongs = t.Done; Write("club-sheet", ClubTable()); if (t.Done > 0) ClubPicture("sheet" + t.Done, 1.4f); else ClubPicture("newtape", 1.4f); } if (t.Over) { clubAllBooked = true; clubFinal = ClubTable(); } }
            var bootleg = SpeedBootleg.Active; if (bootleg != null) { clubSawTape = true; if (SpeedBootleg.Yours) clubCarried = true; else if (bootleg.Holder != null && !R24LanLobby.IsBotActor(bootleg.Holder)) clubFriendCarried = true; clubMost = Mathf.Max(clubMost, bootleg.Carried); }
            if (now >= clubNext) { clubNext = now + 2f; string s = (SpeedRoomTape.On ? SpeedRoomTape.State : "-") + " | " + (bootleg == null ? "-" : bootleg.State) + " | v=" + root.Rig.MotionVelocity.magnitude.ToString("0", CultureInfo.InvariantCulture) + " at " + root.Rig.FeetWorld.ToString("F0") + " hp=" + root.Gameplay.Health.ToString("0", CultureInfo.InvariantCulture); if (s != clubState) { clubState = s; Write("club", s); } }

            var run = root.Heist; R23VRRig.NetBotFlies = run == null && stage == R26RoomStage.Match;
            if (run != null) { clubRace = true; if (!ReferenceEquals(run, encoreRun)) BindEncoreRun(run, now); if (!run.Complete) DriveEncorePilot(run, encoreNet, now, dt); else ClubStand(dt); if (run.Racing && run.Airborne) ClubOnce("race", 9f); }
            else if (stage == R26RoomStage.Match) { clubMatch = played = true; ClubFight(now, dt, lobby, bootleg); }
            else ClubStand(dt);
            TickNight(now, lobby, stage);
            if (clubPicture > 0 && now >= clubPicture) { clubPicture = 0; ClubShoot(clubName); }

            bool over = clubAllBooked && clubTape || clubShow.StartsWith("match:", StringComparison.Ordinal) && clubMatch && stage != R26RoomStage.Match && stage != R26RoomStage.Starting; if (over && clubDoneAt < 0) { clubDoneAt = now; ClubPicture("end", 5f); }
            if (clubDoneAt > 0 && now - clubDoneAt > (mode == "host" ? 16f : 13f)) Finish(null); else if (now - began >= duration) Finish("club-timeout"); if (live) clubLiveAt = now; else if (connected && clubLiveAt > 0f && now - clubLiveAt > 8f && clubDoneAt < 0) Finish("club-lost-the-room");
        }

        bool ClubBegin()
        {
            Write("club-begin", clubShow); if (clubShow.StartsWith("tape:", StringComparison.Ordinal)) { var t = Mixtape.Read(clubShow.Substring(5)); bool ok = t != null && SpeedRoomTape.Begin(t); if (!ok) Finish("club-tape-refused"); return true; }
            root.LanSession.RouteRoundRequest(ClubRules()); clubReadyAt = Time.realtimeSinceStartup + 4f; return true;
        }
        R24PlayableMatchRules ClubRules()
        {
            var night = Arg("-ashfallNetBotNight").Split(','); int seed, volume; if (night.Length == 3 && int.TryParse(night[0], out seed) && int.TryParse(night[1], out volume) && int.TryParse(night[2], out nightWaves)) { SpeedNight.NextSeed = seed; SpeedNight.NextVolume = volume; }
            var bits = clubShow.Split(new[] { ':' }, 3); var r = R24PlayableMatchRules.ForPreset(bits[1], bits[2]); foreach (var rule in NetBotRuleOverrides()) r = r.With(rule.Key, rule.Value); return SpeedRoomTape.SongSeconds > 0 && r.TimeLimit > 0 ? r.With("time_limit", SpeedRoomTape.SongSeconds) : r;
        }
        static string ClubTable() { string s = ""; foreach (var p in SpeedRoomTape.Tape.Table()) { s += (s.Length > 0 ? ", " : "") + p.Rank + " " + p.Name + " " + p.Total + " ("; foreach (int at in p.Places) s += at + " "; s = s.TrimEnd() + ")"; } return s; }

        // Only in the desktop game (R41NetBot.Match.cs); the headset's code leaves the calls out.
        partial void NightGun(string gun, float now, float dt, R24LanLobby lobby, ref bool done); partial void NightThings(float now, R24LanLobby lobby, bool last);

        void ClubStand(float dt)
        {
            Vector3 head = root.Rig.transform.position + Vector3.up * 1.7f; Quaternion face = root.Rig.transform.rotation; root.Rig.NetBotSample(Vector2.zero, 1.7f, head + face * new Vector3(-.32f, -.35f, .35f), head + face * new Vector3(.32f, -.35f, .35f), face, 0f, 0f, dt, 0f);
        }
        /// <summary>Flies: round the map with the tape in its hand, towards the tape without it, towards the nearest enemy where there is none.</summary>
        void ClubFight(float now, float dt, R24LanLobby lobby, SpeedBootleg bootleg)
        {
            // -ashfallNetBotGun shirtgun: that one out of what we own, and what it throws is written down as in R41NetBot.Match.cs.
            string only = Arg("-ashfallNetBotGun"); bool done = false; if (only.Length > 0) { NightGun(only, now, dt, lobby, ref done); if (done) return; }
            else if (!root.Gameplay.HasWeapon && now >= clubEquip) { clubEquip = now + .5f; root.NetBotEquipOwned(Speed.SpeedStartingLoadout.RaceBlade); }
            Vector3 me = root.Rig.FeetWorld, goal; bool shoot = false; var b = root.Map.Bounds; float far = Mathf.Min(55f, Mathf.Min(b.extents.x, b.extents.z) * .5f), high = Mathf.Min(b.max.y + 6f, me.y + 60f);
            if (bootleg != null && !SpeedBootleg.Yours) goal = bootleg.At;
            else if (bootleg != null) { Vector3 off = me - b.center; off.y = 0; clubTurn = Mathf.Atan2(off.x, off.z) + .55f; goal = new Vector3(b.center.x, high, b.center.z) + new Vector3(Mathf.Sin(clubTurn), 0, Mathf.Cos(clubTurn)) * far; if (Physics.Raycast(new Vector3(me.x, b.max.y + 50f, me.z), Vector3.down, out var roof, 400f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) goal.y = roof.point.y + 14f; }
            else
            {
                goal = me + root.Rig.transform.forward * 6f; float best = 1e9f; int own = -1; foreach (var m in lobby.Members) if (m.Actor == lobby.OwnActor) own = m.Team; bool teams = lobby.SelectedMap != null && lobby.SelectedMap.Rules != null && lobby.SelectedMap.Rules.Teams > 0;
                foreach (var m in lobby.Members) { if (m.Actor == lobby.OwnActor || teams && m.Team == own) continue; R24LanPoseSnapshot p; if (!lobby.TryReadPresence(m.Actor, out p) || !p.Pose.Tracked) continue; Vector3 at = new Vector3(p.Pose.Root.Position.X, p.Pose.Root.Position.Y, p.Pose.Root.Position.Z); float d = Vector3.Distance(at, me); if (d < best) { best = d; goal = at + Vector3.up * 1.2f; } } shoot = best < 60f;
            }
            Vector3 head = root.Rig.transform.position + Vector3.up * 1.7f, to = goal - head; Quaternion flat = root.Rig.transform.rotation, aim = to.sqrMagnitude > .1f ? Quaternion.LookRotation(to) : flat; Vector3 have = root.Rig.MotionVelocity, want = to.normalized * (shoot ? 14f : 29f); if (shoot && to.magnitude < 12f) want = Vector3.Cross(Vector3.up, to.normalized) * 12f;
            want = ClubSteer(now, head, want);
            // From a standstill the floor eats small pushes: one jump, then fly.
            if (root.Rig.Supported && have.magnitude < 4f && now >= clubHop) { clubHop = now + .5f; SpeedModifierBus.RaiseVelocityImpulse((Vector3.up + want.normalized * .6f).normalized, 14f); have = root.Rig.MotionVelocity; }
            if ((want - have).sqrMagnitude > .01f) SpeedModifierBus.RaiseVelocityImpulse((want - have).normalized, Mathf.Min((want - have).magnitude, 60f * dt)); Vector3 right = head + aim * new Vector3(.22f, -.12f, .5f);
            root.Rig.NetBotSample(Vector2.up * .6f, 1.7f, head + flat * new Vector3(-.32f, -.35f, .35f), right, aim, 0f, shoot && now % 1.2f < .5f ? 1f : 0f, dt, 0f);
            if (bootleg != null && SpeedBootleg.Yours) ClubOnce("holding", 2f); else if (bootleg != null && bootleg.Holder != null && !R24LanLobby.IsBotActor(bootleg.Holder)) ClubOnce("friend-holds", 1.5f); ClubOnce("match" + Math.Max(0, clubSongs), 14f);
        }

        /// <summary>An ALL-NIGHTER in the room: takes posters, helps the shooting along so the evening moves, and writes down what this headset sees.</summary>
        void TickNight(float now, R24LanLobby lobby, R26RoomStage stage)
        {
            var n = SpeedNight.Active; if (n == null || lobby == null) return; clubNight = true; nightMirror = n.Mirror;
            if (SpeedPosters.Open) { if (clubPosterAt < 0) { clubPosterAt = now; ClubOnce("posters", .9f); } else if (now - clubPosterAt > 2.4f + (mode == "host" ? 0f : 1.3f)) { clubPosterAt = -1; SpeedPosters.Current.Take(UnityEngine.Random.Range(0, SpeedPosters.Current.Count)); } } else clubPosterAt = -1;
            nightPicks = Mathf.Max(nightPicks, n.PicksDone); nightCleared = Mathf.Max(nightCleared, root.WavesCleared); if (n.HeldLine() != nightHeld) { nightHeld = n.HeldLine(); Write("night-hand", nightHeld); }
            if (n.WaveSeen != nightSeen) { nightSeen = n.WaveSeen; var w = n.Plan.Wave(Mathf.Max(1, nightSeen)); Write("night-wave", nightSeen + " " + w.Title + " total=" + w.Total + " guest=" + (w.Guest ?? "-") + " volume=" + n.Volume + " players=" + n.Plan.Players); if (nightSeen > 0) ClubOnce("wave" + nightSeen, 5f); }
            NightThings(now, lobby, false);
            string lives = root.WaveLivesRemaining + "/" + root.WaveMaxLives; if (lives != nightLives) { nightLives = lives; Write("night-lives", lives); }
            Vector3 boss; bool there = n.BossPlace(out boss); if (there) { if (!nightBoss) Write("night-boss", "seen at " + boss.ToString("F0")); nightBoss = true; ClubOnce("boss" + nightSeen, 3.5f); ClubOnce("boss-later" + nightSeen, 12f); }
            if (stage != R26RoomStage.Match || now < clubHelpAt) return; clubHelpAt = now + 1.1f; Write("night", n.RoomLine() + " | " + SpeedRoomStage.Report());
            var bots = BotMove.R26BotRuntime.Active; Vector3 me = root.Rig.FeetWorld; string near = null; float best = 1e9f; Vector3 at = Vector3.zero;
            foreach (var m in lobby.Members) { R24LanHealthState h; R24LanPoseSnapshot p; if (!R24LanLobby.IsBotActor(m.Actor) || !lobby.TryReadHealth(m.Actor, out h) || h.Life != Ashfall.Modules.HealthStates.LifeState.Alive || !lobby.TryReadPresence(m.Actor, out p)) continue; var f = p.Pose.Root.Position; float d = Vector3.Distance(new Vector3(f.X, f.Y, f.Z), me); if (d < best) { best = d; near = m.Actor; at = new Vector3(f.X, f.Y + 1f, f.Z); } }
            // With -ashfallNetBotGun the weapon has a wave to itself for 40 seconds.
            if (n.WaveSeen != nightHelpWave) { nightHelpWave = n.WaveSeen; nightHelpAt = now + (Arg("-ashfallNetBotGun").Length > 0 ? 40f : 0f); }
            if (near != null && now >= nightHelpAt) SpeedRoomPlay.Hit(near, 75f, at, Vector3.up * 6f);
            if (mode != "host") return;
            // Nobody scripted can bait a boss into an amp: after a while the host takes a piece off it.
            if (there && bots != null) { if (clubBossAt < 0) clubBossAt = now; else if (now - clubBossAt > 16f) { clubBossAt = now - 9f; for (int i = 0; i < bots.BodyCount; i++) if (bots.PuppetOf(i) is Speed.Boss.SpeedBoss && bots.ReadHealth(i) > 0f) { bots.PuppetLose(i, 260f); break; } } } else clubBossAt = -1;
            // Hearts for everybody, but not all the way: somebody should fall now and then.
            if (nightSeen % 3 != 0) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) lobby.HostGain(m.Actor, 12f, 12f);
            if (nightWaves > 0 && root.WavesCleared >= nightWaves && !nightEnded) { nightEnded = true; Write("night-end", "after " + root.WavesCleared); lobby.HostFinishMatchWithCelebration(); }
        }

        /// <summary>Over or round what is in the way; out of a corner after a second and a half in it.</summary>
        Vector3 ClubSteer(float now, Vector3 head, Vector3 want)
        {
            Vector3 chest = head - Vector3.up * .6f; float pace = Mathf.Max(8f, want.magnitude);
            if ((head - clubStill).sqrMagnitude > 9f) { clubStill = head; clubStillAt = now; }
            else if (now - clubStillAt > 1.5f) { clubStillAt = now; clubFree = now + 1.6f; float best = -1f; for (int i = 0; i < 14; i++) { Vector3 d = i == 0 ? Vector3.up : Quaternion.Euler(-(i % 2 == 0 ? 55f : 15f), i * 51f, 0) * Vector3.forward; float open = ClubOpen(chest, d, 40f) + (d.y > .5f ? 6f : 0f); if (open > best) { best = open; clubWay = d; } } }
            if (now < clubFree) return clubWay * Mathf.Min(pace, 20f);
            Vector3 way = want / Mathf.Max(.01f, want.magnitude); if (want.sqrMagnitude < 1f || ClubOpen(chest, way, 14f) >= 14f) return want;
            float clear = -1f; Vector3 take = way; for (int i = 0; i < 9; i++) { Vector3 d = i < 3 ? Vector3.Slerp(way, Vector3.up, .3f + i * .3f) : (Quaternion.Euler(0, (i % 2 == 0 ? 1 : -1) * (25f + (i - 3) / 2 * 30f), 0) * way + Vector3.up * .15f).normalized; float open = ClubOpen(chest, d, 14f) - i * .4f; if (open > clear) { clear = open; take = d; } }
            return take * pace;
        }
        static float ClubOpen(Vector3 from, Vector3 way, float far) { RaycastHit hit; return Physics.SphereCast(from, .45f, way, out hit, far, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ? hit.distance : far; }

        // ---- pictures of what this headset sees
        string clubName;
        void ClubOnce(string name, float wait) { if (clubPicture <= 0 && clubSeen.Add(name)) ClubPicture(name, wait); }
        void ClubPicture(string name, float wait) { clubName = name; clubPicture = Time.realtimeSinceStartup + wait; }
        void ClubShoot(string name)
        {
            var h = root.Rig.Head.transform; Quaternion had = h.rotation; var wall = root.Lobby != null && root.Lobby.Visible ? root.UI.WallForPictures : null; Vector3 look = Vector3.zero; var bootleg = SpeedBootleg.Active;
            if (wall != null) look = wall.position; else if (name == "friend-holds" && bootleg != null) look = bootleg.At + Vector3.up; else if (name.StartsWith("boss", StringComparison.Ordinal) && SpeedNight.Active != null) { Vector3 b; if (SpeedNight.Active.BossPlace(out b)) look = b + Vector3.up; } else if (name.StartsWith("friend-flies", StringComparison.Ordinal) && root.Heist != null) { Vector3 b; if (root.Heist.TestFriend(h.position, out b)) look = b; } if (look != Vector3.zero && (look - h.position).sqrMagnitude > .1f) h.rotation = Quaternion.LookRotation(look - h.position);
            Capture(clubShots++); h.rotation = had; Write("club-picture", (clubShots - 1) + " " + name);
        }

        void FinishClubChecks(List<string> pass, List<string> fail)
        {
            Check(pass, fail, "second-member", connected); Check(pass, fail, "friends-known", presence); Write("club-final", clubFinal); Write("club-numbers", "carried=" + clubCarried + " friendCarried=" + clubFriendCarried + " most=" + clubMost + " race=" + clubRace + " match=" + clubMatch + " songs=" + clubSongs);
            if (clubShow.StartsWith("tape:", StringComparison.Ordinal)) { Check(pass, fail, "tape-on-the-wall", clubTape); Check(pass, fail, "every-song-booked", clubAllBooked); if (clubShow.Contains("R|")) Check(pass, fail, "raced", clubRace); } else Check(pass, fail, "match-played", clubMatch);
            if (clubShow.StartsWith("match:waves", StringComparison.Ordinal))
            {
                Check(pass, fail, "night-in-the-room", clubNight); Check(pass, fail, "night-on-the-right-side", nightMirror == (mode != "host")); Check(pass, fail, "waves-cleared", nightCleared >= Mathf.Max(1, nightWaves)); Check(pass, fail, "own-riffs", nightPicks >= Mathf.Max(1, nightWaves)); Check(pass, fail, "met-the-guest", nightBoss || nightWaves < 2);
                NightThings(0f, root.LanSession == null ? null : root.LanSession.Lobby, true);
                Write("night-final", "cleared=" + nightCleared + " picks=" + nightPicks + " held=" + nightHeld + " boss=" + nightBoss + " " + SpeedRoomStage.Report());
            }
            if (clubShow.Contains("B|") || clubShow.Contains("bootleg")) { Check(pass, fail, "saw-the-tape", clubSawTape); Check(pass, fail, "somebody-human-had-it", clubCarried || clubFriendCarried); }
        }
    }
}
#endif
