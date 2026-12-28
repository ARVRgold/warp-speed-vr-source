#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// Warp Speed 0.3.0 progression in the running game: loads the catalog (Resources/WarpSpeedProgression.json) and the
    /// profile (persistentDataPath/progress/profile.json), awards XP when an event ends and answers the pickers' lock questions.
    /// The rules themselves live in Core/ (Unity-free, tested offline by tools/speed-progression/test.sh).
    ///
    /// Developer markers in persistentDataPath, read once at start-up (like guns.unhide):
    ///   progress.unlockall  everything open, the profile untouched;   progress.fast  XP x10.
    /// </summary>
    public static class ProgressionRuntime
    {
        public const string UnlockAllMarker = "progress.unlockall", FastMarker = "progress.fast", CatalogResource = "WarpSpeedProgression";

        static ProgressionService service;
        static ProgressionStore store;
        static ProgressionHost host;

        /// <summary>Null when the catalog loaded; otherwise why progression is off (everything is then open).</summary>
        public static string LoadError { get; private set; }
        public static ProgressionAward LastAward { get; private set; }
        /// <summary>Time.realtimeSinceStartup when it came.</summary>
        public static float LastAwardAt { get; private set; }
        /// <summary>Raised after an award is saved (the tally and the TOUR banner listen).</summary>
        public static event Action<ProgressionAward> Awarded;
        /// <summary>Editor fixtures: point the store somewhere else before the first use.</summary>
        public static string RootOverride;

        public static ProgressionService Service { get { Ensure(); return service; } }
        public static ProgressionStore Store { get { Ensure(); return store; } }
        public static bool Ready { get { return service != null; } }

        static void Ensure()
        {
            if (service != null) return;
            ProgressionCatalog catalog;
            try
            {
                var text = Resources.Load<TextAsset>(CatalogResource);
                if (text == null) throw new FileNotFoundException("Resources/" + CatalogResource + ".json is missing");
                catalog = ProgressionCatalog.Parse(text.text);
                var problems = catalog.Check();
                if (problems.Count > 0) Debug.LogWarning("PROGRESSION catalog: " + string.Join("; ", problems.ToArray()));
            }
            catch (Exception e)
            {
                // A broken catalog must never lock a player out: run with an empty one (nothing gated) and say why.
                LoadError = e.GetType().Name + ": " + e.Message;
                Debug.LogError("PROGRESSION catalog failed, everything open: " + LoadError);
                catalog = ProgressionCatalog.Parse("{\"schema\":\"" + ProgressionCatalog.Schema + "\"}");
            }
            string root = RootOverride ?? Application.persistentDataPath;
            bool smoke = false;
#if UNITY_EDITOR
            // Batchmode editor smokes that did not choose a progression root get a throwaway profile with everything open,
            // so older checks (kit picks, MODE cycling) behave as before and never write the developer's own profile.
            if (RootOverride == null && Application.isBatchMode) { root = Path.Combine(Application.temporaryCachePath, "progress-smoke"); smoke = true; }
#endif
            store = new ProgressionStore(root);
            var profile = store.Load(DateTime.UtcNow);
            if (store.LastError != null) Debug.LogWarning("PROGRESSION load " + store.LoadedFrom + ": " + store.LastError);
            service = new ProgressionService(catalog, profile);
            service.UnlockAll = smoke || Marker(root, UnlockAllMarker);
            service.SkinCount = SkinCount;
            service.HasFinish = weapon => !HandsWeapons.R26WeaponSkins.Loaded || HandsWeapons.R26WeaponSkins.FinishAvailable(weapon);
            Vehicles.R25VehicleKinds.HostParks = kind => IsUnlocked("vehicle:" + kind);
            if (Marker(root, FastMarker)) service.XpScale = 10;
            var opened = service.CatchUp();
            if (store.LoadedFrom != "file" || opened.Count > 0) Save();
            Debug.Log("PROGRESSION ready level=" + service.Level + " xp=" + service.Xp + " from=" + store.LoadedFrom + " unlocked=" + Count(profile.UnlockedIds)
                + (service.UnlockAll ? " UNLOCKALL" : "") + (service.XpScale > 1 ? " FAST" : ""));
            if (Application.isPlaying && host == null)
            {
                Speed.FlightLog.Begin();
                var go = new GameObject("Warp Speed progression");
                go.hideFlags = HideFlags.HideInHierarchy;
                UnityEngine.Object.DontDestroyOnLoad(go);
                host = go.AddComponent<ProgressionHost>();
            }
        }

        static bool Marker(string root, string name)
        {
            try { return File.Exists(Path.Combine(root, name)); } catch (Exception) { return false; }
        }
        static int Count(IEnumerable<string> ids) { int n = 0; foreach (var _ in ids) n++; return n; }

        /// <summary>Editor fixtures: forget the loaded profile so the next use reloads (after changing RootOverride).</summary>
        public static void Reset() { service = null; store = null; LastAward = null; LoadError = null; tracking = null; }

        public static void Save()
        {
            if (service == null || store == null) return;
            if (!store.Save(service.Profile)) Debug.LogWarning("PROGRESSION save failed: " + store.LastError);
        }

        // ---------- lock questions (pickers) ----------

        /// <summary>
        /// The game keeps count (0.3.0 spec 12): how often AGAIN is pressed, a match is left early, which pedals and riffs get used.
        /// It stays in the save on this headset and goes out with the next save; nothing is sent anywhere.
        /// </summary>
        public static void Tally(string what) { if (Service != null) Service.Profile.AddCounter("play:" + what, 1); }
        public static bool IsUnlocked(string id) { return Service.IsUnlocked(id); }
        public static bool IsWeaponUnlocked(string weaponId) { return Service.IsWeaponUnlocked(weaponId); }
        public static bool IsNew(string id) { return Service.IsNew(id); }
        public static void MarkSeen(string id) { if (id != null) Service.MarkSeen(id); }
        public static string LockReason(string id) { return Service.LockReason(id); }
        /// <summary>The catalog id of a bare weapon id (mk18 becomes gun:mk18, katana melee:katana), or null when the catalog does not list it.</summary>
        public static string WeaponUnlockId(string weaponId) { var u = Service.Catalog.FindItem(weaponId); return u == null ? null : u.Id; }
        public static string WeaponLockReason(string weaponId) { var id = WeaponUnlockId(weaponId); return id == null ? null : LockReason(id); }
        /// <summary>The short stamp for a locked card: "LEVEL 12", "PICK" or "PATCH".</summary>
        public static string LockStamp(string id) { return id == null ? null : Service.LockStamp(id); }
        /// <summary>Skins a gun has, its standard one included. Before the skins have loaded a gun counts as having all of them,
        /// so a mastery step is never paid out as "no skin for this one" by accident.</summary>
        static int SkinCount(string weapon)
        {
            if (!HandsWeapons.R26WeaponSkins.Loaded) return int.MaxValue;
            int count = 0; foreach (var skin in HandsWeapons.R26WeaponSkins.Options(weapon)) if (!skin.Free) count++;
            return Math.Max(1, count);
        }

        // ---------- picks and pins (both write the profile at once, so pulling the plug never deals new cards) ----------

        public static int PicksOwed { get { return Service.PicksOwed; } }
        public static List<ProgressionCatalog.Unlock> Deal() { var cards = Service.Deal(); Save(); return cards; }
        public static ProgressionCatalog.Unlock Take(string id) { var card = Service.Take(id); if (card != null) Save(); return card; }
        public static bool Pin(string id) { bool ok = Service.Pin(id); if (ok) Save(); return ok; }
        public static bool WeaponIsNew(string weaponId) { var id = WeaponUnlockId(weaponId); return id != null && IsNew(id); }
        public static void MarkWeaponSeen(string weaponId) { var id = WeaponUnlockId(weaponId); if (id != null && IsNew(id)) { MarkSeen(id); Save(); } }

        /// <summary>The catalog id of a map: forge:amp-sky becomes map:amp-sky. Archive and community maps have none (always open).</summary>
        public static string MapUnlockId(string mapId)
        {
            if (string.IsNullOrEmpty(mapId)) return null;
            return mapId.StartsWith("forge:", StringComparison.Ordinal) ? "map:" + mapId.Substring(6) : null;
        }
        public static bool IsMapUnlocked(string mapId) { var id = MapUnlockId(mapId); return id == null || IsUnlocked(id); }

        // ---------- events ----------

        sealed class Tracking
        {
            public string Kind; public float Started; public double ActiveAtStart;
            public Func<string> HeldWeapon; public Func<float> Speed;
            public readonly ProgressionEvent Partial = new ProgressionEvent();
            public float LastKill = -100;
        }
        static Tracking tracking;

        /// <summary>A match or wave run starts: kills from here on are counted with the gun in hand and the player's speed.</summary>
        public static void BeginEvent(string kind, Func<string> heldWeapon, Func<float> speed)
        {
            Ensure();
            tracking = new Tracking { Kind = kind, Started = Time.realtimeSinceStartup, ActiveAtStart = ActiveSeconds, HeldWeapon = heldWeapon, Speed = speed };
            SpeedModifierBus.OnKillConfirmed -= OnKill;
            SpeedModifierBus.OnKillConfirmed += OnKill;
        }
        public static bool EventOpen { get { return tracking != null; } }
        /// <summary>The killstreak ladder reached a rung during the open event.</summary>
        public static void NoteStreakEarned() { var t = tracking; if (t != null) t.Partial.StreaksEarned++; }
        public static void CancelEvent() { tracking = null; }

        static void OnKill(string killer, string victim, Vector3 at, bool headshot)
        {
            var t = tracking; if (t == null || killer != "player") return;
            string weapon = null; try { weapon = t.HeldWeapon != null ? t.HeldWeapon() : null; } catch (Exception) { }
            var e = t.Partial;
            e.AddKill(weapon);
            if (headshot) e.HeadshotKills++;
            float speed = 0; try { speed = t.Speed != null ? t.Speed() : 0; } catch (Exception) { }
            if (speed >= SpeedHeat.Meter.SpeedKillAt) e.SpeedKills++;
            if (Time.realtimeSinceStartup - t.LastKill <= 4f) e.MultiKills++;
            t.LastKill = Time.realtimeSinceStartup;
            if (weapon == "katana" || weapon == "excalibur" || weapon == "cyberblade" || weapon == "knife" || weapon == "axe") e.MeleeKills++;
        }

        /// <summary>Ends the open event: returns it with the kill details counted so far, Seconds and ActiveSeconds filled in.
        /// The caller adds what only it knows (mode, place, win, wave) and passes it to Award.</summary>
        public static ProgressionEvent TakeEvent()
        {
            var t = tracking; tracking = null;
            if (t == null) return null;
            var e = t.Partial;
            e.Kind = t.Kind;
            e.Seconds = Math.Max(0, Time.realtimeSinceStartup - t.Started);
            e.ActiveSeconds = Math.Min(e.Seconds, Math.Max(0, ActiveSeconds - t.ActiveAtStart));
            e.EndedLocal = DateTime.Now;
            return e;
        }

        public static ProgressionAward Award(ProgressionEvent e)
        {
            if (e == null) return null;
            Ensure();
            ProgressionAward a;
            try { a = service.Award(e); }
            catch (Exception ex) { Debug.LogError("PROGRESSION award failed: " + ex); return null; }
            Save();
            LastAward = a; LastAwardAt = UnityEngine.Time.realtimeSinceStartup;
            var opened = new List<string>(); foreach (var u in a.Opened) opened.Add(u.Id);
            Debug.Log("PROGRESSION AWARD kind=" + e.Kind + " mode=" + e.Mode + " place=" + e.Place + " finished=" + e.Finished + " seconds=" + e.Seconds.ToString("0") + " active=" + e.ActiveSeconds.ToString("0")
                + " kills=" + e.Kills + " total=" + a.Total + " xp=" + a.XpBefore + "->" + a.XpAfter + " level=" + a.LevelBefore + "->" + a.LevelAfter
                + " opened=[" + string.Join(",", opened.ToArray()) + "] lines=[" + string.Join("; ", a.Lines.ConvertAll(l => l.ToString()).ToArray()) + "]");
            var handler = Awarded;
            if (handler != null) try { handler(a); } catch (Exception ex) { Debug.LogException(ex); }
            return a;
        }

        // ---------- activity (no active-time XP after 45 s without head or hand movement) ----------

        public static double ActiveSeconds { get { return host != null ? host.Active : 0; } }

        internal static void OnPauseOrQuit() { Save(); }
    }

    /// <summary>Counts active play time and saves when the headset is taken off, the app pauses or quits.</summary>
    sealed class ProgressionHost : MonoBehaviour
    {
        public double Active;
        Vector3 lastHead; Quaternion lastTurn; float idle; bool primed;
        const float IdleAfter = 45f;

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (dt <= 0 || dt > 1f) return;
            var cam = Camera.main;
            if (cam == null) { idle += dt; return; }
            var t = cam.transform;
            if (primed && ((t.position - lastHead).sqrMagnitude > .03f * .03f || Quaternion.Angle(t.rotation, lastTurn) > 4f)) { idle = 0; lastHead = t.position; lastTurn = t.rotation; }
            else if (!primed) { primed = true; lastHead = t.position; lastTurn = t.rotation; }
            else idle += dt;
            if (idle < IdleAfter) Active += dt;
        }

        void OnApplicationPause(bool paused) { if (paused) ProgressionRuntime.OnPauseOrQuit(); }
        void OnApplicationFocus(bool focused) { if (!focused) ProgressionRuntime.OnPauseOrQuit(); }
        void OnApplicationQuit() { ProgressionRuntime.OnPauseOrQuit(); }
    }
}
#endif
