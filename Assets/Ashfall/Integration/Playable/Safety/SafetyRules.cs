using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using Ashfall.Integration.Playable.Progression;

namespace Ashfall.Integration.Playable.Safety
{
    public enum SafetyReason { Cheating, Threats, Sexual, Harassment, BadName, Other }

    /// <summary>
    /// 0.3.2 report and block: everything that needs no Unity (tools/speed-safety/test.sh runs it). A player id is a
    /// lasting text of 8 to 64 letters, digits, '-' and '_'. It is claimed by the other game, never proven, and never shown.
    /// </summary>
    public static class SafetyRules
    {
        public const int MostBlocked = 500, MostRecent = 20, MostWaiting = 50, ShortestId = 8, LongestId = 64, LongestName = 24;
        public const string BlockedName = "BLOCKED PLAYER", LocalPrefix = "local-";
        /// <summary>Report reasons as the player reads them and as the owner's table shows them.</summary>
        public static readonly string[] ReasonWords = { "CHEATING", "HATE OR THREATS", "SEXUAL CONTENT", "HARASSMENT", "BAD NAME", "SOMETHING ELSE" };

        public static bool ValidId(string id)
        {
            if (id == null || id.Length < ShortestId || id.Length > LongestId) return false;
            foreach (char c in id) if (!(c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '-' || c == '_')) return false;
            return true;
        }
        public static string NewLocalId() { return LocalPrefix + Guid.NewGuid().ToString("N"); }
        /// <summary>The id of the n-th game running from one data folder (n = 0 is the first and keeps the plain id).</summary>
        public static string CopyId(string id, int n)
        {
            if (n <= 0) return id; string tail = "-" + (n + 1).ToString(CultureInfo.InvariantCulture);
            return (id.Length + tail.Length > LongestId ? id.Substring(0, LongestId - tail.Length) : id) + tail;
        }
        /// <summary>A name for a list or a report: no control characters, no half characters, at most 24 long, never empty.</summary>
        public static string Name(string name)
        {
            var b = new StringBuilder(); string s = (name ?? "").Trim();
            for (int i = 0; i < s.Length && b.Length < LongestName; i++)
            {
                char c = s[i];
                if (char.IsHighSurrogate(c)) { if (i + 1 < s.Length && char.IsLowSurrogate(s[i + 1])) { if (b.Length + 2 <= LongestName) b.Append(c).Append(s[i + 1]); i++; } continue; }
                if (char.IsLowSurrogate(c) || char.IsControl(c)) continue; b.Append(c);
            }
            string clean = b.ToString().Trim(); return clean.Length == 0 ? "PLAYER" : clean;
        }
        /// <summary>One short line of a report (room, map, mode, build): the same care, a longer limit, may be empty.</summary>
        public static string Line(string text, int most)
        {
            var b = new StringBuilder(); foreach (char c in text ?? "") { if (b.Length == most) break; if (!char.IsControl(c) && !char.IsSurrogate(c)) b.Append(c); }
            return b.ToString().Trim();
        }
        public static string Stamp(DateTime utc) { return utc.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture); }
        public static bool ReadStamp(string text, out DateTime utc)
        {
            return DateTime.TryParseExact(text ?? "", "yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out utc);
        }
        /// <summary>"JUST NOW", "12 MIN AGO", "3 HOURS AGO", "YESTERDAY", "5 DAYS AGO".</summary>
        public static string Ago(DateTime then, DateTime now)
        {
            var t = now - then; if (t.TotalMinutes < 2) return "JUST NOW"; if (t.TotalMinutes < 60) return (int)t.TotalMinutes + " MIN AGO";
            if (t.TotalHours < 24) return (int)t.TotalHours == 1 ? "1 HOUR AGO" : (int)t.TotalHours + " HOURS AGO"; return t.TotalDays < 2 ? "YESTERDAY" : (int)t.TotalDays + " DAYS AGO";
        }
    }

    /// <summary>Somebody met or blocked: the lasting id, the name they had, and when.</summary>
    public sealed class SafetyPerson
    {
        public readonly string Id, Name; public readonly DateTime When;
        public SafetyPerson(string id, string name, DateTime when) { Id = id; Name = SafetyRules.Name(name); When = when; }
        internal Dictionary<string, object> Save() { return new Dictionary<string, object>(StringComparer.Ordinal) { { "id", Id }, { "name", Name }, { "when", SafetyRules.Stamp(When) } }; }
        internal static SafetyPerson Read(object value)
        {
            var d = value as Dictionary<string, object>; if (d == null) return null; object id, name, when; d.TryGetValue("id", out id); d.TryGetValue("name", out name); d.TryGetValue("when", out when);
            DateTime t; return SafetyRules.ValidId(id as string) && name is string && SafetyRules.ReadStamp(when as string, out t) ? new SafetyPerson((string)id, (string)name, t) : null;
        }
    }

