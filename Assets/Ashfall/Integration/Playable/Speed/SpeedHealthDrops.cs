#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Warp Speed playtest 1: players and bots drop health when they die (setting, default ON, "recommended":
    /// it keeps killstreaks flowing). The drop is the game's health item, a banana, tagged "/health/" in its id and
    /// marked with a pulsing crimson halo and beam. Touching it with the body or a hand heals <see cref="HealAmount"/>
    /// at once (only when hurt); it can also be gripped and eaten later like any banana.
    /// LAN: the host's setting decides; the host places the drop with the dead member's death loot, detects touches
    /// from host raw tracking and applies the heal through its own Health owner (R26LanLobby.HealthDrops.cs).
    /// Offline: bot deaths drop one for the local player (R23PlayableLoop.HealthDrops.cs).
    /// </summary>
    public static class SpeedHealthDrops
    {
        public const float HealAmount = 50f;          // HP per touch (a banana eaten normally restores 100)
        public const float HandReach = .95f;          // same reach as the speed pickups
        public const float BodyReach = 1.2f;          // from the body line (feet+0.3 m to head), swept between samples
        public const string Kind = "banana";
        public const string IdTag = "/health/";
        const string KeyEnabled = "speed.healthdrops.enabled";

        static bool loaded, enabled = true;

        /// <summary>Drop health on death (default ON). LAN: only the host's value matters.</summary>
        public static bool Enabled
        {
            get { Load(); return enabled; }
            set
            {
                Load();
                if (enabled == value) return;
                enabled = value;
                try { PlayerPrefs.SetInt(KeyEnabled, enabled ? 1 : 0); PlayerPrefs.Save(); }
                catch (UnityException error) { Debug.LogWarning("Warp Speed health drops setting not saved: " + error.Message); }
            }
        }

        static void Load()
        {
            if (loaded) return;
            try { enabled = PlayerPrefs.GetInt(KeyEnabled, 1) != 0; loaded = true; }
            catch (UnityException) { enabled = true; }
        }

        public static bool IsHealthDrop(string id) { return id != null && id.IndexOf(IdTag, StringComparison.Ordinal) >= 0; }

        // ---------------------------------------------------------------- offline deaths (queued by the offline scorer)

        static readonly List<Vector3> pendingOffline = new List<Vector3>(16);
        public static int PendingOfflineCount { get { return pendingOffline.Count; } }
        public static Vector3 PendingOffline(int i) { return pendingOffline[i]; }
        public static void ClearPendingOffline() { pendingOffline.Clear(); }

        /// <summary>Offline scorer hook: a bot was knocked out at <paramref name="feet"/>.</summary>
        public static void QueueOfflineDeath(string victim, Vector3 feet)
        {
            if (victim == null || victim == "player" || feet == Vector3.zero || !float.IsFinite(feet.x + feet.y + feet.z)) return;
            if (!Enabled || pendingOffline.Count >= 16) return;
            if (AllNighter.RiffMods.DropShare < 1f && UnityEngine.Random.value >= AllNighter.RiffMods.DropShare) return;
            pendingOffline.Add(feet);
        }
        /// <summary>A drop that is owed whatever the setting says (TOLL BOOTH, CASH OUT).</summary>
        public static void QueueOffline(Vector3 feet) { if (pendingOffline.Count < 16 && float.IsFinite(feet.x + feet.y + feet.z)) pendingOffline.Add(feet); }

        // ---------------------------------------------------------------- world copies to mark (offline and every LAN peer)

        static readonly List<string> worldIds = new List<string>(32);
        public static int WorldCount { get { return worldIds.Count; } }
        public static string WorldId(int i) { return worldIds[i]; }
        public static void ForgetWorld(int i) { worldIds.RemoveAt(i); }
        public static void ClearWorld() { worldIds.Clear(); }

        /// <summary>Consumables spawn hook: a health-drop banana now exists in the local world (any source).</summary>
        public static void NoteWorldItem(string id)
        {
            if (!IsHealthDrop(id) || worldIds.Count >= 64 || worldIds.Contains(id)) return;
            worldIds.Add(id);
        }

        // ---------------------------------------------------------------- touch test (offline; the host has a Float3 copy)

        public static bool Touches(Vector3 drop, Vector3 bodyFrom, Vector3 bodyTo, Vector3 head, bool leftTracked, Vector3 left, bool rightTracked, Vector3 right)
        {
            if (leftTracked && (left - drop).sqrMagnitude <= HandReach * HandReach) return true;
            if (rightTracked && (right - drop).sqrMagnitude <= HandReach * HandReach) return true;
            // Body line now (feet+0.3 .. head) and the swept body centre since the previous frame.
            if (SegmentDistance(drop, bodyTo, head) <= BodyReach) return true;
            return SegmentDistance(drop, bodyFrom, bodyTo) <= BodyReach;
        }

        public static float SegmentDistance(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 ab = b - a;
            float len2 = ab.sqrMagnitude;
            float t = len2 > 1e-6f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / len2) : 0f;
            return (a + ab * t - p).magnitude;
        }

        // ---------------------------------------------------------------- marker meshes

        static Mesh haloMesh, beamMesh;
        public static Mesh HaloMesh { get { Ensure(); return haloMesh; } }
        public static Mesh BeamMesh { get { Ensure(); return beamMesh; } }

        static void Ensure()
        {
            if (haloMesh != null && beamMesh != null) return;
            var h = new SpeedMeshBuilder { Shade = false };
            h.Sphere(Vector3.zero, .42f, 6, 10, SpeedPalette.WithAlpha(SpeedPalette.Crimson, .45f));
            h.Sphere(Vector3.zero, .2f, 5, 8, SpeedPalette.WithAlpha(SpeedPalette.Volt, .35f));
            haloMesh = h.Build("Warp Speed health drop halo");
            var b = new SpeedMeshBuilder { Shade = false };
            b.Frustum(Vector3.zero, Quaternion.identity, .06f, .015f, 7f, 8, SpeedPalette.WithAlpha(SpeedPalette.Crimson, .55f), SpeedPalette.Crimson, false, false);
            beamMesh = b.Build("Warp Speed health drop beam");
        }
    }
}
#endif
