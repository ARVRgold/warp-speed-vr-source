#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Safety;
using Ashfall.Integration.Playable.World;
using Ashfall.Modules.Networking;
using UnityEditor;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Report and block on the wire (0.3.2): real R24LanLobby instances, a host and up to four guests, over an in-memory line with
    /// delay and every 7th unreliable frame lost. Blocking by a guest and by the host, refusing to rejoin, kicking, voice dropped
    /// before anything decodes it, friends untouched, old and odd names, ids that are no ids, a comeback after a lost line.
    ///   tools/safety-smoke.sh net DIR      (writes DIR/net.txt, last line "SAFETY NET PASS")
    /// </summary>
    public static class R32SafetyNetSmoke
    {
        sealed class Msg { public double At; public long Order; public Link Via; public byte[] Bytes; }
        sealed class Link { public End To; public string SeenAs; public bool Open = true; }
        sealed class Net { public double Now; public long Order; public readonly List<Msg> Wire = new List<Msg>(); int unreliable; public bool Lossless; public bool Lose() { return !Lossless && ++unreliable % 7 == 0; } }
        sealed class End : IPumpedTransport
        {
            readonly Net net; public readonly string Name; public R24LanLobby Lobby; public int Changes, Dropped;
            public readonly HashSet<string> Blocked = new HashSet<string>(StringComparer.Ordinal);
            public readonly Dictionary<string, int> Heard = new Dictionary<string, int>(StringComparer.Ordinal);
            public readonly Dictionary<string, Link> Links = new Dictionary<string, Link>(StringComparer.Ordinal);
            readonly Queue<KeyValuePair<string, byte[]>> inbox = new Queue<KeyValuePair<string, byte[]>>();
            public End(Net net, string name) { this.net = net; Name = name; }
            public void Send(string peer, byte[] payload, bool reliable) { Link link; if (!Links.TryGetValue(peer, out link) || !link.Open || !reliable && net.Lose()) return; net.Wire.Add(new Msg { At = net.Now + .03, Order = ++net.Order, Via = link, Bytes = (byte[])payload.Clone() }); }
            public void Pump()
            {
                var due = net.Wire.FindAll(m => m.Via.To == this && m.At <= net.Now); due.Sort((a, b) => a.At != b.At ? a.At.CompareTo(b.At) : a.Order.CompareTo(b.Order));
                foreach (var m in due) { net.Wire.Remove(m); if (m.Via.Open) inbox.Enqueue(new KeyValuePair<string, byte[]>(m.Via.SeenAs, m.Bytes)); }
            }
            public bool TryReceive(out string peer, out byte[] payload) { peer = null; payload = null; if (inbox.Count == 0) return false; var m = inbox.Dequeue(); peer = m.Key; payload = m.Value; return true; }
            public void Dispose() { }
            public void Open() { Lobby.BindBlockList(Blocked.Contains); Lobby.VoiceReceived += (actor, n, bytes) => { int k; Heard.TryGetValue(actor, out k); Heard[actor] = k + 1; }; Lobby.Changed += () => Changes++; }
            public int From(string actor) { int k; return Heard.TryGetValue(actor, out k) ? k : 0; }
            public R24LanMember Find(string id) { foreach (var m in Lobby.Members) if (m.PlayerId == id) return m; return null; }
        }

        static readonly List<string> lines = new List<string>();
        static readonly List<End> all = new List<End>();
        static readonly Queue<Action> lost = new Queue<Action>();
        static Net net; static End host; static int connections;
        static void Need(bool ok, string what) { if (!ok) throw new InvalidOperationException(what); lines.Add("ok   " + what); }

        public static void Run()
        {
            int exit = 1; try { Check(); lines.Add("SAFETY NET PASS"); exit = 0; } catch (Exception e) { Debug.LogException(e); lines.Add("SAFETY NET FAIL: " + e.Message); }
            string dir = R23PlayableBuild.Argument("-safetyOutput", ""); if (dir != "") { Directory.CreateDirectory(dir); File.WriteAllLines(Path.Combine(dir, "net.txt"), lines); }
            EditorApplication.Exit(exit);
        }

        static void Step(double seconds) { double until = net.Now + seconds; while (net.Now < until - 1e-9) { net.Now += 1.0 / 60; foreach (var e in all.ToArray()) if (e.Lobby.State != R24LanLobbyState.Offline) e.Lobby.Tick(net.Now); } }
        static bool Until(Func<bool> done, double seconds = 5) { double until = net.Now + seconds; while (net.Now < until) { if (done()) return true; Step(1.0 / 60); } return done(); }

        static void Host(string name, string id)
        {
            net = new Net(); all.Clear(); lost.Clear(); var h = new End(net, "host"); host = h; all.Add(h);
            h.Lobby = new R24LanLobby(h, c => Cut(h, c), () => Guid.NewGuid().ToString("N"), R24LanPeer.LobbyContent);
            h.Lobby.StartHost("SAFETY", name, R23MapCatalog.DefaultId, new string('a', 64), 0, null, id); h.Open(); h.Lobby.SyncHostVoiceConfig(R26VoiceChatMode.Everyone, 40, true);
        }
        /// <summary>Cuts the line both ways; when the host cut it, the guest learns it the way a real transport tells it.</summary>
        static void Cut(End from, string connection)
        {
            Link link; if (!from.Links.TryGetValue(connection, out link) || !link.Open) return; link.Open = false; var to = link.To;
            foreach (var back in to.Links) if (back.Value.To == from && back.Key == link.SeenAs) { back.Value.Open = false; string key = back.Key; if (from == host) lost.Enqueue(() => to.Lobby.TransportDisconnected(key)); }
        }
        static End Join(string name, string id, Action<R24LanLobby> tamper = null)
        {
            string c = "c-" + ++connections; var g = new End(net, name); all.Add(g); g.Links["host"] = new Link { To = host, SeenAs = c }; host.Links[c] = new Link { To = g, SeenAs = "host" };
            g.Lobby = new R24LanLobby(g, x => Cut(g, x), () => Guid.NewGuid().ToString("N"), R24LanPeer.LobbyContent); host.Lobby.TransportConnected(c); g.Lobby.StartClient("host", name, net.Now, id); if (tamper != null) tamper(g.Lobby); g.Open(); return g;
        }
        static bool In(End g) { return g.Lobby.State == R24LanLobbyState.Connected; }
        static bool Out(End g) { while (lost.Count > 0) lost.Dequeue()(); return g.Lobby.State == R24LanLobbyState.Offline; }
        static void Gone(End g) { all.Remove(g); g.Lobby.Dispose(); }
        /// <summary>The host's transport notices that these lines are dead.</summary>
        static void HostNotices(Predicate<Link> which) { foreach (var key in new List<string>(host.Links.Keys)) if (which(host.Links[key])) { host.Links[key].Open = false; host.Lobby.TransportDisconnected(key); host.Links.Remove(key); } }

        static readonly byte[] Talk = R26VoiceCodec.EncodePacket(new float[R26VoiceCodec.PacketSamples], R26VoiceCodec.FramesPerPacket, true);
        const int Said = 25;
        /// <summary>Everybody given says 25 packets, for once on a line that loses nothing, so the counts are exact.</summary>
        static void Speak(params End[] who) { foreach (var e in all) { e.Heard.Clear(); e.Dropped = e.Lobby.VoiceBlocked; } net.Lossless = true; for (int i = 0; i < Said; i++) { foreach (var e in who) if (!e.Lobby.PublishVoice(Talk)) throw new InvalidOperationException(e.Name + " could not speak"); Step(.04); } Step(.2); net.Lossless = false; foreach (var e in all) e.Dropped = e.Lobby.VoiceBlocked - e.Dropped; }
        static int Faults() { int n = 0; foreach (var e in all) n += e.Lobby.RejectedFrames; return n; }

        static void Check()
        {
            lines.Clear(); const string Hid = "local-host-000000000001", Ann = "local-ann-0000000000001", Bob = "Bob8dE6gH9jK2mN5pQ8sT1vW4yZ7", Zoe = "local-zoe-0000000000001", Odd = "Zoë 世界 ★";
            Host("Hosty", Hid); var ann = Join("Ann", Ann); var bob = Join("Bob", Bob); var zoe = Join(Odd, Zoe);
            Need(Until(() => In(ann) && In(bob) && In(zoe) && host.Lobby.MemberCount == 4 && ann.Lobby.MemberCount == 4 && bob.Lobby.MemberCount == 4 && zoe.Lobby.MemberCount == 4), "three guests in the room, one with an odd name");
            foreach (var e in all) Need(e.Find(Hid) != null && e.Find(Hid).Host && e.Find(Ann).Name == "Ann" && e.Find(Bob).Name == "Bob" && e.Find(Zoe).Name == Odd, e.Name + " knows everybody by id and name");
            string annActor = ann.Lobby.OwnActor, bobActor = bob.Lobby.OwnActor, zoeActor = zoe.Lobby.OwnActor, hostActor = host.Lobby.OwnActor;
            Speak(bob, zoe); Need(ann.From(bobActor) == Said && ann.From(zoeActor) == Said && host.From(bobActor) == Said && zoe.From(bobActor) == Said && ann.Dropped == 0, "before: everybody hears every packet of Bob and Zoë");

            // ---- a guest blocks somebody in a room that is not theirs ----
            int changes = ann.Changes; ann.Blocked.Add(Bob); ann.Lobby.RefreshBlocked(); Step(.1); var seen = ann.Find(Bob);
            Need(seen.Name == SafetyRules.BlockedName && seen.RealName == "Bob" && seen.Blocked && ann.Changes > changes, "Ann blocks Bob: Ann reads BLOCKED PLAYER at once");
            Need(zoe.Find(Bob).Name == "Bob" && host.Find(Bob).Name == "Bob" && bob.Find(Bob).Name == "Bob" && ann.Find(Zoe).Name == Odd, "nobody else sees a difference");
            Speak(bob, zoe); Need(ann.From(bobActor) == 0 && ann.Dropped == Said, "Bob's voice is dropped at Ann before anything reads it (all " + ann.Dropped + " packets)");
            Need(ann.From(zoeActor) == Said && host.From(bobActor) == Said && zoe.From(bobActor) == Said && host.Dropped + zoe.Dropped == 0, "Ann still hears every packet of Zoë, and the others every packet of Bob");
            Need(bob.Lobby.RequestRename("Bobby"), "Bob renames himself"); Need(Until(() => zoe.Find(Bob).Name == "Bobby" && ann.Find(Bob).RealName == "Bobby") && ann.Find(Bob).Name == SafetyRules.BlockedName, "a new name does not help Bob");
            Need(ann.Lobby.ShownName("Bobby") == SafetyRules.BlockedName && ann.Lobby.ShownName("Bob") == SafetyRules.BlockedName && ann.Lobby.ShownName("Ann") == "Ann" && ann.Lobby.ShownName("Hosty") == "Hosty" && zoe.Lobby.ShownName("Bobby") == "Bobby", "result sheets carry names only: Ann's hide both names of Bob, nobody else's");
            ann.Blocked.Remove(Bob); ann.Lobby.RefreshBlocked(); Speak(bob); Need(ann.Find(Bob).Name == "Bobby" && ann.From(bobActor) == Said, "unblocked: name and voice are back"); ann.Blocked.Add(Bob); ann.Lobby.RefreshBlocked();
            ann.Blocked.Add(Ann); ann.Lobby.RefreshBlocked(); Need(ann.Find(Ann).Name == "Ann", "an own id in the list does nothing"); ann.Blocked.Remove(Ann);

            // ---- the host blocks ----
            host.Blocked.Add(Bob); host.Lobby.RefreshBlocked(); Need(Until(() => Out(bob)) && Until(() => ann.Lobby.MemberCount == 3 && zoe.Lobby.MemberCount == 3) && host.Lobby.MemberCount == 3, "the host blocks Bob: Bob is out, the others stay");
            string told = bob.Lobby.Status; Need(told.IndexOf("block", StringComparison.OrdinalIgnoreCase) < 0 && told.IndexOf("kick", StringComparison.OrdinalIgnoreCase) < 0, "Bob is not told why: \"" + told + "\""); Gone(bob);
            Speak(zoe); Need(ann.From(zoeActor) == Said && host.From(zoeActor) == Said, "voices of the others go on");
            foreach (string name in new[] { "Bobby", "Somebody new" }) { var again = Join(name, Bob); int refused = host.Lobby.JoinsRefused; Need(Until(() => Out(again)) && host.Lobby.JoinsRefused == refused + 1 && host.Lobby.MemberCount == 3, "Bob comes back as \"" + name + "\" and is refused"); Gone(again); }
            Need(ann.Lobby.MemberCount == 3 && Faults() == 0, "refusing is no protocol fault and nobody else noticed");
            var other = Join("Bobby", "local-other-bob-00000001"); Need(Until(() => In(other)), "another Bobby is welcome"); HostNotices(l => l.To == other); Gone(other);
            host.Blocked.Remove(Bob); host.Lobby.RefreshBlocked(); bob = Join("Bob", Bob); Need(Until(() => In(bob) && host.Lobby.MemberCount == 4), "after an unblock Bob can come in again");
            var rows = (Dictionary<string, string>)typeof(R24LanLobby).GetField("playerIds", BindingFlags.Instance | BindingFlags.NonPublic).GetValue(host.Lobby); Need(rows.Count == 3, "the host forgets the ids of those who left");

            // ---- kick ----
            Need(!ann.Lobby.Kick(zoeActor) && !host.Lobby.Kick(hostActor) && !host.Lobby.Kick("nobody"), "only the host kicks, and not themselves");
            Need(host.Lobby.Kick(zoeActor) && Until(() => Out(zoe)) && Until(() => ann.Lobby.MemberCount == 3), "the host kicks Zoë"); Gone(zoe);
            zoe = Join("Zoë", Zoe); Need(Until(() => Out(zoe)), "Zoë cannot come back to this room"); Gone(zoe); Need(In(ann) && In(bob), "the friends are still here");

            // ---- a lost line, twins, ids that are no ids ----
            var dead = ann; dead.Links["host"].Open = false; foreach (var l in host.Links.Values) if (l.To == dead) l.Open = false; Gone(dead);   // the host has not noticed yet
            ann = Join("Ann", Ann); Need(Until(() => In(ann)) && host.Lobby.MemberCount == 4, "Ann lost the line and comes back while the host still holds the old one");
            HostNotices(l => l.To == dead); Need(host.Lobby.MemberCount == 3 && host.Find(Ann) != null && host.Find(Ann).Actor == ann.Lobby.OwnActor, "the old line times out, the new one stays"); Need(annActor != ann.Lobby.OwnActor, "with a new actor and the same lasting id");
            var twin = Join("Twin", Hid); Need(Until(() => Out(twin)), "nobody comes in under the host's own id"); Gone(twin);
            int faults = host.Lobby.RejectedFrames, bad = 0; var own = typeof(R24LanLobby).GetProperty("OwnPlayerId");
            foreach (string id in new[] { "short", "has space 1234", "../../../etc/passwd", "<size=900>12345", "ünïcode-12345" }) { var liar = Join("Liar", null, l => own.SetValue(l, id)); Need(Until(() => Out(liar)) && host.Lobby.MemberCount == 3, "refused at the door: " + id); bad++; Gone(liar); }
            Need(host.Lobby.RejectedFrames == faults + bad, "each counted as one bad frame");
            var plain = Join("Plain", null); Need(Until(() => In(plain)) && SafetyRules.ValidId(plain.Lobby.OwnPlayerId), "a game that gives no id gets a random one"); Need(Until(() => ann.Find(plain.Lobby.OwnPlayerId) != null), "and it is in everybody's list");

            // ---- the longest row still fits ----
            var encode = typeof(R24LanLobby).GetMethod("EncodeMember", BindingFlags.Static | BindingFlags.NonPublic); var decode = typeof(R24LanLobby).GetMethod("DecodeMember", BindingFlags.Static | BindingFlags.NonPublic);
            Func<R24LanMember, string, byte[]> write = (row, map) => (byte[])encode.Invoke(null, new object[] { 23, 24, row, map, true });
            Func<byte[], R24LanMember> read = raw => { var a = new object[] { raw, 0, 0, null, null, false }; return (bool)decode.Invoke(null, a) ? (R24LanMember)a[3] : null; };
            var full = new R24LanMember(new string('a', 32), "WWWWWWWWWWWWWWWWWWWWWWWW", 7, false, true, new string('x', 64)); var bytes = write(full, R23MapCatalog.DefaultId); Need(bytes.Length <= 512, "a full roster row is " + bytes.Length + " of 512 bytes");
            Need(read(bytes) != null && read(bytes).PlayerId == full.PlayerId && read(bytes).RealName == full.RealName, "and reads back"); Need(read(write(new R24LanMember("somebody", "X", 0, false, true), R23MapCatalog.DefaultId)) == null, "a person without an id is a bad row");
            Need(read(write(new R24LanMember(R24LanLobby.BotActorPrefix + "0", "TREBLE", 0, false, true), R23MapCatalog.DefaultId)) != null, "a bot has none, and that is fine");
            for (int cut = 1; cut < bytes.Length; cut++) { var part = new byte[cut]; Array.Copy(bytes, part, cut); if (read(part) != null) throw new InvalidOperationException("a row cut at " + cut + " was read"); } Need(true, "rows cut anywhere are refused");
            foreach (var e in all) e.Lobby.Dispose();

            // ---- a new room: the kick is over, the block is not ----
            Host("Hosty", Hid); host.Blocked.Add(Bob); zoe = Join("Zoë", Zoe); bob = Join("Bob", Bob); Need(Until(() => In(zoe)) && Until(() => Out(bob)), "in the next room Zoë is welcome and a blocked Bob is not"); foreach (var e in all) e.Lobby.Dispose();
        }
    }
}
#endif
