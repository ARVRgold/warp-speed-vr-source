#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.Safety
{
    /// <summary>Where somebody was met: what a report says about the room.</summary>
    public struct SafetyPlace { public string Room, Map, Mode; public bool Public; }

    /// <summary>
    /// The one place the game asks about player ids, blocks and reports (0.3.2). It owns the book (files), the id of this
    /// headset and the post that sends reports. Main thread only. No sound, no recording, and an id never reaches a screen.
    /// </summary>
    public static class SafetyDesk
    {
        public const string IdPreference = "ashfall.v32.player-id.v1";
        static SafetyBook book; static SafetyPost post; static string baseId; static int copy = -1; static FileStream copyLock; static bool testing;
        static readonly Dictionary<string, SafetyPlace> places = new Dictionary<string, SafetyPlace>(StringComparer.Ordinal);

        public static SafetyBook Book { get { Open(); return book; } }
        public static SafetyPost Post { get { Open(); return post; } }
        public static bool IsBlocked(string id) { return !string.IsNullOrEmpty(id) && Book.IsBlocked(id); }

        /// <summary>This headset's lasting id: the Unity player id once it has ever signed in, else a random one that stays. A second game on one PC gets its own.</summary>
        public static string OwnId
        {
            get
            {
                Open();
                if (baseId == null)
                {
                    try { baseId = PlayerPrefs.GetString(IdPreference, ""); } catch (PlayerPrefsException) { baseId = ""; }
                    if (!SafetyRules.ValidId(baseId)) { baseId = SafetyRules.NewLocalId(); SaveId(); }
                }
                return SafetyRules.CopyId(baseId, copy);
            }
        }
        static void SaveId() { if (testing) return; try { PlayerPrefs.SetString(IdPreference, baseId); PlayerPrefs.Save(); } catch (PlayerPrefsException e) { Debug.LogWarning("SAFETY the player id could not be saved: " + e.Message); } }

        /// <summary>Signed in to Unity: that id is the lasting one from now on, and waiting reports have a way out.</summary>
        public static void SignedIn(string playerId)
        {
            string old = OwnId; if (SafetyRules.ValidId(playerId) && playerId != baseId) { baseId = playerId; SaveId(); }
            if (old != OwnId) Debug.Log("SAFETY this headset now goes by its signed-in id"); post.Wake();
        }

        static void Open()
        {
            if (book != null) return; string root = null;
            try { root = Application.persistentDataPath; Directory.CreateDirectory(root); copy = Claim(Path.Combine(root, "safety-games.lock")); if (copy > 0) { root = Path.Combine(root, "safety-game-" + (copy + 1)); } }
            catch (Exception e) { Debug.LogWarning("SAFETY no folder for the block list: " + e.GetType().Name); if (copy < 0) copy = 0; }
            Use(root, SafetyCloudSink.Real());
        }
        static void Use(string root, IReportSink sink)
        {
            book = new SafetyBook(root, DateTime.UtcNow); post = new SafetyPost(book, sink); places.Clear(); if (book.Waiting.Count > 0) post.Wake(); // left over from the last evening
            if (book.SetAside > 0) Debug.LogWarning("SAFETY " + book.SetAside + " damaged file(s) were set aside in " + book.Folder);
        }
        /// <summary>Which game is this on this data folder: 0 for the first. An OS lock on one byte, gone when the game ends or crashes.</summary>
        static int Claim(string path)
        {
            try
            {
                copyLock = new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.ReadWrite);
                for (int i = 0; i < 64; i++) try { copyLock.Lock(i, 1); return i; } catch (IOException) { }
            }
            catch (IOException) { } catch (UnauthorizedAccessException) { }
            catch (NotSupportedException) { } catch (NotImplementedException) { } // no range locks here: one game per device (Quest)
            return 0;
        }

        // ---------- what the room and the menus call ----------
        /// <summary>Somebody else is in the room (real name, never BLOCKED PLAYER).</summary>
        public static void Met(string id, string name, SafetyPlace place) { if (id == OwnId) return; Book.Meet(id, name, DateTime.UtcNow); if (places.Count > 200) places.Clear(); places[id] = place; }
        public static bool Block(string id, string name) { return id != OwnId && Book.Block(id, name, DateTime.UtcNow); }
        public static bool Unblock(string id) { return Book.Unblock(id); }
        /// <summary>Writes the report to the outbox and wakes the post. The fields are the ones in SafetyReport and nothing else.</summary>
        public static SafetyFiled Report(string id, string name, SafetyReason reason)
        {
            SafetyPlace at; places.TryGetValue(id ?? "", out at);
            var filed = Book.Add(new SafetyReport
            {
                Id = Guid.NewGuid().ToString("N"), When = DateTime.UtcNow, Reason = reason, ReporterId = OwnId, ReporterName = SafetyRules.Name(R26PlayerName.Current), ReportedId = id, ReportedName = SafetyRules.Name(name),
                Room = SafetyRules.Line(at.Room, 64), PublicRoom = at.Public, Map = SafetyRules.Line(at.Map, 128), Mode = SafetyRules.Line(at.Mode, 40), Build = SafetyRules.Line(Application.version, 40),
            });
            if (filed == SafetyFiled.Filed) { post.Wake(); Debug.Log("SAFETY report filed: " + SafetyRules.ReasonWords[(int)reason] + ", waiting " + book.Waiting.Count); }
            return filed;
        }
        static double firstTry = -1;
        /// <summary>Every frame. The first round waits until the game has been up for a few seconds.</summary>
        public static void Tick()
        {
            Open(); double now = Time.realtimeSinceStartupAsDouble; if (firstTry < 0) firstTry = testing ? now : now + 15; if (now >= firstTry) post.Tick(now);
        }

        /// <summary>Tests: their own folder, sink and id; nothing touches the player's files or the real service.</summary>
        public static void UseForTests(string root, IReportSink sink, string id) { testing = true; copy = 0; baseId = id; firstTry = -1; Use(root, sink); }
    }
}
#endif
