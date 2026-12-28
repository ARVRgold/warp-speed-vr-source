#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.Pit;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// The scripted players go down into THE PIT together, for tools/encore-mp.sh --routine pit: real copies of the game, a real network, everybody plays with
    /// PitWalker in real time and writes down once a second what their own machine shows. tools/speed-pit/pit-mp-check.py lays the logs on top of each other.
    ///   -ashfallNetBotPit slug:from:to:level[:brolly+gun:px4]   beats by number; to may run past the end of the floor ("next" floor must open for everybody)
    ///   -ashfallNetBotPitLeave GUEST_1:40                     this one leaves the room so many seconds after it went down
    ///   -ashfallNetBotPitLie GUEST_1:4                       this one goes down when room number 4 is won, and nobody helps: does it wake up in the next room with the others?
    ///   -ashfallNetBotPitPut 7.72,0.05,59.5                   stands there three seconds after the first room began (a gap behind something): does it get out again?
    ///   -ashfallNetBotPitGuns 1:1                             how hard the guns hit from MEDIUM up, and how much ammunition a box brings (0.5.1 has .88:1.15; 1:1 = as in 0.5.0, for comparing in one and the same build)
    ///   -ashfallNetBotPitDry 30                                every so many seconds in a fight all guns of every machine are empty: does a box come, for the guests too, and has one rounds again?
    ///   -ashfallNetBotPitMenu GUEST_1:25:12                  this one opens the Quest menu after 25 s down there, for 12 s; the others take its picture. Everybody writes down how loud the game is (pit-loud)
    ///   -ashfallNetBotPitRush 25                                foes older than this fall down by themselves (host), to see many rooms in little time
    /// Alone (tools/speed-pit/pit-solo.sh, no network): a whole floor from nothing, room by room, faster than real time; a room that takes too long is written down and passed.
    ///   -ashfallNetBotPitFast 48     so many pictures per second of play time, as fast as the machine can;  -ashfallNetBotPitMost 300   seconds a room may take;  -ashfallNetBotPitEvery 30   a picture so often
    /// </summary>
    public sealed partial class R25NetBot
    {
        PitWalker crawler; string crawl = "", crawlSlug = "", crawlBeat = "", crawlLeaver = "", crawlFloors = ""; int crawlFrom, crawlTo, crawlLevel, crawlMost, crawlDowns, crawlRises, crawlKills, crawlOwnKills, crawlShots, crawlBeats, crawlBad; float crawlReady = -1, crawlLook, crawlRush, crawlLeave = -1, crawlDown = -1, crawlOver = -1, crawlHome = -1, crawlShoot, crawlSee;
        bool crawlBegun, crawlWasDown, crawlTogether, crawlGone, crawlStill; PitRun crawlRun; readonly Dictionary<int, float> crawlAge = new Dictionary<int, float>(); string crawlBag = "";

        partial void TickCrawl(float now, float dt)
        {
            var session = root.LanSession; var lobby = session == null ? null : session.Lobby; bool live = lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected); int humans = 0; if (live) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) humans++; if (humans > 1) connected = true;
            if (crawl.Length == 0) CrawlRead(); if (now >= crawlSee) { crawlSee = now + 2f; Observe(); } // the launcher waits for the line this writes
            var gate = root.Pit; var stage = gate == null ? null : gate.Stage; bool down = stage != null && stage.Entered && stage.You != null;
            if (mode == "solo" && !crawlBegun && root.Lobby != null && root.Lobby.Visible) { crawlBegun = true; Write("pit-begin", crawl); root.UI.ClearMatchSelection(); root.StartPit(new PitTrip { Slug = crawlSlug, Level = crawlLevel, Beat = crawlFrom, Bag = crawlBag.Length == 0 ? null : new List<string>(crawlBag.Split('+')) }); }
            if (mode == "host" && live && !crawlBegun)
            {
                if (humans < Mathf.Max(1, encoreTargetMembers) || session.Room.Stage != R26RoomStage.Lobby) crawlReady = -1; else if (crawlReady < 0) crawlReady = now; else if (now - crawlReady > 5f) { crawlBegun = true; Write("pit-begin", crawl); root.StartPit(new PitTrip { Slug = crawlSlug, Level = crawlLevel, Beat = crawlFrom, Bag = crawlBag.Length == 0 ? null : new List<string>(crawlBag.Split('+')) }); }
            }
            if (!down)
            {
                if (crawler != null) crawler.enabled = false; ClubStand(dt);
                if (crawlDown > 0f && crawlHome < 0f && !root.PitLoading && root.Lobby != null && root.Lobby.Visible) crawlHome = now; else if (root.PitLoading) crawlHome = -1f;
                if (crawlHome > 0f && now - crawlHome > 1f && !crawlStill) { crawlStill = true; Write("pit-home", "page " + root.UI.Page + " notice " + root.UI.RoomNotice + " live " + live); if (++crawlShots < 40) Capture(crawlShots); }
                if (crawlHome > 0f && now - crawlHome > 9f) { Finish(crawlOver > 0f || crawlGone || CrawlExpected() ? null : "pit-thrown-out"); return; }
                if (now - began >= duration) Finish("pit-timeout"); return;
            }
            crawlHome = -1f; crawlStill = false; var run = stage.Run; if (stage.Radio != null && stage.Radio.Shows > 0) { crawlShown = Mathf.Max(crawlShown, stage.Radio.Shows); crawlVoiced = Mathf.Max(crawlVoiced, stage.Radio.Voiced); } var you = stage.You; PitTest.Driving = true; PitTest.Dt = crawlFast > 0f ? 1f / crawlFast : 0f; PitScore.Counted = crawlFast > 0f; /* the song counts the same seconds */ Time.captureDeltaTime = PitTest.Dt; if (crawlFast > 0f) Application.targetFrameRate = -1;
            if (crawler == null) { crawler = gameObject.AddComponent<PitWalker>(); crawler.Loop = root; } crawler.enabled = true;
            if (crawlRun != run) { crawlRun = run; crawlAge.Clear(); crawlFloors += (crawlFloors.Length > 0 ? "," : "") + stage.Trip.Slug; if (crawlDown < 0f) crawlDown = now; Write("pit-floor", stage.Trip.Slug + " slot " + you.Index + " friends " + run.Players); run.Damaged += (f, amount, by) => { if (by >= 0 && by < crawlDealt.Length) crawlDealt[by] += amount; }; run.Killed += (f, by) => { crawlKills++; if (by == you.Index) crawlOwnKills++; }; crawlShoot = now + 6f; }
            crawlMost = Mathf.Max(crawlMost, run.Players); if (run.Players > 1) { crawlTogether = true; presence = true; }
            if (you.Down != crawlWasDown) { crawlWasDown = you.Down; if (you.Down) { crawlDowns++; Write("pit-down", run.Script.RoomNow + " by " + (run.Blame ?? "?")); } else { crawlRises++; Write("pit-up", you.Health.ToString("0", CultureInfo.InvariantCulture)); } }
            string beat = stage.Trip.Slug + "/" + run.Script.At; if (beat != crawlBeat && run.Script.Started) { crawlBeat = beat; crawlBeats++; Write("pit-beat", beat + " room " + run.Script.RoomNow + " check " + run.Script.Check); crawlShoot = now + 5f; }
            if (crawlPut == null) crawlPut = Arg("-ashfallNetBotPitPut"); if (crawlPut.Length > 0 && run.Script.Started && run.Script.Seconds > 3f) { var c = crawlPut.Split(','); crawlPut = ""; you.Place(PitStage.Home + new Vector3(float.Parse(c[0], CultureInfo.InvariantCulture), float.Parse(c[1], CultureInfo.InvariantCulture), float.Parse(c[2], CultureInfo.InvariantCulture)), 90f); Write("pit-put", (you.Feet - PitStage.Home).ToString("0.00")); }
            CrawlParty(stage);
            if (stage.Link != null && stage.Link.Bad != crawlBad) { crawlBad = stage.Link.Bad; Write("pit-bad-words", crawlBad.ToString()); }
            if (crawlRush > 0f && run.Host) foreach (var f in run.Foes.ToArray()) { float age; crawlAge.TryGetValue(f.Id, out age); crawlAge[f.Id] = age += dt; if (age > crawlRush && !f.Dead && !f.Brain.Thing /* levers and toys stay */) run.Kill(f, -1, Vector3.zero); }
            if (now >= crawlLook) { crawlLook = now + 1f; Write("pit-look", CrawlSees(stage)); }
            if (now >= crawlWeigh) { crawlWeigh = now + 20f; Write("pit-memory", CrawlWeighs()); }
            if (mode == "solo") CrawlRoom(stage); else if (now >= crawlShoot && crawlShoot > 0f) { crawlShoot = now + 25f; if (roomRun != stage.Run) { roomRun = stage.Run; roomDealt.Clear(); } if (stage.You != null) CrawlDealt(stage.Run, stage.You, "room " + stage.Run.Script?.At); if (crawlShots < 40) { Write("pit-picture", (++crawlShots).ToString()); Capture(crawlShots); } }
            if (crawlLiar.Length > 0) CrawlLies(stage, now); CrawlHard(stage, now); CrawlDry(stage, now); CrawlFriends(stage, now);
            if (crawlLeave > 0f && now - crawlDown > crawlLeave && !crawlGone) { crawlGone = true; Write("pit-leaves", "on purpose"); session.Leave(); root.ReturnToLobby(); return; }
            int order = Array.IndexOf(PitFloors.All, stage.Trip.Slug) * 100 + run.Script.At, last = Array.IndexOf(PitFloors.All, crawlSlug) * 100 + crawlTo; bool over = order > last || run.Script.Done && PitFloors.Lift(stage.Trip.Slug) == null;
            if (over && crawlOver < 0f) { crawlOver = now; Write("pit-over", CrawlSum()); } if (crawlOver > 0f && now - crawlOver > (mode == "host" ? 12f : 6f)) { Finish(null); return; }
            if (now - began >= duration) Finish("pit-timeout");
        }
        int crawlHard = -1, hardSeen = -1; float crawlHardAt; bool hardAsked;
        /// <summary>-ashfallNetBotPitHard 2:25: after 25 s everybody picks HARD on the pause page. Only the host's choice counts, and everybody has to write down the same (0.5.1).</summary>
        void CrawlHard(PitStage stage, float now)
        {
            if (crawlHard < 0 || stage.Run == null || stage.Run.Level == null) return;
            if (!hardAsked && now - crawlDown > crawlHardAt) { hardAsked = true; bool may = PitCareer.MayChoose(stage); PitCareer.ChooseLevel(stage, crawlHard); Write("pit-hard-asked", PitLevel.All[crawlHard].Name + (may ? " as the host, " : " as a guest, ") + stage.Run.Alive + " foes about"); }
            int level = stage.Trip.Level; if (level == hardSeen) return; hardSeen = level; Write("pit-hard", stage.Run.Level.Name + ", stars for " + PitLevel.All[PitCareer.LowestLevel(stage)].Name);
        }
        /// <summary>What the picture costs, room by room: the most draw calls, material changes and triangles of any frame, and where that was. The headset draws both eyes at once, so its counts are about the same.</summary>
        readonly Unity.Profiling.ProfilerRecorder[] costs = new Unity.Profiling.ProfilerRecorder[3]; readonly long[] costMost = new long[3]; bool costing; int costFoes; string costAt = "";
        void CrawlCost(PitStage stage)
        {
            if (!costing) { costing = true; var names = new[] { "Draw Calls Count", "SetPass Calls Count", "Triangles Count" }; for (int i = 0; i < 3; i++) costs[i] = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, names[i]); return; }
            for (int i = 0; i < 3; i++) { long now = costs[i].Valid ? costs[i].LastValue : -1; if (now <= costMost[i]) continue; costMost[i] = now; if (i == 2 && now > costSeen * 1.15f + 20000) { costSeen = now; costList = CrawlSeen(); } if (i == 0) { costFoes = stage.Run.Alive; costAt = (stage.You.Feet - PitStage.Home).ToString("0"); if (now > 330 && now > drawsSeen * 1.15f) { drawsSeen = now; Write("pit-draws", now + " draws at " + costAt + ": " + CrawlSeen()); } } }
        }
        string crawlPut; long costSeen, drawsSeen; string costList = "";
        /// <summary>Who fills the picture right now: visible things by the name of their top objects, most triangles first.</summary>
        static string CrawlSeen()
        {
            var sum = new Dictionary<string, long[]>(); foreach (var r in FindObjectsByType<Renderer>())
            {
                if (!r.isVisible || !r.enabled) continue; Mesh mesh = r is SkinnedMeshRenderer ? ((SkinnedMeshRenderer)r).sharedMesh : r.TryGetComponent<MeshFilter>(out var filter) ? filter.sharedMesh : null; long tris = 0; int parts = 1; if (mesh != null) { parts = mesh.subMeshCount; for (int i = 0; i < parts; i++) tris += mesh.GetIndexCount(i) / 3; parts = Mathf.Max(parts, r.sharedMaterials.Length); }
                var t = r.transform; string name = t.name; while (t.parent != null) { t = t.parent; name = t.name + "/" + (t.parent == null || name.IndexOf('/') < 0 ? name : name.Substring(0, name.IndexOf('/') + 1) + name.Substring(name.LastIndexOf('/') + 1)); if (name.Length > 160) break; } name = name.TrimEnd('0', '1', '2', '3', '4', '5', '6', '7', '8', '9'); long[] n; if (!sum.TryGetValue(name, out n)) sum[name] = n = new long[2]; n[0] += tris; n[1] += parts;
            }
            var list = new List<KeyValuePair<string, long[]>>(sum); list.Sort((x, y) => y.Value[0].CompareTo(x.Value[0])); var s = new System.Text.StringBuilder(); for (int i = 0; i < Mathf.Min(14, list.Count); i++) s.Append(list[i].Value[0] / 1000).Append("k/").Append(list[i].Value[1]).Append(' ').Append(list[i].Key).Append("; "); list.Sort((x, y) => y.Value[1].CompareTo(x.Value[1])); s.Append("|| most parts: "); for (int i = 0; i < Mathf.Min(8, list.Count); i++) s.Append(list[i].Value[1]).Append(' ').Append(list[i].Key).Append("; "); return s.ToString();
        }
        string CrawlCosts() { string text = costMost[0] + " draws, " + costMost[1] + " passes, " + costMost[2] / 1000 + "k triangles with " + costFoes + " foes at " + costAt; Array.Clear(costMost, 0, 3); if (costList.Length > 0) Write("pit-seen", costList); costList = ""; costSeen = drawsSeen = 0; return text; }
        int roomAt = -1, roomFalls, roomStuck; float roomSay, roomBegan, roomTaken, roomShot, roomPush; PitRun roomRun; string roomFails = ""; readonly Dictionary<string, float> roomPain = new Dictionary<string, float>(), roomDealt = new Dictionary<string, float>();
        /// <summary>What this player's weapons did since the last call: per room alone, every 25 s with friends.</summary>
        void CrawlDealt(PitRun run, PitSelf you, string where)
        {
            string C(float v) { return v.ToString("0", CultureInfo.InvariantCulture); }
            float shot = 0f, all = 0f; string dealt = ""; foreach (var d in run.DealtWith) { float was; roomDealt.TryGetValue(d.Key, out was); float n = d.Value - was; if (n < 1f) continue; all += n; if (Speed.Pit.PitTools.Shoots(d.Key)) shot += n; dealt += d.Key + " " + C(n) + ", "; } Write("pit-dealt", where + "|" + C(shot) + "|" + C(all) + "|" + dealt.TrimEnd(',', ' ') + "|quick " + you.Tools.Quick + " of " + you.Tools.Reloaded + " reloads"); roomDealt.Clear(); foreach (var p in run.DealtWith) roomDealt[p.Key] = p.Value;
        }
        /// <summary>Alone: how long each room took, what it cost, who cost it.</summary>
        void CrawlRoom(PitStage stage)
        {
            var run = stage.Run; var you = stage.You; var script = run.Script; if (!script.Started) return; string C(float v, string f = "0") { return v.ToString(f, CultureInfo.InvariantCulture); }
            if (roomRun != run) { roomRun = run; roomAt = -1; } if (roomAt == 9999) return; CrawlCost(stage);
            if (script.At >= script.Beats.Length && !script.Done) return; if (script.At != roomAt || script.Done && roomAt < 9999)
            {
                if (roomAt >= 0) { var pains = new List<KeyValuePair<string, float>>(); foreach (var p in script.Pain) { float was; roomPain.TryGetValue(p.Key, out was); if (p.Value - was > .5f) pains.Add(new KeyValuePair<string, float>(p.Key, p.Value - was)); } pains.Sort((a, b) => b.Value.CompareTo(a.Value)); string by = ""; for (int i = 0; i < Mathf.Min(4, pains.Count); i++) by += (i > 0 ? ", " : "") + pains[i].Key + " " + C(pains[i].Value); string bag = ""; foreach (var c in you.Tools.Bag) bag += c.What + " "; Write("pit-room", script.Beats[roomAt].Room + " " + script.Beats[roomAt].Name + "|" + C(script.Seconds - roomBegan) + "|" + C(you.Taken - roomTaken) + "|" + (script.Deaths - roomFalls) + "|" + (roomStuck > 0 ? "PUSHED" : "ok") + "|" + bag.Trim() + "|" + by); CrawlDealt(run, you, script.Beats[roomAt].Room + " " + script.Beats[roomAt].Name); Write("pit-cost", script.Beats[roomAt].Room + " " + script.Beats[roomAt].Name + "|" + CrawlCosts()); }
                roomAt = script.Done ? 9999 : script.At; roomBegan = script.Seconds; roomTaken = you.Taken; roomFalls = script.Deaths; roomStuck = 0; roomPain.Clear(); foreach (var p in script.Pain) roomPain[p.Key] = p.Value; roomDealt.Clear(); foreach (var p in run.DealtWith) roomDealt[p.Key] = p.Value; roomShot = script.Seconds + 1.5f; if (script.Done) return;
            }
            if (script.At >= script.Beats.Length) return; var beat = script.Beats[script.At]; if (script.Seconds >= roomSay) { roomSay = script.Seconds + 3f; Write("pit-doing", beat.Room + " at " + C(script.Seconds - roomBegan) + " s: " + (crawler == null ? "" : crawler.Doing) + " | holds " + (you.Tools.Held == null ? "nothing" : you.Tools.Held.What) + " | health " + C(you.Health) + " | alive " + run.Alive + " | " + (crawler == null || crawler.Aim == null ? "no aim" : crawler.Aim.Kind + " " + C(crawler.Aim.Share * 100f) + " % " + crawler.Aim.Mood)); } if (script.Seconds >= roomShot) { roomShot += Mathf.Max(4f, crawlEvery); if (crawlShots < 99) { Write("pit-picture", (++crawlShots) + " " + beat.Room + " " + beat.Name + " at " + C(script.Seconds - roomBegan) + " s"); Capture(crawlShots); } }
            if (roomStuck == 0 && (script.Seconds - roomBegan > crawlPatience || script.Deaths - roomFalls > 6)) { string left = ""; foreach (var f in run.Foes) if (!f.Dead) left += f.Kind + " " + C(f.Hp) + " hp at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + "; "; roomStuck = 1; roomPush = script.Seconds; roomFails += beat.Room + " "; Write("pit-stuck", beat.Room + " " + beat.Name + ": " + (crawler == null ? "" : crawler.Doing) + " at " + (you.Feet - PitStage.Home).ToString("0.0") + " bound " + script.Bound + ", falls " + (script.Deaths - roomFalls) + "; left " + left); Capture(++crawlShots); }
            if (roomStuck > 0) { foreach (var f in run.Foes.ToArray()) if (!f.Dead && f.Age > 3f) run.Kill(f, -1, Vector3.zero); if (roomStuck == 1 && script.Seconds - roomPush > 70f && !root.PitLoading) { roomStuck = 2; Write("pit-skip", "goes on in the next room"); var bag = new List<string>(); foreach (var c in you.Tools.Bag) bag.Add(c.What); int next = script.At + 1; if (next < script.Beats.Length) root.StartPit(new PitTrip { Slug = stage.Trip.Slug, Level = stage.Trip.Level, Beat = next, Bag = bag }); else Finish("pit-stuck-at-the-end"); } }
        }
        int waveAt = -1, waveFalls, waveKills; float waveBegan, waveTaken; string waveName = "", waveOver = "";
        /// <summary>THE AFTERPARTY has no rooms to count: a line for every wave, and one when the evening is over.</summary>
        void CrawlParty(PitStage stage)
        {
            var party = stage.Run.Script as Speed.Pit.Floors.AfterParty; if (party == null || !party.Started) return; var you = stage.You; string C(float v) { return v.ToString("0", CultureInfo.InvariantCulture); }
            if (party.Fought != waveAt || party.Over && waveOver.Length == 0) { if (waveAt > 0) { string worn = ""; for (int i = 0; you.Wear != null && i < PitWear.Kinds; i++) if (you.Wear[i] > 0) worn += PitWear.Ids[i] + (you.Wear[i] > 1 ? "x" + you.Wear[i] : "") + " "; string bag = ""; foreach (var c in you.Tools.Bag) bag += c.What + " "; Write("pit-wave", waveAt + " " + waveName + "|" + C(party.Seconds - waveBegan) + "|" + C(you.Taken - waveTaken) + "|" + (crawlDowns - waveFalls) + "|" + (party.Kills - waveKills) + "|" + bag.Trim() + "|" + worn.Trim()); } waveAt = party.Fought; waveBegan = party.Seconds; waveTaken = you.Taken; waveFalls = crawlDowns; waveKills = party.Kills; }
            if (waveAt > 0) waveName = party.LastTitle; if (party.Over && waveOver.Length == 0) { waveOver = "wave " + party.Reached; Write("pit-party", party.Band.Name + ": wave " + party.Reached + ", " + party.Kills + " beaten, " + C(party.Seconds) + " s"); } else if (!party.Over) waveOver = "";
        }
        float crawlFast, crawlPatience = 300f, crawlEvery = 30f;
        /// <summary>The host was told to leave: then being home is right for everybody.</summary>
        bool CrawlExpected() { return crawlLeaver == "HOST"; }
        void CrawlRead()
        {
            crawl = Arg("-ashfallNetBotPit"); if (crawl.Length == 0) crawl = "lost-and-found:2:4:1"; var bits = crawl.Split(new[] { ':' }, 5); crawlSlug = bits[0]; crawlFrom = CrawlNumber(bits, 1, 0); crawlTo = CrawlNumber(bits, 2, crawlFrom); crawlLevel = CrawlNumber(bits, 3, 1); if (bits.Length > 4) crawlBag = bits[4];
            int.TryParse(Arg("-ashfallNetBotMembers"), NumberStyles.Integer, CultureInfo.InvariantCulture, out encoreTargetMembers); float.TryParse(Arg("-ashfallNetBotPitRush"), NumberStyles.Float, CultureInfo.InvariantCulture, out crawlRush);
            var hard = Arg("-ashfallNetBotPitHard").Split(':'); if (hard.Length == 2 && int.TryParse(hard[0], out crawlHard)) float.TryParse(hard[1], NumberStyles.Float, CultureInfo.InvariantCulture, out crawlHardAt); else crawlHard = -1;
            var soft = Arg("-ashfallNetBotPitGuns").Split(':'); float old; if (soft.Length == 2 && float.TryParse(soft[0], NumberStyles.Float, CultureInfo.InvariantCulture, out old)) { for (int i = 1; i < PitLevel.All.Length; i++) PitLevel.All[i].Guns = old; float.TryParse(soft[1], NumberStyles.Float, CultureInfo.InvariantCulture, out PitTools.More); }
            float f; if (float.TryParse(Arg("-ashfallNetBotPitFast"), NumberStyles.Float, CultureInfo.InvariantCulture, out f)) crawlFast = f; if (float.TryParse(Arg("-ashfallNetBotPitMost"), NumberStyles.Float, CultureInfo.InvariantCulture, out f)) crawlPatience = f; if (float.TryParse(Arg("-ashfallNetBotPitEvery"), NumberStyles.Float, CultureInfo.InvariantCulture, out f)) crawlEvery = f; var lie = Arg("-ashfallNetBotPitLie").Split(':'); if (lie.Length == 2 && int.TryParse(lie[1], out crawlLieAt)) crawlLiar = lie[0].Replace('_', ' '); var leave = Arg("-ashfallNetBotPitLeave").Split(':'); if (leave.Length == 2) { crawlLeaver = leave[0] = leave[0].Replace('_', ' '); if (leave[0] == Arg("-ashfallNetBotName")) float.TryParse(leave[1], NumberStyles.Float, CultureInfo.InvariantCulture, out crawlLeave); }
        }
        static int CrawlNumber(string[] bits, int at, int other) { int n; return bits.Length > at && int.TryParse(bits[at], out n) ? n : other; }
        /// <summary>What this machine shows right now; places from the stage's home, in decimeters.</summary>
        float crawlWeigh;
        /// <summary>How big the game is by now, and of what there is how much: what only ever grows is a leak.</summary>
        static string CrawlWeighs()
        {
            string whole = "?"; try { foreach (string line in System.IO.File.ReadAllLines("/proc/self/status")) if (line.StartsWith("VmRSS", StringComparison.Ordinal)) whole = (long.Parse(line.Substring(6).Replace("kB", "").Trim(), System.Globalization.CultureInfo.InvariantCulture) >> 10).ToString(System.Globalization.CultureInfo.InvariantCulture); } catch (Exception) { }
            return "process " + whole + " unity " + (UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong() >> 20) + " driver " + (UnityEngine.Profiling.Profiler.GetAllocatedMemoryForGraphicsDriver() >> 20) + " heap " + (UnityEngine.Profiling.Profiler.GetMonoUsedSizeLong() >> 20) + "/" + (UnityEngine.Profiling.Profiler.GetMonoHeapSizeLong() >> 20) + " MB, textures " + Resources.FindObjectsOfTypeAll<Texture>().Length + " meshes " + Resources.FindObjectsOfTypeAll<Mesh>().Length + " materials " + Resources.FindObjectsOfTypeAll<Material>().Length + " clips " + Resources.FindObjectsOfTypeAll<AudioClip>().Length + " objects " + Resources.FindObjectsOfTypeAll<GameObject>().Length;
        }
        static string CrawlSees(PitStage stage)
        {
            var run = stage.Run; var s = new System.Text.StringBuilder(); s.Append(stage.Trip.Slug).Append(' ').Append(run.Script.At).Append(' ').Append(run.Script.RoomNow).Append(' ').Append(run.Script.Started ? 1 : 0).Append(" bodies");
            foreach (var b in run.Bodies) { if (!b.Here) continue; var p = b.Feet - PitStage.Home; s.Append(' ').Append(b.Index).Append(':').Append(Mathf.RoundToInt(p.x * 10f)).Append(':').Append(Mathf.RoundToInt(p.z * 10f)).Append(':').Append(Mathf.RoundToInt(b.Health)).Append(':').Append(b.Down ? 1 : 0); }
            s.Append(" foes"); foreach (var f in run.Foes) { if (f.Dead) continue; var p = f.Pos - PitStage.Home; s.Append(' ').Append(f.Id).Append(':').Append(f.Kind).Append(':').Append(Mathf.RoundToInt(p.x * 10f)).Append(':').Append(Mathf.RoundToInt(p.z * 10f)).Append(':').Append(Mathf.RoundToInt(f.Share * 100f)); }
            int items = 0; foreach (var i in run.Items.All) if (!i.Gone) items++; s.Append(" items ").Append(items).Append(" kbps ").Append(stage.Link == null ? 0 : stage.Link.BytesOut / 125 / Mathf.Max(1, (int)run.Script.Seconds)); return s.ToString();
        }
        string CrawlSum() { return "floors=" + crawlFloors + " beats=" + crawlBeats + " most=" + crawlMost + " downs=" + crawlDowns + " rises=" + crawlRises + " kills=" + crawlKills + " own=" + crawlOwnKills + " wipes=" + (crawlRun == null || crawlRun.Script == null ? 0 : crawlRun.Script.Deaths) + " bad=" + crawlBad + " lines=" + crawlShown + " voiced=" + crawlVoiced + " dealt=" + string.Join("/", Array.ConvertAll(crawlDealt, d => d.ToString("0", CultureInfo.InvariantCulture))); } int crawlShown, crawlVoiced; readonly float[] crawlDealt = new float[4];
        float crawlDry = -1f, dryNext, dryAt = -1f; bool drySeen; int dryBoxes;
        /// <summary>-ashfallNetBotPitDry 30: out of ammunition on purpose; what comes, how near, and how long until there are rounds again (0.5.1).</summary>
        void CrawlDry(PitStage stage, float now)
        {
            if (crawlDry < 0f) { if (!float.TryParse(Arg("-ashfallNetBotPitDry"), NumberStyles.Float, CultureInfo.InvariantCulture, out crawlDry)) crawlDry = 0f; dryNext = now + 8f; } var you = stage.You; if (crawlDry <= 0f || you == null || you.Tools == null) return;
            if (dryAt < 0f) { if (now < dryNext || stage.Run.Alive == 0 || !you.Standing || !you.Tools.AnyGun) return; foreach (var c in you.Tools.Bag) if (c.IsGun) root.Gameplay.PitUnload(c.Gun); PitTools.EmptyPockets(root.Gameplay); dryAt = now; drySeen = false; dryBoxes = you.Rescues; return; }
            if (!drySeen && you.Supply.HasValue) { drySeen = true; Write("pit-dry-box", (you.Rescues > dryBoxes ? "a new one " : "one of the room ") + Vector3.Distance(you.Supply.Value, you.Feet).ToString("0.0", CultureInfo.InvariantCulture) + " m away after " + (now - dryAt).ToString("0.0", CultureInfo.InvariantCulture) + " s"); }
            bool again = you.Tools.Magazines >= .5f; if (!again && now - dryAt < 26f && you.Standing && stage.Run.Alive > 0) return;
            Write("pit-dry", (again ? "rounds again" : !you.Standing ? "went down" : stage.Run.Alive == 0 ? "the fight is over" : drySeen ? "did not fetch it" : "NO BOX") + " after " + (now - dryAt).ToString("0.0", CultureInfo.InvariantCulture) + " s"); dryAt = -1f; dryNext = now + crawlDry;
        }
        string[] crawlMask; float crawlLoudAt, crawlLow = 9f, crawlTop = -1f, crawlHurtAt; int crawlHurt; readonly Dictionary<string, float> crawlAway = new Dictionary<string, float>();
        /// <summary>0.5.4: the sign over a friend's head (health, AWAY) as the others see it, and the game stepping back while somebody talks.</summary>
        void CrawlFriends(PitStage stage, float now)
        {
            if (crawlMask == null) crawlMask = Arg("-ashfallNetBotPitMenu").Replace('_', ' ').Split(':'); float from, take; bool mine = crawlMask.Length == 3 && crawlMask[0] == Arg("-ashfallNetBotName") && float.TryParse(crawlMask[1], NumberStyles.Float, CultureInfo.InvariantCulture, out from) & float.TryParse(crawlMask[2], NumberStyles.Float, CultureInfo.InvariantCulture, out take) && now - crawlDown > from && now - crawlDown < from + take;
            if (mine != PitTest.Masked) { PitTest.Masked = mine; Write("pit-menu", mine ? "open" : "closed"); } if (mine) crawler.enabled = false; float loud = AudioListener.volume; crawlLow = Mathf.Min(crawlLow, loud); crawlTop = Mathf.Max(crawlTop, loud); if (now >= crawlLoudAt) { if (crawlTop >= 0f) Write("pit-loud", crawlLow.ToString("0.00", CultureInfo.InvariantCulture) + " to " + crawlTop.ToString("0.00", CultureInfo.InvariantCulture) + " gain " + VoiceDuck.Gain.ToString("0.00", CultureInfo.InvariantCulture)); crawlLow = 9f; crawlTop = -1f; crawlLoudAt = now + 5f; }
            foreach (var view in root.LanSession.GetComponentsInChildren<R24LanRemoteAvatar>())
            {
                float since; bool known = crawlAway.TryGetValue(view.Actor, out since); if (!view.Away) { if (known) { crawlAway.Remove(view.Actor); Write("pit-back", view.Actor + " shown " + view.Visible); } } else if (!known) { crawlAway[view.Actor] = now + 1.5f; Write("pit-away", view.Actor + " shown " + view.Visible); }
                bool hurt = view.TeamBarsVisible && view.TeamHealth < 90f && now >= crawlHurtAt && crawlHurt < 5, away = view.Away && known && now >= since; if (!hurt && !away) continue; var eye = root.Rig.Head.transform; var to = view.transform.position + Vector3.up * 1.6f - eye.position; if (to.magnitude < 1.5f || to.magnitude > 9f || Physics.Raycast(eye.position, to.normalized, to.magnitude - .8f, ~0, QueryTriggerInteraction.Ignore)) continue;
                var was = eye.rotation; eye.rotation = Quaternion.LookRotation(to); Capture(100 + ++crawlHurt); eye.rotation = was; if (away) crawlAway[view.Actor] = float.PositiveInfinity; else crawlHurtAt = now + 8f; Write("pit-friend", "picture " + (100 + crawlHurt) + " " + view.Actor + " away " + view.Away + " health " + view.TeamHealth.ToString("0", CultureInfo.InvariantCulture) + " at " + to.magnitude.ToString("0.0", CultureInfo.InvariantCulture) + " m, sign: " + view.SignText);
            }
        }
        string crawlLiar = ""; int crawlLieAt; float crawlLain = -1f, crawlBack = -1f;
        void CrawlLies(PitStage stage, float now)
        {
            var script = stage.Run.Script; crawler.Heartless = script.At == crawlLieAt && script.Bound >= 0; if (crawlLiar != Arg("-ashfallNetBotName")) return; var you = stage.You;
            if (crawlLain < 0f && crawler.Heartless && you.Standing && stage.Run.Alive == 0) { crawlLain = now; you.GoDown(); Write("pit-lies", "in room " + stage.Run.Floor.RoomAt(you.Feet)); }
            if (crawlLain > 0f && script.At > crawlLieAt && crawlBack < 0f) crawlBack = now; if (crawlBack > 0f && now - crawlBack > 2f) { crawlBack = float.PositiveInfinity; int room = stage.Run.Floor.RoomAt(you.Feet); Write("pit-lie-end", (room == script.RoomNow && !you.Down ? "PASS" : "FAIL") + " room " + room + " of " + script.RoomNow + " down " + you.Down); }
        }
        partial void FinishCrawl(List<string> pass, List<string> fail)
        {
            PitTest.Driving = false; PitScore.Counted = false; if (crawler != null) crawler.enabled = false; Write("pit-sum", CrawlSum()); Time.captureDeltaTime = 0f; if (mode == "solo") { Check(pass, fail, "went-down", crawlDown > 0f); Check(pass, fail, "came-to-the-end", crawlOver > 0f); Check(pass, fail, "no-room-had-to-be-pushed " + roomFails, roomFails.Length == 0); return; } Check(pass, fail, "second-member", connected); Check(pass, fail, "went-down", crawlDown > 0f); Check(pass, fail, "together", crawlTogether); Check(pass, fail, "no-bad-words", crawlBad == 0);
            if (crawlGone) return; if (CrawlExpected()) { Check(pass, fail, "home-after-the-host-left", crawlStill); return; } Check(pass, fail, "came-to-the-end", crawlOver > 0f); Check(pass, fail, "own-kills", crawlOwnKills > 0 || crawlRush > 0f);
        }
    }
}
#endif