    /// <summary>What a report says. These fields and nothing else leave the headset.</summary>
    public sealed class SafetyReport
    {
        public string Id, ReporterId, ReporterName, ReportedId, ReportedName, Room = "", Map = "", Mode = "", Build = ""; public DateTime When; public SafetyReason Reason; public bool PublicRoom;
        /// <summary>The name of the record in the cloud: letters, digits and '_', under the service's limit of 50.</summary>
        public string Key { get { return "report_" + Id; } }
        public Dictionary<string, object> Save()
        {
            return new Dictionary<string, object>(StringComparer.Ordinal)
            {
                { "id", Id }, { "utc", SafetyRules.Stamp(When) }, { "reason", SafetyRules.ReasonWords[(int)Reason] }, { "reporterId", ReporterId }, { "reporterName", ReporterName },
                { "reportedId", ReportedId }, { "reportedName", ReportedName }, { "room", Room }, { "publicRoom", PublicRoom }, { "map", Map }, { "mode", Mode }, { "build", Build },
            };
        }
        public static SafetyReport Read(object value)
        {
            var d = value as Dictionary<string, object>; if (d == null) return null;
            string S(string key) { object v; return d.TryGetValue(key, out v) ? v as string : null; }
            var r = new SafetyReport { Id = S("id"), ReporterId = S("reporterId"), ReporterName = SafetyRules.Name(S("reporterName")), ReportedId = S("reportedId"), ReportedName = SafetyRules.Name(S("reportedName")), Room = SafetyRules.Line(S("room"), 64), Map = SafetyRules.Line(S("map"), 128), Mode = SafetyRules.Line(S("mode"), 40), Build = SafetyRules.Line(S("build"), 40) };
            object open; r.PublicRoom = d.TryGetValue("publicRoom", out open) && open is bool && (bool)open; int reason = Array.IndexOf(SafetyRules.ReasonWords, S("reason"));
            if (reason < 0 || !ValidReportId(r.Id) || !SafetyRules.ValidId(r.ReporterId) || !SafetyRules.ValidId(r.ReportedId) || !SafetyRules.ReadStamp(S("utc"), out r.When)) return null;
            r.Reason = (SafetyReason)reason; return r;
        }
        internal static bool ValidReportId(string id) { if (id == null || id.Length != 32) return false; foreach (char c in id) if (!(c >= '0' && c <= '9' || c >= 'a' && c <= 'f')) return false; return true; }
        internal bool Same(SafetyReport other) { return other.ReportedId == ReportedId && other.Reason == Reason && other.Room == Room && other.ReporterId == ReporterId; }
    }

    public enum SafetyFiled { Filed, Already, Full, Refused }

    /// <summary>
    /// The block list, the people met lately and the reports that still wait to be sent, each in its own small file under
    /// &lt;root&gt;/safety. Damaged text never stops the game: what still reads is kept, the damaged text is set aside.
    /// With a null root nothing is written (previews and tests).
    /// </summary>
    public sealed class SafetyBook
    {
        static readonly UTF8Encoding Utf8 = new UTF8Encoding(false);
        readonly List<SafetyPerson> blocked = new List<SafetyPerson>(), recent = new List<SafetyPerson>(); readonly List<SafetyReport> waiting = new List<SafetyReport>(), sent = new List<SafetyReport>();
        readonly HashSet<string> blockedIds = new HashSet<string>(StringComparer.Ordinal);
        public readonly string Folder;
        /// <summary>Newest first.</summary>
        public IReadOnlyList<SafetyPerson> Blocked { get { return blocked; } }
        /// <summary>Newest first.</summary>
        public IReadOnlyList<SafetyPerson> Recent { get { return recent; } }
        /// <summary>Oldest first.</summary>
        public IReadOnlyList<SafetyReport> Waiting { get { return waiting; } }
        /// <summary>Rises with every change of the block list; readers compare it instead of listening.</summary>
        public int Revision { get; private set; }
        /// <summary>Files whose text could not be read and was kept under another name.</summary>
        public int SetAside { get; private set; }
        public string LastError { get; private set; }

        public SafetyBook(string root, DateTime utcNow)
        {
            if (root == null) return; Folder = Path.Combine(root, "safety");
            Load("blocked", utcNow, SafetyRules.MostBlocked, v => { var p = SafetyPerson.Read(v); if (p == null || !blockedIds.Add(p.Id)) return p != null; blocked.Add(p); return true; });
            Load("recent", utcNow, SafetyRules.MostRecent, v => { var p = SafetyPerson.Read(v); if (p == null) return false; if (Find(recent, p.Id) < 0) recent.Add(p); return true; });
            Load("outbox", utcNow, SafetyRules.MostWaiting, v => { var r = SafetyReport.Read(v); if (r == null) return false; waiting.Add(r); return true; });
        }

        public bool IsBlocked(string id) { return id != null && blockedIds.Contains(id); }
        /// <summary>False when the id is no id or the list is full (nobody is unblocked behind the player's back).</summary>
        public bool Block(string id, string name, DateTime now)
        {
            if (!SafetyRules.ValidId(id)) return false; if (blockedIds.Contains(id)) return true; if (blocked.Count >= SafetyRules.MostBlocked) return false;
            blocked.Insert(0, new SafetyPerson(id, name, now)); blockedIds.Add(id); Revision++; SavePeople("blocked", blocked); return true;
        }
        public bool Unblock(string id) { int at = Find(blocked, id); if (at < 0) return false; blocked.RemoveAt(at); blockedIds.Remove(id); Revision++; SavePeople("blocked", blocked); return true; }

