#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>Looks at the end of every frame, when everybody's body has been put where this machine shows it.</summary>
    [DefaultExecutionOrder(950)]
    sealed class R41NetBotEye : MonoBehaviour { internal R25NetBot Bot; void LateUpdate() { if (Bot != null) Bot.MatchEye(); } }

    /// <summary>
    /// The scripted players in a real match, for tools/match-mp.sh (0.4.0): real copies of the game, a real network. Everybody writes down several times a
    /// second what their own machine shows; tools/match-mp-check.py lays the logs on top of each other.
    ///   -ashfallNetBotMatchPlan moon | guns     what they do (R41NetBot.Plans.cs)      -ashfallNetBotMatchMap forge:green-room
    ///   -ashfallNetBotRules time_limit=180;loadout=custom;start_items=ump           rules on top of -ashfallNetBotMatch (free_for_all)      -ashfallBots 3
    ///   -ashfallNetBotMatches 2 -ashfallNetBotSecond 60      so many matches in the same room, the later ones so many seconds long
    ///   -ashfallNetBotWarm 25                                seconds everybody walks about in the warmup first
    ///   -ashfallNetBotFirst 2                                the host starts with so many people, the rest comes later (MATCH_LATE)
    ///   -ashfallNetBotWear roadie -ashfallNetBotGlider flight_case      in every routine: clothes and wings of this player (written down by the others)
    /// </summary>
    public sealed partial class R25NetBot
    {
        string mmPlan = "", mmMap = "", mmStage = ""; int mmFirst = 2, mmMatches = 1, mmMatch, mmSecond, mmIndex, mmShots; float mmWarm = 4f, mmLook, mmReady = -1, mmNext, mmOver = -1, mmEye, mmGround, mmPictureAt, mmEquip; bool mmRead, mmBegun, mmLeftSeen; long mmEpoch = -1; string mmPicture = "", mmPictureOf;
        readonly Dictionary<string, float> mmHealth = new Dictionary<string, float>(); readonly Dictionary<string, string> mmSaid = new Dictionary<string, string>(); readonly HashSet<string> mmDone = new HashSet<string>(); readonly StringBuilder mmLine = new StringBuilder(1024);
        static readonly string[] MmStageGuns = { "axe", R33StageRound.Shirt, R33StageRound.Record };
        static string N(float v) { return v.ToString("0.000", CultureInfo.InvariantCulture); }
        static string N(Vector3 v) { return N(v.x) + "," + N(v.y) + "," + N(v.z); }
        bool Once(string key) { return mmDone.Add(key); }
        /// <summary>Written when it is something else than last time.</summary>
        void Tell(string kind, string about, string what) { string old, key = kind + "/" + about; if (mmSaid.TryGetValue(key, out old) && old == what) return; mmSaid[key] = what; Write(kind, about + " " + what); }

        partial void TickMatch(float now, float dt)
        {
            if (!mmRead) MmRead(); MmJumps(now);
            var session = root.LanSession; var lobby = session == null ? null : session.Lobby; bool live = lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected); int humans = 0; if (live) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) humans++;
            if (humans > 1) { connected = true; presence |= SpeedRoom.Friends > 0; } if (now >= mmLook) { mmLook = now + 2f; Observe(); } if (live) BindHitreg();
            var stage = session == null ? R26RoomStage.None : session.Room.Stage; if (stage.ToString() != mmStage) { mmStage = stage.ToString(); Write("m-stage", mmStage + " " + (lobby == null ? "" : lobby.MapId)); }
            if (mode == "host" && live && !mmBegun) { if (humans < mmFirst || stage != R26RoomStage.Lobby) mmReady = -1; else if (mmReady < 0) mmReady = now; else if (now - mmReady > 4f + OutfitMapEntryDelay) { mmBegun = true; mmNext = now + 6f; Write("m-begin", mmMap); session.RouteRoundRequest(MmRules()); } }
            if (stage == R26RoomStage.FreeRoam && Once("warm")) mmNext = now + mmWarm;
            if (mode == "host" && mmBegun && mmMatch == 0 && stage == R26RoomStage.FreeRoam && lobby.WarmupPlayersPlaced && !session.Room.Busy && now > mmNext) { mmNext = now + 6f; session.RouteRoundRequest(MmRules()); }
            if (stage == R26RoomStage.Match && lobby.Epoch != mmEpoch) { mmEpoch = lobby.Epoch; mmMatch++; mmOver = -1; mmPlanFresh = true; mmHealth.Clear(); if (playBegan < 0) playBegan = now; Write("m-match", mmMatch + " epoch " + mmEpoch + " clock " + N((float)root.MatchClock)); }
            bool fight = stage == R26RoomStage.Match && lobby.RoundCountdown <= 0; R23VRRig.NetBotFlies = stage == R26RoomStage.Match || stage == R26RoomStage.FreeRoam;
            if (fight || stage == R26RoomStage.FreeRoam && mmPlan == "moon") { played |= fight; MmPlay(now, dt, lobby, fight); } else ClubStand(dt);
            if (mmMatch > 0 && stage != R26RoomStage.Match && stage != R26RoomStage.Starting && stage != R26RoomStage.Loading && mmOver < 0) { mmOver = now; mmLeftSeen = false; Write("m-over", mmMatch + " " + MmBoard(lobby)); }
            if (mmOver > 0 && now - mmOver > 5.5f && !mmLeftSeen) { mmLeftSeen = true; Write("m-left", "after match " + mmMatch + " " + MmLeft(lobby)); }
            if (fight && root.MatchClock > 2.5 && Once("fresh" + mmMatch)) Write("m-left", "start of match " + mmMatch + " " + MmLeft(lobby) + " | " + MmBoard(lobby));
            if (mode == "host" && mmOver > 0 && mmMatch < mmMatches && now - mmOver > 9f && now > mmNext) { mmNext = now + 6f; Write("m-again", stage.ToString()); session.RouteRoundRequest(MmRules()); }
            if (mmPicture.Length > 0 && now >= mmPictureAt) MmShoot();
            if (mmOver > 0 && mmMatch >= mmMatches && now - mmOver > (mode == "host" ? 12f : 9f)) Finish(null); else if (connected && !live && mode != "host" && mmMatch > 0) Finish("lost-the-room"); else if (now - began >= duration) Finish("match-timeout");
        }

        void MmRead()
        {
            mmRead = true; int n; float f; if (!SpeedComfort.Asked) SpeedComfort.Choose(false); if (mode == "host") Progression.ProgressionRuntime.Service.UnlockAll = true;
            string name = Arg("-ashfallNetBotName"); if (name.Length > 0) R26PlayerName.Set(name); mmIndex = name.StartsWith("GUEST ", StringComparison.Ordinal) && int.TryParse(name.Substring(6), out n) ? n : 0;
            mmPlan = Arg("-ashfallNetBotMatchPlan"); mmMap = Arg("-ashfallNetBotMatchMap"); if (mmMap.Length == 0) mmMap = "forge:green-room"; if (int.TryParse(Arg("-ashfallNetBotMembers"), out n)) mmFirst = n; if (int.TryParse(Arg("-ashfallNetBotFirst"), out n)) mmFirst = n; if (int.TryParse(Arg("-ashfallNetBotMatches"), out n)) mmMatches = Mathf.Clamp(n, 1, 5); if (int.TryParse(Arg("-ashfallNetBotSecond"), out n)) mmSecond = n;
            if (float.TryParse(Arg("-ashfallNetBotWarm"), NumberStyles.Float, CultureInfo.InvariantCulture, out f)) mmWarm = f; gameObject.AddComponent<R41NetBotEye>().Bot = this; Write("m-plan", mmPlan + " on " + mmMap + " index " + mmIndex);
        }
        R24PlayableMatchRules MmRules()
        {
            string preset = Arg("-ashfallNetBotMatch"); var r = R24PlayableMatchRules.ForPreset(preset.Length == 0 ? "free_for_all" : preset, mmMap).With("zone_enabled", false); foreach (var rule in NetBotRuleOverrides()) r = r.With(rule.Key, rule.Value); return mmMatch > 0 && mmSecond > 0 ? r.With("time_limit", mmSecond) : r;
        }

        // ---- what this machine shows

        internal void MatchEye()
        {
            if (closed || log == null || root == null || !root.Ready || root.LanSession == null || root.LanSession.Lobby == null) return; float now = Time.realtimeSinceStartup; var session = root.LanSession; var lobby = session.Lobby; var stage = session.Room.Stage;
            if (stage != R26RoomStage.Match && stage != R26RoomStage.FreeRoam && stage != R26RoomStage.Results) return; MmTrackRide(now, lobby); MmRows(session, lobby);
            foreach (var m in lobby.Members)
            {
                R24LanHealthState h; if (lobby.TryReadHealth(m.Actor, out h)) { float have = h.Health + h.Shield, had; if (mmHealth.TryGetValue(m.Actor, out had) && have < had - .4f) Write("m-hurt", m.Actor + " " + N(had - have) + " left " + N(have) + " life " + h.Life + " deaths " + h.Deaths); mmHealth[m.Actor] = have; Tell("m-life", m.Actor, h.Life + " deaths " + h.Deaths + " spawn " + h.SpawnRevision); }
                R24LanScoreRow s; if (lobby.TryReadScore(m.Actor, out s) && s.Kills + s.Deaths + s.Score > 0) Tell("m-board", m.Actor, "kills " + s.Kills + " deaths " + s.Deaths + " score " + s.Score);
                R26RemoteEquipment e; if (m.Actor != lobby.OwnActor && lobby.TryReadRemoteEquipment(m.Actor, out e) && e != null) Tell("m-hand", m.Actor, e.Profile ?? "-");
            }
            if (mmPlan == "guns" && now >= mmGround) { mmGround = now + .5f; Tell("m-ground", "now", MmOnGround()); Tell("m-own", "now", string.Join(",", root.Gameplay.OwnedWeaponActionIds)); Tell("m-shirts", "now", "heads " + root.Gameplay.StageKit.Heads + " own " + root.Gameplay.StageKit.Blind); }
            if (now < mmEye) return; mmEye = now + .066f; var moon = SpeedMoon.Active; var b = mmLine; b.Length = 0;
            b.Append("stage ").Append(stage == R26RoomStage.Match ? 'M' : stage == R26RoomStage.FreeRoam ? 'W' : 'R').Append(" clock ").Append(N((float)root.MatchClock)).Append(" host ").Append(lobby.EstimatedHostTime.ToString("0.000", CultureInfo.InvariantCulture)).Append(" moon ").Append(moon == null ? "-" : N(moon.transform.position)).Append(" rides ").Append(moon != null && moon.Riding ? 1 : 0)
                .Append(" own ").Append(lobby.OwnActor).Append(' ').Append(N(root.Rig.transform.position)).Append(" on ").Append(root.Rig.OnMoon ? 1 : 0).Append(" up ").Append(root.Rig.Supported ? 1 : 0).Append(" frame ").Append(N(Time.unscaledDeltaTime)).Append(" others");
            foreach (var m in lobby.Members) { R24LanRemoteAvatar view; if (m.Actor == lobby.OwnActor || !session.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible) continue; b.Append(' ').Append(m.Actor).Append('@').Append(N(view.transform.position)); }
            Write("m-eye", b.ToString());
        }
        /// <summary>Shirts and records in the air: the host's row and the thing this machine draws for it, frame by frame.</summary>
        void MmRows(R24LanSession session, R24LanLobby lobby)
        {
            if (mmPlan != "guns") return;
            session.NetBotThrows((id, kind, at, seen) => Write("m-fly", id + " " + kind + " row " + N(at) + " seen " + N(seen)));
        }
        string MmOnGround()
        {
            var g = root.Gameplay; var s = new List<string>(); foreach (string id in g.WorldWeaponActionIds) { string profile = g.ResolveWeaponProfile(id); if (Array.IndexOf(MmStageGuns, profile) < 0 || !g.NetBotShows(id)) continue; string instance; Vector3 center, at; Quaternion turn; if (g.TryReadWorldWeapon(id, out instance, out center, out at, out turn)) s.Add(profile + "@" + N(at)); } s.Sort(StringComparer.Ordinal); return s.Count + " " + string.Join(";", s.ToArray());
        }
        /// <summary>What of the three weapons is still about: rows, things in the air, in walls, on heads.</summary>
        string MmLeft(R24LanLobby lobby)
        {
            int rows = 0, drawn = 0; if (lobby != null) foreach (var row in lobby.SharedProjectiles) if (R33StageRound.Is(row.Kind)) rows++; foreach (Transform t in root.Gameplay.StageKit.transform) if (t.name == "Stage shirtroll" || t.name == "Stage shirthat" || t.name == "Stage recorddisc") drawn++;
            return "rows " + rows + " drawn " + drawn + " stuck " + root.Gameplay.StageKit.Stuck + " heads " + root.Gameplay.StageKit.Heads + " blind " + root.Gameplay.StageKit.Blind + " ground " + MmOnGround() + " own " + MmOwned();
        }
        string MmOwned() { var s = new List<string>(); foreach (string id in root.Gameplay.OwnedWeaponActionIds) s.Add(root.Gameplay.ResolveWeaponProfile(id)); return s.Count == 0 ? "-" : string.Join("+", s.ToArray()); }
        static string MmBoard(R24LanLobby lobby) { if (lobby == null) return "-"; var b = new StringBuilder("board"); foreach (var m in lobby.Members) { R24LanScoreRow s; if (lobby.TryReadScore(m.Actor, out s)) b.Append(' ').Append(m.Actor).Append(':').Append(s.Kills).Append('/').Append(s.Deaths); } return b.ToString(); }

        // ---- clothes and wings, in every routine

        bool wearRead, wearDone; string wearStyle = "", wearGlider = ""; float wearAt = -1, wearNext;
        /// <summary>A night of waves with one gun: flies to the nearest monster it can see, stops in the air and shoots at it.</summary>
        partial void NightGun(string gun, float now, float dt, R24LanLobby lobby, ref bool done)
        {
            done = true; mmPlan = "guns"; mmEpoch = lobby.Epoch; MmRows(root.LanSession, lobby); MmHurts(lobby); var turn = root.Rig.transform.rotation; mmMove = Vector2.zero; mmLeft = MmHead + turn * new Vector3(-.32f, -.35f, .35f); mmRight = MmHead + turn * new Vector3(.32f, -.35f, .35f); mmAim = turn; mmGrip = mmLeftGrip = mmTrigger = 0f;
            R24LanRemoteAvatar view, prey = null; float best = 1e9f; bool open = false; foreach (var m in lobby.Members)
            {
                R24LanHealthState h; if (!R24LanLobby.IsBotActor(m.Actor) || !lobby.TryReadHealth(m.Actor, out h) || h.Life != Ashfall.Modules.HealthStates.LifeState.Alive || !root.LanSession.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible) continue;
                Vector3 at = view.Head.position - Vector3.up * .45f; float d = Vector3.Distance(at, MmHead); bool sees = d < 16f && AiClear(MmHead, at + (MmHead - at).normalized * .7f); if (sees && !open || sees == open && d < best) { best = d; prey = view; mmPrey = m.Actor; open = sees; }
            }
            bool held = MmHold(gun, now);
            if (prey != null)
            {
                Vector3 chest = prey.Head.position - Vector3.up * .45f, way = chest - MmHead; if (nightWas != mmPrey || now > nightLook + .5f) { nightPace = Vector3.zero; nightWas = mmPrey; nightAt = chest; nightLook = now; } else if (now > nightLook + .1f) { nightPace = Vector3.ClampMagnitude((chest - nightAt) / (now - nightLook), 14f); nightAt = chest; nightLook = now; }
                if (!open || best > 11f) MmFly(ClubSteer(now, MmHead, way.normalized * 12f), now, dt); else MmFly(best < 4f ? -way.normalized * 3f : Vector3.zero, now, dt);
                MmFace(way, dt); if (held && open) MmAim(chest + nightPace * (best / (gun == R33StageRound.Shirt ? 26f : 38f) + .08f), now, gun == R33StageRound.Shirt ? 1.3f : 1.05f, 2.5f, "night");
            }
            root.Rig.NetBotSample(mmMove, 1.7f, mmLeft, mmRight, mmAim, mmGrip, mmTrigger, dt, mmLeftGrip);
        }
        string nightWas = ""; float nightLook; Vector3 nightPace, nightAt;
        void MmHurts(R24LanLobby lobby)
        {
            foreach (var m in lobby.Members) { R24LanHealthState h; if (!lobby.TryReadHealth(m.Actor, out h)) continue; float have = h.Health + h.Shield, had; if (mmHealth.TryGetValue(m.Actor, out had) && have < had - .4f) Write("m-hurt", m.Actor + " " + N(had - have) + " left " + N(have) + " life " + h.Life + " deaths " + h.Deaths); mmHealth[m.Actor] = have; }
        }
        partial void NightThings(float now, R24LanLobby lobby, bool last)
        {
            if (mmPlan != "guns" || !last && now < mmLook) return; mmLook = now + 6f; Write(last ? "m-left" : "night-things", (last ? "after the night " : "") + MmLeft(lobby)); Tell("night-board", "now", MmBoard(lobby));
        }
        partial void WearMatch(float now)
        {
            if (!wearRead) { wearRead = true; wearStyle = Arg("-ashfallNetBotWear"); wearGlider = Arg("-ashfallNetBotGlider"); if (wearGlider.Length > 0) { SpeedGliders.TestEquip(SpeedGliders.IndexOf(wearGlider)); Write("wear-glider", SpeedGliders.Current.Id); } }
            if (now < wearNext || root.Appearance == null) return; wearNext = now + .5f; var session = root.LanSession; var lobby = session == null ? null : session.Lobby;
            if (wearStyle.Length > 0 && !wearDone && lobby != null && session.PresenceScene == "menu") { if (wearAt < 0) wearAt = now + 1.5f; else if (now > wearAt) { wearDone = true; Progression.ProgressionRuntime.Service.UnlockAll = true; if (!PickOutfitThroughMenu(wearStyle)) wearDone = false; wearAt = now + 2f; } }
            if (outfitCloseAt > 0 && now >= outfitCloseAt && routine != "default" && Arg("-ashfallNetBotOutfit").Length == 0) { outfitCloseAt = -1; root.UI.CloseAppearance(); }
            if (lobby == null) return; Tell("wear-own", lobby.OwnActor, root.Appearance.SelectedStyleId + " glider " + SpeedGliders.Current.Id);
            foreach (var m in lobby.Members)
            {
                if (m.Actor == lobby.OwnActor || R24LanLobby.IsBotActor(m.Actor)) continue; R24LanRemoteAvatar view; var card = SpeedRoom.CardOf(m.Actor); if (card != null && card.Known) Tell("wear-card", m.Actor, card.Glider);
                if (session.TryReadRemoteAvatar(m.Actor, out view) && view != null && view.Appearance != null) Tell("wear-seen", m.Actor, (session.PresenceScene ?? "-").Split(':')[0] + " " + view.Appearance.SelectedStyleId + " loading " + view.Appearance.Loading + " visible " + view.Visible + " failure " + (view.Failure ?? "none") + " wing " + (root.Gliders == null ? "-" : root.Gliders.NetBotWing(m.Actor)));
                if (view != null && view.Visible && wingShots < 10 && now > wingNext && root.Gliders != null) WingPhoto(m.Actor, view, now);
            }
        }
        int wingShots; float wingNext; readonly Dictionary<string, int> wingOf = new Dictionary<string, int>();
        /// <summary>Somebody with open wings is near: one picture of them, close up, three of each at most.</summary>
        void WingPhoto(string actor, R24LanRemoteAvatar view, float now)
        {
            string wing = root.Gliders.NetBotWing(actor); int had; wingOf.TryGetValue(actor, out had); var h = root.Rig.Head; Vector3 to = view.Head.position - h.transform.position; float far = to.magnitude;
            if (string.IsNullOrEmpty(wing) || wing == "-" || had >= 3 || far < 3f || far > 22f) return;
            wingOf[actor] = had + 1; wingNext = now + 2f; var turned = h.transform.rotation; float lens = h.fieldOfView; h.transform.rotation = Quaternion.LookRotation(to); h.fieldOfView = Mathf.Clamp(2f * Mathf.Atan(3.5f / far) * Mathf.Rad2Deg, 15f, 80f);
            Capture(400 + wingShots); h.fieldOfView = lens; h.transform.rotation = turned; Write("wear-picture", (400 + wingShots++) + " " + wing + " at " + far.ToString("0.0", CultureInfo.InvariantCulture) + " m of " + actor);
        }

        // ---- pictures

        void MmPhoto(string name, string of = null, float wait = 0f) { if (mmPicture.Length > 0 || mmShots > 60) return; mmPicture = name; mmPictureOf = of; mmPictureAt = Time.realtimeSinceStartup + wait; }
        void MmShoot()
        {
            var h = root.Rig.Head.transform; Quaternion had = h.rotation; R24LanRemoteAvatar view; string name = mmPicture; mmPicture = "";
            if (mmPictureOf == "moon" && SpeedMoon.Active != null) h.rotation = Quaternion.LookRotation(SpeedMoon.Active.transform.position + Vector3.up - h.position); else if (mmPictureOf != null && root.LanSession.TryReadRemoteAvatar(mmPictureOf, out view) && view != null) h.rotation = Quaternion.LookRotation(view.Head.position - Vector3.up * .6f - h.position);
            int number = (mmIndex + 1) * 100 + mmShots++; Capture(number); h.rotation = had; Write("m-picture", number + " " + name);
        }

        partial void FinishMatch(List<string> pass, List<string> fail)
        {
            Check(pass, fail, "second-member", connected); Check(pass, fail, "friends-known", presence); Check(pass, fail, "played", played); Check(pass, fail, "all-matches", mmMatch >= mmMatches || Arg("-ashfallNetBotLate") == "true"); MmPlanChecks(pass, fail);
        }
    }
}

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        /// <summary>For scripted players: lies there for this player to see and take. A guest keeps its own set of the map's guns hidden behind the host's (R24LanSession.Loot.cs).</summary>
        internal bool NetBotShows(string id) { WorldWeapon record; return droppedWeapons.TryGetValue(id, out record) && record.Visible; }
    }
}

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        /// <summary>For scripted players: id, kind, where the host's last row puts it, where it is drawn.</summary>
        internal void NetBotThrows(Action<string, string, Vector3, Vector3> each) { foreach (var pair in stageRows) if (pair.Value.View != null && pair.Value.View.Body != null) each(pair.Key, pair.Value.View.Kind, pair.Value.At, pair.Value.View.Body.position); }
    }
}

namespace Ashfall.Integration.Playable.Speed
{
    public sealed partial class SpeedGliderVisuals
    {
        /// <summary>For scripted players: the wing this machine draws over somebody in the room, or a dash.</summary>
        internal string NetBotWing(string actor) { Glider g; return botGliders.TryGetValue(SpeedRoomRoads.Emitter(actor), out g) && g.Deploy > .5f ? g.Kind : "-"; }
    }
}
#endif
