#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// Warp Speed 0.3.0: a Quick Match or WAVES run on this device is a progression event. It opens when the match
    /// begins and closes at the results (finished) or when the player leaves early (active time only). A round in a room
    /// counts the same way for everyone in it: each device books its own result from the host's score sheet.
    /// </summary>
    public sealed partial class R23PlayableLoop
    {
        bool progressionEventOpen;

        /// <summary>How the last offline match on this device really ended; the STATS log reads it when it files the match.</summary>
        public sealed class OfflineEnding { public long Epoch; public int Round; public bool Finished, Win, Draw; public int Placement = 1, Kills; public string Winner; }
        public OfflineEnding LastOfflineEnding { get; private set; }

        void NoteOfflineEnding(bool finished, ProgressionEvent e, R24PlayableMatchRules rules)
        {
            var end = new OfflineEnding { Epoch = MatchEpoch, Round = MatchRound, Finished = finished, Win = e.Win || rules.Teams == 0 && rules.Mode != "waves" && e.Placement == 1, Kills = e.Kills };
            var scores = localMatchScores;
            if (scores != null && rules.Mode != "waves")
            {
                int mine = LocalMatchTeam, best = scores.PersonalKills; end.Winner = R26PlayerName.Current;
                if (rules.Teams == 0) { end.Placement = Mathf.Max(1, e.Placement); best = scores.Points("player"); foreach (var a in scores.Snapshot()) if (a.Id != "player" && scores.Points(a.Id) > best) { best = scores.Points(a.Id); end.Winner = a.Name; } }
                else
                {
                    if (rules.Mode == "revive") end.Draw = scores.SurvivalOutcome(mine) == " | DRAW";
                    else { bool level = false, behind = false; for (int t = 0; t < rules.Teams; t++) if (t != mine) { int k = scores.TeamKills(t), own = scores.TeamKills(mine); level |= k == own; behind |= k > own; } end.Draw = level && !behind; }
                    end.Placement = end.Win || end.Draw ? 1 : 2; end.Winner = end.Win ? "YOUR TEAM" : end.Draw ? "NOBODY" : "THE OTHER TEAM";
                }
            }
            LastOfflineEnding = end;
        }

        void BeginProgressionEvent()
        {
            progressionEventOpen = false;
            if (UI != null) UI.SetResultsTally(null);
            var rules = ActualMatchRules;
            if (rules == null || !LanRoundBound && LanSession != null && LanSession.Lobby != null) return;
            Speed.FlightLog.Begin();
            ProgressionRuntime.BeginEvent(Speed.SpeedShow.Current != null ? Speed.SpeedShow.Current.Mode : rules.Mode == "waves" ? ProgressionEvent.Waves : ProgressionEvent.Match,
                delegate { return Gameplay != null ? Gameplay.ActiveWeaponId : null; },
                delegate { return Rig != null ? Rig.MotionVelocity.magnitude : 0f; });
            progressionEventOpen = true;
        }

        void EndProgressionEvent(bool finished)
        {
            if (!progressionEventOpen) return;
            progressionEventOpen = false;
            var rules = ActualMatchRules;
            var e = ProgressionRuntime.TakeEvent();
            if (rules == null || e == null) return;
            try
            {
                e.Finished = finished; ProgressionRuntime.Tally(finished ? "stayed" : "left_early");
                Speed.FlightLog.Fill(e);
                e.Mode = rules.PresetId;
                e.Place = ProgressionRuntime.MapUnlockId(rules.MapId) ?? rules.MapId;
                float skill = BotMove.SpeedBotSkill.Now(UI != null && UI.Settings != null ? UI.Settings.BotDifficulty : .5f);
                e.Difficulty = BotMove.SpeedBotSkill.Word(skill);
                var health = Gameplay != null ? Gameplay.LocalMatchHealth : null;
                if (health != null) e.Deaths = health.Deaths;
                var scores = localMatchScores;
                var room = LanRoundBound && LanSession != null ? LanSession.Lobby : null;
                if (room != null) RoomResult(e, rules, room);
                else if (rules.Mode == "waves") { e.Wave = WavesCleared; e.Opponents = 0; }
                else if (scores != null)
                {
                    int mine = LocalMatchTeam, opponents = 0, better = 0, myPoints = scores.Points("player");
                    foreach (var actor in scores.Snapshot())
                    {
                        if (actor.Id == "player") continue;
                        if (rules.Teams == 0 || actor.Team != mine) opponents++;
                        if (rules.Teams == 0 && scores.Points(actor.Id) > myPoints) better++;
                    }
                    e.Opponents = opponents;
                    if (rules.Teams == 0) e.Placement = better + 1;
                    else if (rules.Mode == "revive") e.Win = scores.SurvivalOutcome(mine) == " | VICTORY";
                    else
                    {
                        int own = scores.TeamKills(mine); bool ahead = rules.Teams > 1;
                        for (int t = 0; t < rules.Teams; t++) if (t != mine && scores.TeamKills(t) >= own) ahead = false;
                        e.Win = ahead && own > 0;
                    }
                    // Kills come from the scorer (the bus may miss one); the bus supplies weapon, headshot and speed details.
                    int myKills = scores.PersonalKills; if (myKills > e.Kills) e.Kills = myKills;
                    if (finished && opponents > 0 && Speed.SpeedShow.Current == null) BotMove.SpeedBotSkill.Learn(e.Win || rules.Teams == 0 && better == 0);
                }
                if ((room == null || Speed.SpeedShow.Current is Speed.AllNighter.SpeedNight) && Speed.SpeedShow.Current != null) { Speed.SpeedShow.Current.Closing(finished); Speed.SpeedShow.Current.Fill(e); }
            }
            catch (Exception ex) { Debug.LogException(ex); }
            try { if (!LanRoundBound) NoteOfflineEnding(finished, e, rules); } catch (Exception ex) { Debug.LogException(ex); }
            var award = ProgressionRuntime.Award(e);
            if (UI != null) UI.SetResultsTally(award);
        }

        // A room round: the host's score sheet says who did what. Your own row is yours; bots and people on the other side are opponents.
        void RoomResult(ProgressionEvent e, R24PlayableMatchRules rules, R24LanLobby room)
        {
            e.Online = true; e.Host = room.State == R24LanLobbyState.Hosting;
            R24LanScoreRow own; bool scored = room.TryReadScore(room.OwnActor, out own);
            if (scored) { e.Deaths = own.Deaths; if (own.Kills > e.Kills) e.Kills = own.Kills; }
            int mine = scored ? own.Team : LocalMatchTeam, opponents = 0, better = 0, humans = 0; bool bots = false;
            var teamKills = new System.Collections.Generic.Dictionary<int, int>();
            foreach (var row in room.Scores)
            {
                int n; teamKills.TryGetValue(row.Team, out n); teamKills[row.Team] = n + row.Score;
                if (row.Actor == room.OwnActor) continue;
                bool bot = R24LanLobby.IsBotActor(row.Actor); bots |= bot; if (!bot) humans++;
                if (rules.Teams == 0 || row.Team != mine) opponents++;
                if (rules.Teams == 0 && scored && row.Score > own.Score) better++;
            }
            e.OtherHumans = humans;
            if (!bots) e.Difficulty = null;
            if (rules.Mode == "waves") { e.Wave = e.Host ? Math.Max(WavesCleared, room.HostWavesCleared) : WavesCleared; e.Opponents = 0; return; }
            e.Opponents = opponents;
            if (rules.Teams == 0) { e.Placement = better + 1; return; }
            int ours; teamKills.TryGetValue(mine, out ours);
            bool ahead = ours > 0;
            foreach (var pair in teamKills) if (pair.Key != mine && pair.Value >= ours) ahead = false;
            e.Win = ahead;
        }
    }
}
#endif