        /// <summary>Somebody is in the room with the player. Saves when the person or the name is new, or a minute went by.</summary>
        public void Meet(string id, string name, DateTime now)
        {
            if (!SafetyRules.ValidId(id)) return; var person = new SafetyPerson(id, name, now); int at = Find(recent, id);
            if (at >= 0) { var old = recent[at]; if (old.Name == person.Name && now - old.When < TimeSpan.FromMinutes(1) && now >= old.When) return; recent.RemoveAt(at); }
            recent.Insert(0, person); while (recent.Count > SafetyRules.MostRecent) recent.RemoveAt(recent.Count - 1); SavePeople("recent", recent);
        }

        /// <summary>Puts a report in the outbox. The same person, reason and room count once per evening; a full outbox refuses rather than lose an older one.</summary>
        public SafetyFiled Add(SafetyReport report)
        {
            if (report == null || !SafetyRules.ValidId(report.ReporterId) || !SafetyRules.ValidId(report.ReportedId) || report.ReporterId == report.ReportedId) return SafetyFiled.Refused;
            foreach (var r in waiting) if (r.Same(report)) return SafetyFiled.Already; foreach (var r in sent) if (r.Same(report)) return SafetyFiled.Already;
            if (waiting.Count >= SafetyRules.MostWaiting) return SafetyFiled.Full;
            waiting.Add(report); SaveOutbox(); return SafetyFiled.Filed;
        }
        /// <summary>The service has it: only now does it leave the outbox.</summary>
        public void Accepted(string reportId)
        {
            for (int i = 0; i < waiting.Count; i++) if (waiting[i].Id == reportId) { sent.Add(waiting[i]); if (sent.Count > SafetyRules.MostWaiting) sent.RemoveAt(0); waiting.RemoveAt(i); SaveOutbox(); return; }
        }

        /// <summary>It was refused: the others go first next time, so one bad record cannot hold up the rest.</summary>
        public void Later(string reportId) { for (int i = 0; i < waiting.Count - 1; i++) if (waiting[i].Id == reportId) { var r = waiting[i]; waiting.RemoveAt(i); waiting.Add(r); return; } }

        static int Find(List<SafetyPerson> list, string id) { for (int i = 0; i < list.Count; i++) if (list[i].Id == id) return i; return -1; }

        // ---------- files ----------
        string At(string name) { return Path.Combine(Folder, name + ".json"); }
        void SavePeople(string name, List<SafetyPerson> people) { var rows = new List<object>(); foreach (var p in people) rows.Add(p.Save()); Save(name, rows); }
        void SaveOutbox() { var rows = new List<object>(); foreach (var r in waiting) rows.Add(r.Save()); Save("outbox", rows); }
        void Save(string name, List<object> rows)
        {
            if (Folder == null) return; string path = At(name), next = path + ".tmp";
            try
            {
                Directory.CreateDirectory(Folder); byte[] bytes = Utf8.GetBytes(ProgressionJson.Write(new Dictionary<string, object>(StringComparer.Ordinal) { { "version", 1 }, { "rows", rows } }));
                using (var f = new FileStream(next, FileMode.Create, FileAccess.Write, FileShare.None)) { f.Write(bytes, 0, bytes.Length); f.Flush(true); }
                if (File.Exists(path)) File.Delete(path); File.Move(next, path); LastError = null;
            }
            catch (Exception e) { LastError = name + ": " + e.GetType().Name; } // the lists in memory stay right for this session
        }
        void Load(string name, DateTime now, int most, Func<object, bool> take)
        {
            string path = At(name), next = path + ".tmp", from = path;
            try
            {
                // The game stopped between the delete and the rename: the finished new text is still in the .tmp.
                if (!File.Exists(path)) { if (!File.Exists(next)) return; from = next; }
                string text = File.ReadAllText(from, Utf8); bool whole = true;
                try
                {
                    var d = ProgressionJson.Parse(text) as Dictionary<string, object>; object rows = null; if (d != null) d.TryGetValue("rows", out rows); var list = rows as List<object>;
                    if (list == null) whole = false; else { int n = 0; foreach (var row in list) if (n < most && take(row)) n++; else whole = false; }
                }
                catch (Exception) { whole = false; }
                if (whole) return; SetAside++; string aside = Path.Combine(Folder, name + ".damaged-" + now.ToString("yyyyMMdd-HHmmss", CultureInfo.InvariantCulture) + ".json");
                if (!File.Exists(aside)) File.Copy(from, aside);
                if (name == "outbox") SaveOutbox(); else SavePeople(name, name == "blocked" ? blocked : recent);
            }
            catch (Exception e) { LastError = name + ": " + e.GetType().Name; }
        }
    }
}
