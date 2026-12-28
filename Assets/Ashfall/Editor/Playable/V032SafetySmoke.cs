#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Safety;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Report and block (0.3.2) in the real game: hosts a LAN room, lets real guests in over 127.0.0.1, opens the player card on the map
    /// and presses every button with the map laser, walks through SETTINGS / PLAYERS with the menu pointer, joins a room that has a
    /// blocked player in it, and delivers reports to a small web server on this computer. Never the real service.
    ///   tools/safety-smoke.sh game DIR      (DIR/game.txt, last line "SAFETY GAME PASS"; pictures beside it)
    /// </summary>
    [InitializeOnLoad]
    public static class V032SafetySmoke
    {
        const string Key = "Speed.V032SafetySmoke"; const BindingFlags Any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        const string Me = "local-me-00000000000001", Ann = "local-ann-0000000000001", Bob = "Bob8dE6gH9jK2mN5pQ8sT1vW4yZ7", Zoe = "local-zoe-0000000000001", Cat = "local-cat-0000000000001", Odd = "Zoë 世界 ★";
        static R23PlayableLoop loop; static double deadline; static readonly Stack<IEnumerator> work = new Stack<IEnumerator>(); static bool begun; static string output, books;
        static readonly List<string> lines = new List<string>(); static readonly List<R24LanPeer> peers = new List<R24LanPeer>(); static int failures;
        static V032SafetySmoke() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false;
            SessionState.SetInt(Key + ".http", (int)PlayerSettings.insecureHttpOption); PlayerSettings.insecureHttpOption = InsecureHttpOption.AlwaysAllowed; // the web server of this test speaks plain http
            SessionState.SetBool(Key, true); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (!SessionState.GetBool(Key, false)) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { deadline = EditorApplication.timeSinceStartup + 240; EditorApplication.update += Step; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseBool(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; PlayerSettings.insecureHttpOption = (InsecureHttpOption)SessionState.GetInt(Key + ".http", 0);
                EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2);
            }
        }
        static void Step()
        {
            if (loop == null) loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
            if (!begun && (loop == null || !loop.Ready && loop.Failure == null) && EditorApplication.timeSinceStartup < deadline) return;
            bool more = true;
            try
            {
                if (!begun) { begun = true; if (loop == null || !loop.Ready) throw new Exception("Boot failed " + loop?.Failure); output = R23PlayableBuild.Argument("-safetyOutput"); Directory.CreateDirectory(output); work.Push(All()); }
                if (EditorApplication.timeSinceStartup > deadline) throw new TimeoutException("took too long");
                double now = Time.realtimeSinceStartupAsDouble; foreach (var p in peers.ToArray()) if (p.Lobby.State != R24LanLobbyState.Offline) p.Tick(now);
                if (work.Peek().MoveNext()) { var inner = work.Peek().Current as IEnumerator; if (inner != null) work.Push(inner); } else work.Pop();
                more = work.Count > 0; if (!more) { SessionState.SetBool(Key + ".pass", failures == 0); lines.Add(failures == 0 ? "SAFETY GAME PASS" : "SAFETY GAME FAIL: " + failures); }
            }
            catch (Exception e) { Debug.LogException(e); lines.Add("SAFETY GAME FAIL: " + e.Message); more = false; }
            if (more) return;
            try { foreach (var p in peers) p.Dispose(); loop.LanSession.Leave(); Web.Close(); } catch (Exception e) { Debug.LogException(e); }
            if (output != null) File.WriteAllLines(Path.Combine(output, "game.txt"), lines);
            EditorApplication.update -= Step; EditorApplication.isPlaying = false;
        }
        static void Need(bool ok, string what) { lines.Add((ok ? "ok   " : "FAIL ") + what); if (!ok) { failures++; Debug.LogError("SAFETY " + what); } }
        static void Must(bool ok, string what) { if (!ok) throw new InvalidOperationException(what); lines.Add("ok   " + what); }
        static IEnumerator Until(Func<bool> done, float seconds = 8) { double until = Time.realtimeSinceStartupAsDouble + seconds; while (!done() && Time.realtimeSinceStartupAsDouble < until) yield return null; }
        static IEnumerator Wait(float seconds) { return Until(() => false, seconds); }

        // ---------- the guests ----------
        static R24LanPeer Join(string name, string id) { var p = R24LanPeer.Join("127.0.0.1", name, Time.realtimeSinceStartupAsDouble, playerId: id); peers.Add(p); return p; }
        static int People(R24LanLobby lobby) { int n = 0; if (lobby != null) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) n++; return n; }
        static bool In(R24LanPeer p) { return p.Lobby.State == R24LanLobbyState.Connected; }
        static bool Out(R24LanPeer p) { return p.Lobby.State == R24LanLobbyState.Offline; }
        static void Gone(R24LanPeer p) { peers.Remove(p); p.Dispose(); }
        static R24LanMember Row(string id) { var lobby = loop.LanSession.Lobby; if (lobby != null) foreach (var m in lobby.Members) if (m.PlayerId == id) return m; return null; }
        static readonly byte[] Talk = R26VoiceCodec.EncodePacket(new float[R26VoiceCodec.PacketSamples], R26VoiceCodec.FramesPerPacket, true);
        /// <summary>These speak for a second and a half; heard[actor] = frames in which the game showed them talking.</summary>
        static IEnumerator Speak(Dictionary<string, int> heard, params R24LanPeer[] who)
        {
            heard.Clear(); double start = Time.realtimeSinceStartupAsDouble, next = start;
            while (Time.realtimeSinceStartupAsDouble < start + 1.5)
            {
                if (Time.realtimeSinceStartupAsDouble >= next) { next += .04; foreach (var p in who) p.Lobby.PublishVoice(Talk); }
                foreach (var m in loop.LanSession.Lobby.Members) if (loop.Voice.Speaking(m.Actor)) { int n; heard.TryGetValue(m.Actor, out n); heard[m.Actor] = n + 1; }
                yield return null;
            }
            yield return Wait(R26VoiceCodec.SpeakingSeconds + .2f);
        }
        static int From(Dictionary<string, int> heard, string actor) { int n; return heard.TryGetValue(actor, out n) ? n : 0; }

        // ---------- the map and its card ----------
        static R24TacticalMap Map { get { return loop.TacticalMap; } }
        static void OpenMap()
        {
            Map.Sample(false, true); Map.Sample(true, true); if (!Map.Opened) throw new Exception("the map did not open");
            var head = loop.Rig.Head.transform; var hand = (Transform)typeof(R24TacticalMap).GetMethod("SupportHand", Any).Invoke(Map, null); var flat = Vector3.ProjectOnPlane(head.forward, Vector3.up).normalized; var side = Vector3.Cross(Vector3.up, flat);
            hand.position = head.position + flat * .30f - Vector3.up * .25f + side * (hand == loop.Rig.Left ? -.12f : .12f); hand.rotation = Quaternion.LookRotation(flat + Vector3.up * .2f, Vector3.up); typeof(R24TacticalMap).GetMethod("Anchor", Any).Invoke(Map, null); Map.Refresh();
        }
        /// <summary>One press with the map laser: point, pull, let go. Caption of a chip (the name) or of a card button.</summary>
        static void Laser(string caption, bool chip = false, bool atOnce = false)
        {
            if (!atOnce) typeof(R24TacticalMap).GetField("reasonsFrom", Any).SetValue(Map, 0f); // as if half a second had passed
            Map.Refresh(); Vector3 at = Vector3.zero, world; int kind; string name; bool found = false; var there = new List<string>();
            for (int i = 0; i < Map.VoiceButtonCount; i++) if (Map.TryReadVoiceButton(i, out world, out kind, out name)) { there.Add(name); if (name == caption && chip == kind < R24TacticalMap.CardMute) { at = world; found = true; } }
            if (!found) throw new InvalidOperationException("no button \"" + caption + "\" on the map, there are: " + string.Join(", ", there));
            var from = loop.Rig.Head.transform.position + new Vector3(.1f, -.1f, 0); int before = Map.LaserPresses;
            Map.StepLaser(from, at - from, 0, true, 1); Map.StepLaser(from, at - from, 1, true, 1); Map.StepLaser(from, at - from, 0, true, 1); Map.StepLaser(from, Vector3.up, 0, false, 1);
            if (Map.LaserPresses != before + 1) throw new InvalidOperationException("the laser did not press " + caption); Map.Refresh();
        }
        static void OpenCard(string name) { OpenMap(); Map.CloseCard(); Laser(name, true); if (Map.Card != R24TacticalMap.CardStep.Main) throw new InvalidOperationException("no card for " + name); }
        static void Card(R24TacticalMap.CardStep step, string title, string what) { Need(Map.Card == step && Map.CardTitle == title, what + " (" + Map.Card + ": " + Map.CardTitle + " / " + Map.CardSays + ")"); }

        static Camera eye;
        static void Aim(Vector3 from, Vector3 at, float fov, float aspect)
        {
            if (eye == null) { eye = new GameObject("Safety eye").AddComponent<Camera>(); eye.enabled = false; eye.GetUniversalAdditionalCameraData().allowXRRendering = false; }
            var head = loop.Rig.Head; eye.cullingMask = head.cullingMask | 1 << 5; eye.clearFlags = head.clearFlags; eye.backgroundColor = head.backgroundColor; eye.nearClipPlane = .05f; eye.farClipPlane = 500; eye.fieldOfView = fov; eye.aspect = aspect;
            eye.transform.SetPositionAndRotation(from, Quaternion.LookRotation(at - from, Vector3.up));
        }
        /// <summary>The sheet and the card from the player's eye: Quest 3 pixels (about 23 a degree), cut to the sheet.</summary>
        static void ShootMap(string name)
        {
            for (int i = 0; i < 3; i++) Map.Refresh(); int cut = 0; string which = "";
            foreach (var t in Map.CardLabels) { t.ForceMeshUpdate(); if (t.isTextTruncated || t.isTextOverflowing) { cut++; which += " [" + t.text + "]"; } }
            Need(cut == 0, name + ": no words cut off on the card" + which); bool front = true; if (Map.Card != R24TacticalMap.CardStep.Closed) foreach (var r in Map.Board.Find("Sheet/Player card").GetComponentsInChildren<Renderer>()) front &= r.sortingOrder == R24TacticalMap.SheetSortingOrder + 1; Need(front, name + ": the card lies on top with all its parts");
            var head = loop.Rig.Head.transform; Aim(head.position, Map.Board.position - Map.Board.up * .09f, 56, 1); var hidden = new List<Renderer>();
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>()) if (r.enabled && !r.transform.IsChildOf(Map.Board) && r.bounds.size.magnitude < 2.5f && (r.bounds.center - head.position).magnitude < 1.3f) { r.enabled = false; hidden.Add(r); }
            try { V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"), 1440, 1440); Aim(head.position, Map.Board.position - Map.Board.up * .06f - Map.Board.right * .10f, 58, 1.5f); V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + "-wide.png"), 1920, 1280); } finally { foreach (var r in hidden) if (r != null) r.enabled = true; }
        }

        // ---------- SETTINGS / PLAYERS ----------
        static R23VrUI UI { get { return loop.UI; } }
        static ZineControl Chip(string caption, int nth = 0) { foreach (var c in UI.ZineControls) if (c != null && c.isActiveAndEnabled && c.name == "Chip " + caption && nth-- == 0) return c; return null; }
        static bool Reads(string text) { foreach (var t in UI.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.renderer.enabled && t.text.IndexOf(text, StringComparison.Ordinal) >= 0) return true; return false; }
        static int Rows(string caption) { int n = 0; foreach (var c in UI.ZineControls) if (c != null && c.isActiveAndEnabled && c.name == "Chip " + caption) n++; return n; }
        /// <summary>One press with the menu pointer, through the same ray test the game uses.</summary>
        static void Press(string caption, int nth = 0)
        {
            var c = Chip(caption, nth); if (c == null) throw new InvalidOperationException("no chip \"" + caption + "\" on the page"); c.Snap(); Physics.SyncTransforms(); var from = c.transform.position - c.transform.forward * .5f; bool fired = false; Action seen = () => fired = true; c.Activated += seen;
            UI.UpdatePointer(1, from, c.transform.forward, false); UI.UpdatePointer(1, from, c.transform.forward, true); UI.UpdatePointer(1, from, c.transform.forward, false); if (c != null) c.Activated -= seen; if (!fired) throw new InvalidOperationException("the pointer did not press " + caption);
        }
        static IEnumerator Page(string name)
        {
            yield return Wait(.45f); foreach (var c in UI.ZineControls) if (c != null) c.Snap(); int cut = 0; string which = "";
            foreach (var t in UI.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.renderer != null && t.renderer.enabled && t.color.a > .01f) { t.ForceMeshUpdate(); if (t.isTextTruncated || t.isTextOverflowing) { cut++; which += " [" + t.text + "]"; } }
            ZineControl back = Chip("BACK"); if (back != null) foreach (var t in UI.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.renderer != null && t.renderer.enabled && t.text.Length > 0 && !t.transform.IsChildOf(back.transform)) { var b = back.transform.InverseTransformPoint(t.transform.TransformPoint(t.textBounds.min)); if (Mathf.Abs(b.x) < back.Size.x * .5f && Mathf.Abs(b.y) < back.Size.y * .5f) { cut++; which += " [under BACK: " + t.text + "]"; } }
            Need(cut == 0, name + ": no words cut off on the page" + which); var head = loop.Rig.Head.transform.position; Aim(head, UI.ZineWallRoot.position, 62, 1.25f); V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"), 1800, 1440);
        }

        // ---------- a web server that stands in for Cloud Save ----------
        static class Web
        {
            internal static int Port, Answer = 200; internal static readonly List<string> Requests = new List<string>(); static HttpListener listener; static readonly List<HttpListenerContext> held = new List<HttpListenerContext>();
            internal static string Address { get { return "http://127.0.0.1:" + Port; } }
            internal static void Open()
            {
                var probe = new TcpListener(IPAddress.Loopback, 0); probe.Start(); Port = ((IPEndPoint)probe.LocalEndpoint).Port; probe.Stop();
                listener = new HttpListener(); listener.Prefixes.Add(Address + "/"); listener.Start(); new Thread(Serve) { IsBackground = true }.Start();
            }
            static void Serve()
            {
                while (true)
                {
                    HttpListenerContext c; try { c = listener.GetContext(); } catch (Exception) { return; }
                    try
                    {
                        string body; using (var r = new StreamReader(c.Request.InputStream, new UTF8Encoding(false))) body = r.ReadToEnd();
                        lock (Requests) Requests.Add(c.Request.HttpMethod + "\n" + c.Request.Url.AbsolutePath + "\n" + c.Request.Headers["Authorization"] + "\n" + c.Request.ContentType + "\n" + body);
                        if (c.Request.Url.AbsolutePath.Contains("/silent/")) { held.Add(c); continue; } // takes the report and never answers
                        c.Response.StatusCode = Answer; if (Answer == 302) c.Response.RedirectLocation = Address + "/elsewhere"; c.Response.Close();
                    }
                    catch (Exception) { }
                }
            }
            internal static string Last { get { lock (Requests) return Requests.Count == 0 ? "" : Requests[Requests.Count - 1]; } }
            internal static int Count { get { lock (Requests) return Requests.Count; } }
            internal static void Close() { if (listener != null) { listener.Close(); listener = null; } }
        }
        static SafetyCloudSink Cloud(string project) { return new SafetyCloudSink(Web.Address, project, () => Task.FromResult(new SafetyCloudSink.Account { Player = "player-1", Token = "test-token" })); }
        sealed class Rooms : IRoomDirectory
        {
            internal PublicRoom Published; static readonly Task Done = Task.CompletedTask;
            public Task<string> Publish(PublicRoom room, string build) { Published = room; return Task.FromResult("row-1"); }
            public Task Update(string id, PublicRoom room, string build) { Published = room; return Done; }
            public Task Heartbeat(string id) { return Done; }
            public Task Remove(string id) { return Done; }
            public Task<PublicRoom[]> List(string build, int count) { string map = loop.Map.MapId; return Task.FromResult(new[] { new PublicRoom("1", "Ann", "AAAAAA", map, 2, 8, false, Ann), new PublicRoom("2", "Bob", "BBBBBB", map, 3, 8, false, Bob), new PublicRoom("3", "An older game", "CCCCCC", map, 1, 8, false) }); }
        }

        static IEnumerator All()
        {
            books = Path.Combine(output, "books"); if (Directory.Exists(books)) Directory.Delete(books, true); Web.Open(); var mode = R26VoiceSettings.Mode; bool pump = loop.Gameplay.ExternalInputPump;
            SafetyDesk.UseForTests(books, Cloud("project-1"), Me); loop.Gameplay.ExternalInputPump = true; loop.Gameplay.NotifyFocus(true); loop.Rig.Head.transform.localPosition = Vector3.up * 1.7f; loop.ReturnToLobby();
            bool? silent = null; Cloud("silent").Send(Sample("silent"), ok => silent = ok); // no answer for 20 seconds; looked at in the end
            try
            {
                yield return Empty(); yield return Host(); yield return Pages(); yield return Guest(); yield return List(); yield return Post(); yield return TwoGames();
                yield return Until(() => silent.HasValue, 25); Need(silent == false, "a service that never answers counts as not delivered");
            }
            finally { R26VoiceSettings.SetMode(mode); loop.Gameplay.ExternalInputPump = pump; }
        }
        static SafetyReport Sample(string map) { return new SafetyReport { Id = Guid.NewGuid().ToString("N"), When = DateTime.UtcNow, Reason = SafetyReason.Harassment, ReporterId = Me, ReporterName = "Me", ReportedId = Bob, ReportedName = "Bob", Room = "ABC123", Map = map, Mode = "LOBBY", Build = "0.3.2" }; }

        static IEnumerator Empty()
        {
            UI.OpenPlayers(false); Need(Reads("NOBODY YET"), "PLAYERS says so when nobody was met"); yield return Page("players-empty"); Press("BLOCKED  0"); Need(Reads("NOBODY"), "and when nobody is blocked"); yield return Page("players-none-blocked");
        }

        static IEnumerator Host()
        {
            loop.ReturnToLobby(); R26VoiceSettings.SetMode(R26VoiceChatMode.Everyone); loop.LanSession.Host(); Must(loop.LanSession.Hosting, "the game hosts a LAN room");
            var ann = Join("Ann", Ann); var bob = Join("Bob", Bob); var zoe = Join(Odd, Zoe); var cat = Join("WWWWWWWWWWWWWWWW", Cat); yield return Until(() => In(ann) && In(bob) && In(zoe) && In(cat) && People(loop.LanSession.Lobby) == 5, 12); Must(People(loop.LanSession.Lobby) == 5, "four guests over real sockets");
            yield return Wait(.3f); string annActor = ann.Lobby.OwnActor, bobActor = bob.Lobby.OwnActor, catName = Row(Cat).Name; Need(Row(Ann).Name == "Ann" && Row(Zoe).Name == Odd, "their names and ids are in the room"); Need(SafetyDesk.Book.Recent.Count == 4, "all four stand under MET LATELY"); var heard = new Dictionary<string, int>();
            yield return Speak(heard, ann, bob); Need(From(heard, annActor) > 5 && From(heard, bobActor) > 5, "Ann and Bob are heard (" + From(heard, annActor) + ", " + From(heard, bobActor) + " frames)");

            // Mute: two presses, for tonight.
            OpenMap(); Map.CloseCard(); ShootMap("map-chips"); Laser("Bob", true); Card(R24TacticalMap.CardStep.Main, "Bob", "first press opens Bob's card"); ShootMap("card"); Laser("MUTE"); Need(loop.Voice.MutedActor(bobActor) && Map.CardSays.StartsWith("Muted"), "second press mutes Bob"); ShootMap("card-muted");
            yield return Speak(heard, ann, bob); Need(From(heard, annActor) > 5 && !SafetyDesk.IsBlocked(Bob), "Ann is still heard, and Bob is muted but not blocked"); OpenCard("Bob"); Laser("UNMUTE"); Need(!loop.Voice.MutedActor(bobActor), "UNMUTE takes it back"); Laser("CLOSE"); Need(Map.Card == R24TacticalMap.CardStep.Closed, "CLOSE closes the card");
            Laser("Ann", true); Laser("Zoë 世界 ★", true); Card(R24TacticalMap.CardStep.Main, Odd, "another chip changes the card; an odd name stands on it"); ShootMap("card-odd-name"); Laser(Odd, true); Need(Map.Card == R24TacticalMap.CardStep.Closed, "the same chip again closes it"); Laser(catName, true); ShootMap("card-long-name"); Laser("REPORT"); ShootMap("card-report-long-name"); Laser("BACK"); Card(R24TacticalMap.CardStep.Main, catName, "BACK goes back to the card");

            // Report: one reason, no typing, then the question. The outbox holds it and nothing but it.
            Web.Answer = 503; OpenCard("Bob"); Laser("REPORT"); Card(R24TacticalMap.CardStep.Report, "REPORT Bob", "REPORT asks what happened"); ShootMap("card-report"); foreach (string words in SafetyRules.ReasonWords) Need(HasButton(words), "a reason on the card: " + words);
            Laser("BACK"); Laser("REPORT"); Laser("SOMETHING ELSE", false, true); Need(Map.Card == R24TacticalMap.CardStep.Report && SafetyDesk.Book.Waiting.Count == 0, "a double press on REPORT does not send a reason");
            Laser("HATE OR THREATS"); Card(R24TacticalMap.CardStep.Thanks, "THANK YOU", "one press files it"); Need(Map.CardSays.EndsWith("Block this player too?"), "and asks about blocking"); ShootMap("card-thanks"); Laser("NO"); Need(Map.Card == R24TacticalMap.CardStep.Closed && !SafetyDesk.IsBlocked(Bob), "NO closes the card and blocks nobody");
            var waiting = SafetyDesk.Book.Waiting; Must(waiting.Count == 1, "one report waits"); var r = waiting[0]; Need(r.ReportedId == Bob && r.ReportedName == "Bob" && r.ReporterId == Me && r.Reason == SafetyReason.Threats && r.Room == "LAN" && !r.PublicRoom && r.Map == loop.LanSession.Lobby.RoomMapId && r.Mode == "LOBBY" && r.Build == Application.version, "it says who, whom, why, where and which build (" + r.Room + ", " + r.Map + ", " + r.Mode + ", " + r.Build + ")");
            OpenCard("Bob"); Laser("REPORT"); Laser("HATE OR THREATS"); Card(R24TacticalMap.CardStep.Thanks, "ALREADY REPORTED", "the same again is not a second report"); Need(SafetyDesk.Book.Waiting.Count == 1, "still one"); ShootMap("card-already"); Laser("CLOSE");
            foreach (string words in new[] { "CHEATING", "SEXUAL CONTENT", "HARASSMENT", "BAD NAME", "SOMETHING ELSE" }) { OpenCard("Bob"); Laser("REPORT"); Laser(words); if (Map.CardTitle != "THANK YOU") throw new InvalidOperationException(words + ": " + Map.CardTitle); Laser("NO"); } Need(SafetyDesk.Book.Waiting.Count == 6, "every reason files its own report");
            yield return Until(() => SafetyDesk.Post.Failed > 0); Need(SafetyDesk.Post.Failed == 1 && SafetyDesk.Book.Waiting.Count == 6 && SafetyDesk.Post.Rounds == 1, "the service said 503: one try, all six still wait");

            // Block: asked once, Bob goes and stays out, the others notice nothing.
            OpenCard("Bob"); Laser("BLOCK"); Card(R24TacticalMap.CardStep.AskBlock, "BLOCK Bob?", "BLOCK asks once"); ShootMap("card-ask-block"); Laser("NO"); Card(R24TacticalMap.CardStep.Main, "Bob", "NO goes back"); Laser("BLOCK"); Laser("BLOCK"); Card(R24TacticalMap.CardStep.Done, "BLOCKED", "BLOCK blocks"); ShootMap("card-blocked"); Laser("DONE");
            yield return Until(() => Out(bob) && Row(Bob) == null); Need(Out(bob) && Row(Bob) == null && In(ann) && In(zoe) && In(cat), "Bob is out of the room, the others stay"); Gone(bob); bob = Join("Somebody", Bob); yield return Until(() => Out(bob)); Need(Out(bob) && Row(Bob) == null && loop.LanSession.Lobby.JoinsRefused == 1, "under another name Bob is refused"); Gone(bob);
            Need(string.IsNullOrEmpty(UI.RoomNotice) || UI.RoomNotice.IndexOf("blocked", StringComparison.OrdinalIgnoreCase) < 0, "no line about blocked players after a block made here");

            // Kick: this room only.
            OpenCard(Odd); Laser("KICK"); Card(R24TacticalMap.CardStep.AskKick, "KICK " + Odd + "?", "KICK asks once"); ShootMap("card-ask-kick"); Laser("KICK"); Card(R24TacticalMap.CardStep.Kicked, "KICKED", "KICK kicks"); ShootMap("card-kicked"); Laser("NO"); Need(!SafetyDesk.IsBlocked(Zoe), "and does not block"); yield return Until(() => Out(zoe)); Need(Out(zoe), "Zoë is out"); Gone(zoe);
            zoe = Join(Odd, Zoe); yield return Until(() => Out(zoe)); Need(Out(zoe), "and cannot come back to this room"); Gone(zoe);

            // Unblock on the page, and Bob can come in again. After that a block out of the thank-you.
            SafetyDesk.Unblock(Bob); bob = Join("Bob", Bob); yield return Until(() => In(bob) && Row(Bob) != null); Need(In(bob), "unblocked, Bob can come in"); yield return Wait(.2f); OpenCard("Bob"); Laser("KICK"); Laser("KICK"); Laser("BLOCK"); Card(R24TacticalMap.CardStep.Done, "BLOCKED", "after a kick BLOCK needs no second question"); Laser("UNBLOCK"); Need(!SafetyDesk.IsBlocked(Bob), "UNBLOCK stands beside DONE"); yield return Until(() => Out(bob)); Gone(bob);
            R24TacticalMap.LoungeCourse = () => "static"; try { OpenCard("Ann"); ShootMap("card-on-track-sheet"); Laser("REPORT"); ShootMap("card-report-on-track-sheet"); } finally { R24TacticalMap.LoungeCourse = null; Map.CloseCard(); }
            Need(People(ann.Lobby) == 3 && ann.Lobby.RejectedFrames == 0 && In(cat), "Ann saw nothing odd in all that"); Gone(ann); Gone(cat); loop.LanSession.Leave(); yield return Wait(.2f);
        }
        static bool HasButton(string caption) { Vector3 w; int k; string n; for (int i = 0; i < Map.VoiceButtonCount; i++) if (Map.TryReadVoiceButton(i, out w, out k, out n) && n == caption) return true; return false; }

        static IEnumerator Pages()
        {
            var place = new SafetyPlace { Room = "K7PQ2M", Map = "forge:amp-sky", Mode = "FREE-FOR-ALL", Public = true }; string[] names = { "MARA", "jones_77", "<b>Bold</b>", "Señor Ñandú", "WWWWWWWWWWWWWWWW", "Привет", "李雷", "OZ", "PIP", "Doc", "Nine Lives", "TREBLE" };
            for (int i = 0; i < names.Length; i++) SafetyDesk.Met("local-past-" + i.ToString("0000000000"), names[i], place); SafetyDesk.Block("local-past-0000000001", "jones_77"); loop.ReturnToLobby(); UI.OpenPlayers(false); Need(Reads("TREBLE") && Rows("REPORT") == 6, "six people on the first page, the last one met on top"); yield return Page("players");
            for (int page = 1; page < 3; page++) { typeof(R23VrUI).GetField("playersPage", Any).SetValue(UI, page); typeof(R23VrUI).GetMethod("Build", Any, null, Type.EmptyTypes, null).Invoke(UI, null); yield return Page("players-" + (page + 1)); }
            Need(Rows("REPORT") == SafetyDesk.Book.Recent.Count - 12, "the last page has the rest (" + Rows("REPORT") + ")"); UI.OpenPlayers(false); Press("BLOCK"); Need(SafetyDesk.IsBlocked("local-past-0000000011"), "one press on BLOCK blocks the first row"); Need(Rows("UNBLOCK") >= 1, "and the row offers UNBLOCK"); Press("UNBLOCK"); Need(!SafetyDesk.IsBlocked("local-past-0000000011"), "UNBLOCK takes it back");
            Press("REPORT"); Need(Reads("REPORT TREBLE") && Rows("CHEATING") == 1 && Rows("SOMETHING ELSE") == 1, "REPORT asks for the reason"); yield return Page("players-report"); int before = SafetyDesk.Book.Waiting.Count; Press("CHEATING"); var last = SafetyDesk.Book.Waiting[SafetyDesk.Book.Waiting.Count - 1];
            Need(SafetyDesk.Book.Waiting.Count == before + 1 && last.ReportedName == "TREBLE" && last.Room == "K7PQ2M" && last.PublicRoom && last.Mode == "FREE-FOR-ALL", "the report names the room they met in"); Need(Reads("THANK YOU") && Reads("Block this player too?"), "thanks, and the question"); yield return Page("players-thanks"); Press("BLOCK"); Need(SafetyDesk.IsBlocked("local-past-0000000011"), "BLOCK there blocks");
            Press("BLOCKED  2"); Need(Rows("UNBLOCK") == 2 && Rows("BLOCK") == 0, "the blocked list holds both"); yield return Page("players-blocked"); Press("UNBLOCK", 1); Need(SafetyDesk.Book.Blocked.Count == 1, "UNBLOCK empties a row"); Press("REPORT"); typeof(R23VrUI).GetMethod("PlayersBack", Any).Invoke(UI, null); Need(Rows("UNBLOCK") == 1, "BACK inside the report goes to the list");
            for (int i = 0; i < 3; i++) SafetyDesk.Unblock("local-past-000000000" + i); SafetyDesk.Unblock("local-past-0000000011");
        }

        static IEnumerator Guest()
        {
            // A friend hosts, a blocked player is already in there.
            SafetyDesk.Block(Bob, "Bob"); loop.ReturnToLobby(); var ann = R24LanPeer.Host("WARP SPEED FRIENDS", "Ann", loop.Map.MapId, loop.Map.ManifestSha256, playerId: Ann); peers.Add(ann); ann.Lobby.SyncHostVoiceConfig(R26VoiceChatMode.Everyone, 40, true); var bob = Join("Bob", Bob); yield return Until(() => In(bob)); Must(In(bob), "a friend hosts and Bob is there");
            loop.LanSession.Join("127.0.0.1"); yield return Until(() => loop.LanSession.Lobby != null && loop.LanSession.Lobby.State == R24LanLobbyState.Connected && Row(Bob) != null); Must(Row(Bob) != null, "the game joins that room"); yield return Until(() => !string.IsNullOrEmpty(UI.RoomNotice)); Need(string.Equals(UI.RoomNotice, R24LanSession.BlockedHereNotice, StringComparison.OrdinalIgnoreCase), "one line says a blocked player is here (\"" + UI.RoomNotice + "\")");
            Need(Row(Bob).Name == SafetyRules.BlockedName && Row(Bob).RealName == "Bob" && Row(Ann).Name == "Ann", "Bob reads BLOCKED PLAYER, Ann reads Ann"); yield return Wait(.4f); if (UI.ZineWallRoot != null) yield return Page("room-notice");
            var heard = new Dictionary<string, int>(); int packets = loop.Voice.ReceivedPackets; yield return Speak(heard, ann, bob); int got = loop.Voice.ReceivedPackets - packets, dropped = loop.LanSession.Lobby.VoiceBlocked; Need(From(heard, ann.Lobby.OwnActor) > 5 && From(heard, bob.Lobby.OwnActor) == 0 && dropped > 20 && got <= 40, "Ann is heard; Bob's packets are dropped undecoded (" + got + " decoded, " + dropped + " dropped)");
            OpenMap(); Map.CloseCard(); ShootMap("map-blocked-chip"); Laser(SafetyRules.BlockedName, true); Card(R24TacticalMap.CardStep.Main, SafetyRules.BlockedName, "the card does not tell the name"); Need(!HasButton("MUTE") && !HasButton("KICK") && HasButton("UNBLOCK") && HasButton("REPORT"), "it offers UNBLOCK and REPORT, no KICK in a friend's room"); ShootMap("card-blocked-player"); Laser("UNBLOCK"); Need(!SafetyDesk.IsBlocked(Bob), "UNBLOCK there works"); yield return Wait(.3f); Need(Row(Bob).Name == "Bob", "and the name is back"); yield return Speak(heard, bob); Need(From(heard, bob.Lobby.OwnActor) > 5, "and the voice");
            OpenCard("Bob"); Laser("BLOCK"); Laser("BLOCK"); Laser("DONE"); yield return Wait(.3f); Need(Row(Bob) != null && Row(Bob).Blocked && In(bob), "blocking in a friend's room hides Bob and leaves Bob there"); Gone(bob); yield return Until(() => Row(Bob) == null); loop.LanSession.Leave(); Gone(ann); yield return Wait(.2f);
        }

        static IEnumerator List()
        {
            var service = new Rooms(); var field = typeof(R24LanSession).GetField("directory", Any); var old = field.GetValue(loop.LanSession); var flow = new R26RoomDirectoryFlow(service, R24LanPeer.LobbyContent); field.SetValue(loop.LanSession, flow);
            try
            {
                flow.Refresh(Time.realtimeSinceStartupAsDouble); yield return Until(() => { flow.Pump(Time.realtimeSinceStartupAsDouble); return flow.ListState == RoomListState.Ready; }); var shown = loop.LanSession.PublicRooms;
                Need(shown.Length == 2 && shown[0].Name == "Ann" && shown[1].Name == "An older game", "the room list leaves out the blocked host (" + shown.Length + " of " + flow.Rooms.Length + ")"); SafetyDesk.Unblock(Bob); Need(loop.LanSession.PublicRooms.Length == 3, "and shows the room again after an unblock");
            }
            finally { field.SetValue(loop.LanSession, old); }
        }

        /// <summary>A second game on this data folder: another process holds the first place, so this one is number two and has another id.</summary>
        static IEnumerator TwoGames()
        {
            string path = Path.Combine(output, "games.lock"); File.WriteAllBytes(path, new byte[0]); var claim = typeof(SafetyDesk).GetMethod("Claim", BindingFlags.Static | BindingFlags.NonPublic); var held = typeof(SafetyDesk).GetField("copyLock", BindingFlags.Static | BindingFlags.NonPublic); var mine = held.GetValue(null);
            Func<int> place = () => { int at = (int)claim.Invoke(null, new object[] { path }); ((FileStream)held.GetValue(null)).Dispose(); return at; };
            var start = new System.Diagnostics.ProcessStartInfo("python3", "-c \"import fcntl,sys;f=open(sys.argv[1],'r+b');fcntl.lockf(f,fcntl.LOCK_EX|fcntl.LOCK_NB,1,0);print('held',flush=True);sys.stdin.read()\" \"" + path + "\"") { UseShellExecute = false, RedirectStandardInput = true, RedirectStandardOutput = true };
            using (var other = System.Diagnostics.Process.Start(start))
            {
                try { Must(other.StandardOutput.ReadLine() == "held", "another game runs on the same data folder"); int second = place(); Need(second == 1 && SafetyRules.CopyId(Me, second) != Me && SafetyRules.ValidId(SafetyRules.CopyId(Me, second)), "this one is the second and goes by another id"); }
                finally { other.StandardInput.Close(); if (!other.WaitForExit(5000)) other.Kill(); }
            }
            Need(place() == 0, "when the other game ends, or crashes, its place is free again"); held.SetValue(null, mine); yield break;
        }

        /// <summary>The way out of the headset, against a web server on this computer.</summary>
        static IEnumerator Post()
        {
            foreach (int code in new[] { 200, 400, 401, 403, 429, 500, 302 }) { Web.Answer = code; bool? got = null; var sink = Cloud("project-1"); int before = Web.Count; sink.Send(Sample("forge:amp-sky"), ok => got = ok); yield return Until(() => got.HasValue, 25); Need(got == (code == 200) && Web.Count == before + 1, "the service answers " + code + ": " + (got == true ? "delivered" : "waits")); }
            var parts = Web.Last.Split('\n'); Need(parts[0] == "POST" && parts[1] == "/v1/data/projects/project-1/players/player-1/items" && parts[2] == "Bearer test-token" && parts[3].StartsWith("application/json"), "address, token and kind of the request are right (" + parts[1] + ")");
            var body = ProgressionJson.Parse(parts[4]) as Dictionary<string, object>; var value = body == null ? null : body["value"] as Dictionary<string, object>; Must(value != null && body.Count == 2 && ((string)body["key"]).StartsWith("report_"), "the body is one key and one value"); var keys = new List<string>(value.Keys); keys.Sort(StringComparer.Ordinal);
            Need(string.Join(" ", keys) == "build id map mode publicRoom reason reportedId reportedName reporterId reporterName room utc", "the report has these fields and no others: " + string.Join(" ", keys));
            { bool? got = null; new SafetyCloudSink("http://127.0.0.1:9", "p", () => Task.FromResult(new SafetyCloudSink.Account { Player = "player-1", Token = "t" })).Send(Sample("x"), ok => got = ok); yield return Until(() => got.HasValue, 25); Need(got == false, "nobody at that address: waits"); got = null; new SafetyCloudSink(Web.Address, "p", () => { throw new InvalidOperationException("no sign-in"); }).Send(Sample("x"), ok => got = ok); yield return Until(() => got.HasValue, 5); Need(got == false, "no sign-in: waits"); }

            // The next start of the game: the same folder, the service is up now.
            int waiting = SafetyDesk.Book.Waiting.Count; Need(waiting >= 7, waiting + " reports waited through the evening"); Web.Answer = 200; int sent = Web.Count; SafetyDesk.UseForTests(books, Cloud("project-1"), Me); Need(SafetyDesk.Book.Waiting.Count == waiting, "after a restart all are still there"); yield return Until(() => SafetyDesk.Book.Waiting.Count == 0, 20); Need(SafetyDesk.Book.Waiting.Count == 0 && Web.Count == sent + waiting, "and all are delivered, each once (" + (Web.Count - sent) + ")");
            SafetyDesk.UseForTests(books, Cloud("project-1"), Me); Need(SafetyDesk.Book.Waiting.Count == 0 && SafetyDesk.Book.Recent.Count > 10, "the outbox stays empty after the next start, the people met are kept");
        }
    }
}
#endif
