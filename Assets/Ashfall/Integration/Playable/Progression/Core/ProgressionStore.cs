using System;
using System.IO;
using System.Text;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 profile store (spec section 12.1): &lt;root&gt;/progress/profile.json, written atomically with the previous good
    /// file kept as profile.json.bak. A damaged file is never deleted: the store falls back to the newest readable copy
    /// (the file, an unfinished .tmp, then the .bak) and, when none reads, renames them to profile.corrupt-&lt;time&gt;.* and
    /// starts fresh with a note for the home wall. Unity-free, so the store tests run outside the editor.
    /// </summary>
    public sealed class ProgressionStore
    {
        static readonly UTF8Encoding Utf8 = new UTF8Encoding(false);
        public readonly string Folder;
        public string ProfilePath { get { return Path.Combine(Folder, "profile.json"); } }
        public string BackupPath { get { return ProfilePath + ".bak"; } }
        public string TempPath { get { return ProfilePath + ".tmp"; } }
        public string LastError { get; private set; }
        /// <summary>Which copy the last Load used: "file", "tmp", "bak", "fresh" or "recovered".</summary>
        public string LoadedFrom { get; private set; }

        public ProgressionStore(string persistentRoot) { Folder = Path.Combine(persistentRoot, "progress"); }

        public ProgressionProfile Load(DateTime utcNow)
        {
            LastError = null;
            bool any = File.Exists(ProfilePath) || File.Exists(TempPath) || File.Exists(BackupPath);
            ProgressionProfile p;
            if ((p = TryRead(ProfilePath)) != null) { LoadedFrom = "file"; return p; }
            if ((p = TryRead(TempPath)) != null) { LoadedFrom = "tmp"; return p; }
            if ((p = TryRead(BackupPath)) != null) { LoadedFrom = "bak"; return p; }
            var fresh = ProgressionProfile.Fresh(utcNow);
            if (!any) { LoadedFrom = "fresh"; return fresh; }
            // Every copy is damaged: set them all aside, never delete them.
            string stamp = utcNow.ToUniversalTime().ToString("yyyyMMdd-HHmmss", System.Globalization.CultureInfo.InvariantCulture);
            SetAside(ProfilePath, Path.Combine(Folder, "profile.corrupt-" + stamp + ".json"));
            SetAside(TempPath, Path.Combine(Folder, "profile.corrupt-" + stamp + ".tmp.json"));
            SetAside(BackupPath, Path.Combine(Folder, "profile.corrupt-" + stamp + ".bak.json"));
            fresh.RecoveryNote = "Your saved progress could not be read. It was kept as profile.corrupt-" + stamp + " and a new profile started.";
            LoadedFrom = "recovered";
            return fresh;
        }

        ProgressionProfile TryRead(string path)
        {
            try
            {
                if (!File.Exists(path)) return null;
                return ProgressionProfile.FromJson(File.ReadAllText(path, Utf8));
            }
            catch (Exception e) { LastError = Path.GetFileName(path) + ": " + e.GetType().Name + " " + e.Message; return null; }
        }

        static void SetAside(string from, string to)
        {
            try { if (File.Exists(from)) { if (File.Exists(to)) File.Delete(to); File.Move(from, to); } } catch (Exception) { }
        }

        /// <summary>Writes the profile: .tmp first, then the current file becomes .bak, then .tmp becomes the file.</summary>
        public bool Save(ProgressionProfile profile)
        {
            try
            {
                Directory.CreateDirectory(Folder);
                byte[] bytes = Utf8.GetBytes(profile.ToJson());
                using (var f = new FileStream(TempPath, FileMode.Create, FileAccess.Write, FileShare.None))
                { f.Write(bytes, 0, bytes.Length); f.Flush(true); }
                if (File.Exists(ProfilePath))
                {
                    // Keep the previous file as .bak only when it reads; a damaged file must not replace a good backup.
                    if (TryRead(ProfilePath) != null) { if (File.Exists(BackupPath)) File.Delete(BackupPath); File.Move(ProfilePath, BackupPath); }
                    else File.Delete(ProfilePath);
                }
                File.Move(TempPath, ProfilePath);
                LastError = null;
                return true;
            }
            catch (Exception e) { LastError = e.GetType().Name + ": " + e.Message; return false; }
        }

        /// <summary>SETTINGS / START FRESH: moves the current files aside (never deletes them) and returns a new profile.</summary>
        public ProgressionProfile StartFresh(DateTime utcNow)
        {
            string stamp = utcNow.ToUniversalTime().ToString("yyyyMMdd-HHmmss", System.Globalization.CultureInfo.InvariantCulture);
            SetAside(ProfilePath, Path.Combine(Folder, "profile.set-aside-" + stamp + ".json"));
            SetAside(BackupPath, Path.Combine(Folder, "profile.set-aside-" + stamp + ".bak.json"));
            SetAside(TempPath, Path.Combine(Folder, "profile.set-aside-" + stamp + ".tmp.json"));
            var p = ProgressionProfile.Fresh(utcNow);
            Save(p);
            return p;
        }
    }
}
