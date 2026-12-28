#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Mario-Kart-style floor dash panels and mid-air sky boost rings, scattered deterministically
    /// (seeded from the map id) over any Forge map. Owned and stepped by <see cref="SpeedBoostSystem"/>.
    /// </summary>
    public sealed class SpeedBoostPads
    {
        // Floor pad tuning.
        public const float PadWidth = 3.2f, PadLength = 4.8f;
        public const float PadImpulse = 19f, PadDuration = 3.5f, PadSpeedMult = 1.50f, PadThrust = 8f, PadMaxSpeed = 12f, PadDrag = .85f;
        public const float PadCooldown = .8f;
        // Sky ring tuning.
        public const float RingRadius = 2.8f;
        public const float RingImpulse = 22f, RingDuration = 4.0f, RingSpeedMult = 1.55f, RingThrust = 12f, RingMaxSpeed = 18f, RingDrag = .45f;
        public const float RingCooldown = 1.2f;
        // High-powered vertical sky-launch jump pad tuning (abundant on every map!).
        public const float JumpPadRadius = 2.15f;
        public const float JumpPadSpeed = 27.5f, JumpPadCooldown = .9f;

        sealed class Pad
        {
            public Transform T; public MeshRenderer R;
            public Vector3 Pos, Fwd, Right, Normal;
            public float Cooldown, Flash;
        }

        sealed class JumpLauncher
        {
            public Transform T; public MeshRenderer R;
            public Vector3 Pos, LaunchDir, Normal;
            public float Cooldown, Flash;
        }

        sealed class Ring
        {
            public Transform T, Spinner; public MeshRenderer Core, Halo;
            public Vector3 Center, Normal;
            public float Cooldown, Flash;
        }

        readonly List<Pad> pads = new List<Pad>();
        readonly List<JumpLauncher> jumpLaunchers = new List<JumpLauncher>();
        readonly List<Ring> rings = new List<Ring>();
        readonly List<Collider> scratch = new List<Collider>();
        MaterialPropertyBlock block;
        Transform root;
        static Mesh padMesh, jumpPadMesh, ringCoreMesh, ringHaloMesh;

        public readonly List<Vector3> PadPositions = new List<Vector3>();
        public readonly List<Vector3> JumpPadPositions = new List<Vector3>();
        public readonly List<Vector3> RingCenters = new List<Vector3>();
        public readonly List<Vector3> RingNormals = new List<Vector3>();
        public int PadCount { get { return pads.Count; } }
        public int JumpPadCount { get { return jumpLaunchers.Count; } }
        public int RingCount { get { return rings.Count; } }
        // F2: bumped on every Build/Clear, so the bots rebind their copy of the placement.
        public int Revision { get; private set; }
        public void GetPad(int i, out Vector3 pos, out Vector3 fwd, out Vector3 right, out Vector3 normal)
        { var p = pads[i]; pos = p.Pos; fwd = p.Fwd; right = p.Right; normal = p.Normal; }
        public void GetJumpPad(int i, out Vector3 pos, out Vector3 launchDir, out Vector3 normal)
        { var j = jumpLaunchers[i]; pos = j.Pos; launchDir = j.LaunchDir; normal = j.Normal; }
        public void GetRing(int i, out Vector3 center, out Vector3 normal)
        { var r = rings[i]; center = r.Center; normal = r.Normal; }
        /// <summary>F2: a bot took a pad (kind 1), ring (2) or jump launcher (3): the same flash, sparks and sound the player gets.</summary>
        public void BotTouched(int kind, int i, Vector3 direction, SpeedBoostSystem system)
        {
            if (kind == 1 && i >= 0 && i < pads.Count) { var p = pads[i]; p.Flash = 1f; SpeedModifierBus.RaiseSfx("boost_pad", p.Pos, .6f); system?.Sparks(p.Pos + p.Normal * .3f, SpeedPalette.Volt, 12, p.Fwd * 6f); }
            else if (kind == 2 && i >= 0 && i < rings.Count) { var r = rings[i]; r.Flash = 1f; SpeedModifierBus.RaiseSfx("boost_ring", r.Center, .6f); system?.Sparks(r.Center, SpeedPalette.Violet, 16, direction * 8f); }
            else if (kind == 3 && i >= 0 && i < jumpLaunchers.Count) { var j = jumpLaunchers[i]; j.Flash = 1f; SpeedModifierBus.RaiseSfx("boost_pad", j.Pos, .6f); system?.Sparks(j.Pos + j.Normal * .4f, SpeedPalette.Cyan, 14, j.LaunchDir * 9f); }
        }
        public Bounds MapBounds { get; private set; }
        public bool HasBounds { get; private set; }
        /// <summary>Root whose colliders count as map surfaces (null = any non-player collider).</summary>
        public Transform AcceptRoot { get; private set; }

        // Revision changes only when the placement does, so a same-result rebuild (late-streaming map retries)
        // does not make R26BotRuntime clear and respawn every bot.
        int placementHash = PlacementHash(null, null, null);
        static int PlacementHash(List<Vector3> a, List<Vector3> b, List<Vector3> c)
        {
            unchecked
            {
                int h = 17;
                h = Mix(h, a); h = Mix(h, b); h = Mix(h, c);
                return h;
            }
        }
        static int Mix(int h, List<Vector3> list)
        {
            unchecked
            {
                h = h * 31 + (list == null ? 0 : list.Count);
                if (list != null) for (int i = 0; i < list.Count; i++)
                    h = ((h * 31 + Mathf.RoundToInt(list[i].x * 10f)) * 31 + Mathf.RoundToInt(list[i].y * 10f)) * 31 + Mathf.RoundToInt(list[i].z * 10f);
                return h;
            }
        }
        void UpdateRevision()
        {
            int h = PlacementHash(PadPositions, JumpPadPositions, RingCenters);
            if (h != placementHash) { placementHash = h; Revision++; }
        }

        /// <summary>The map's opt-in boost multiplier used by the last Build (forge gameplay.json "boostDensity"), 1..3.</summary>
        public float Density { get; private set; } = 1f;
        // Counts and search caps grow with the map's density. At 1 every number is the stock integer, so the
        // seeded draws and the placement are exactly what they were before the multiplier existed.
        int Scaled(int stock) { return Density > 1f ? Mathf.RoundToInt(stock * Density) : stock; }

        public void Build(Transform mapRoot, string mapId, Transform exclude, Transform parent, float density = 1f)
        {
            ClearObjects();
            Density = float.IsNaN(density) ? 1f : Mathf.Clamp(density, 1f, 3f);
            try { BuildPlacement(mapRoot, mapId, exclude, parent); }
            finally { UpdateRevision(); }
        }

        void BuildPlacement(Transform mapRoot, string mapId, Transform exclude, Transform parent)
        {
            Bounds bounds;
            HasBounds = SpeedMapScan.ComputeBounds(mapRoot, out bounds, scratch);
            if (!HasBounds) return;
            MapBounds = bounds;
            // Only insist that hits belong to the map when the map root actually owns colliders.
            AcceptRoot = scratch.Count > 0 ? mapRoot : null;
            root = new GameObject("SPEED boost pads and rings").transform;
            root.SetParent(parent, false);
            BuildPads(mapRoot, AcceptRoot, mapId, exclude, bounds);
            BuildJumpPads(mapRoot, AcceptRoot, mapId, exclude, bounds);
            BuildRings(AcceptRoot, mapId, exclude, bounds);
        }

        public void Clear() { ClearObjects(); UpdateRevision(); }

        void ClearObjects()
        {
            pads.Clear(); jumpLaunchers.Clear(); rings.Clear();
            PadPositions.Clear(); JumpPadPositions.Clear(); RingCenters.Clear(); RingNormals.Clear();
            if (root != null) Object.Destroy(root.gameObject);
            root = null;
        }

        // ---------------------------------------------------------------- placement

        struct Candidate { public Vector3 Pos, Normal, Fwd; public float Score; }

        void BuildPads(Transform mapRoot, Transform acceptRoot, string mapId, Transform exclude, Bounds bounds)
        {
            var rng = new System.Random(SpeedMapScan.StableSeed(mapId, 11));
            int target = Scaled(rng.Next(14, 23));
            int attempts = Scaled(480), pool = Scaled(160);
            var anchors = SpeedMapScan.FindSpawnAnchors(mapRoot, 64);
            var candidates = new List<Candidate>();
            Vector3 min = bounds.min, size = bounds.size;
            for (int attempt = 0; attempt < attempts && candidates.Count < pool; attempt++)
            {
                Vector3 xz = new Vector3(min.x + size.x * SpeedMapScan.Range(rng, .03f, .97f), 0, min.z + size.z * SpeedMapScan.Range(rng, .03f, .97f));
                float yawOffset = SpeedMapScan.Range(rng, 0f, 45f);
                float jitter = (float)rng.NextDouble();
                RaycastHit hit;
                if (!SpeedMapScan.DropToSurface(xz, bounds, acceptRoot, exclude, out hit)) continue;
                Vector3 n = hit.normal;
                if (n.y < .72f) continue;
                Vector3 p = hit.point;
                if (!SpeedMapScan.SphereFree(p + n * 1.45f, .55f)) continue;
                // Lane: the in-plane direction with the longest clear run.
                float bestF = 0, bestB = 0; Vector3 bestDir = Vector3.forward;
                for (int k = 0; k < 8; k++)
                {
                    float yaw = (k * 45f + yawOffset) * Mathf.Deg2Rad;
                    Vector3 dir = Vector3.ProjectOnPlane(new Vector3(Mathf.Cos(yaw), 0, Mathf.Sin(yaw)), n).normalized;
                    float f = SpeedMapScan.Clearance(p + n * 1.1f, dir, 36f);
                    if (f > bestF) { bestF = f; bestDir = dir; }
                }
                if (bestF < 14f) continue;
                bestB = SpeedMapScan.Clearance(p + n * 1.1f, -bestDir, 36f);
                Vector3 right = Vector3.Cross(n, bestDir).normalized;
                if (!Footprint(p, n, right, bestDir)) continue;
                float spawnBias = 0;
                for (int a = 0; a < anchors.Count; a++) spawnBias = Mathf.Max(spawnBias, .45f * Mathf.Exp(-Vector3.Distance(anchors[a], p) / 45f));
                float centreBias = .15f * (1f - Mathf.Clamp01(new Vector2(p.x - bounds.center.x, p.z - bounds.center.z).magnitude / (.5f * Mathf.Max(size.x, size.z))));
                candidates.Add(new Candidate { Pos = p, Normal = n, Fwd = bestDir, Score = bestF / 36f * .9f + bestB / 36f * .3f + spawnBias + centreBias + jitter * .35f });
            }
            candidates.Sort((a, b) => b.Score.CompareTo(a.Score));
            var chosen = new List<Candidate>();
            float[] spacing = { 24f, 15f, 10f };
            for (int pass = 0; pass < spacing.Length && chosen.Count < target; pass++)
                for (int i = 0; i < candidates.Count && chosen.Count < target; i++)
                {
                    bool ok = true;
                    for (int j = 0; j < chosen.Count && ok; j++) ok = (chosen[j].Pos - candidates[i].Pos).sqrMagnitude >= spacing[pass] * spacing[pass];
                    if (ok) chosen.Add(candidates[i]);
                }
            if (padMesh == null) padMesh = BuildPadMesh();
            var material = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Transparent, false, 1.25f, 7f);
            for (int i = 0; i < chosen.Count; i++)
            {
                var c = chosen[i];
                var go = new GameObject("SPEED boost pad " + i);
                go.transform.SetParent(root, false);
                go.transform.SetPositionAndRotation(c.Pos, Quaternion.LookRotation(c.Fwd, c.Normal));
                var pad = new Pad { T = go.transform, Pos = c.Pos, Fwd = c.Fwd, Normal = c.Normal, Right = Vector3.Cross(c.Normal, c.Fwd).normalized };
                pad.R = SpeedGlowMaterials.Attach(go, padMesh, material);
                pads.Add(pad);
                PadPositions.Add(c.Pos);
            }
        }

        void BuildJumpPads(Transform mapRoot, Transform acceptRoot, string mapId, Transform exclude, Bounds bounds)
        {
            var rng = new System.Random(SpeedMapScan.StableSeed(mapId, 37));
            int target = Scaled(rng.Next(16, 23));
            int attempts = Scaled(520), pool = Scaled(180);
            var candidates = new List<Candidate>();
            Vector3 min = bounds.min, size = bounds.size;
            for (int attempt = 0; attempt < attempts && candidates.Count < pool; attempt++)
            {
                Vector3 xz = new Vector3(min.x + size.x * SpeedMapScan.Range(rng, .04f, .96f), 0, min.z + size.z * SpeedMapScan.Range(rng, .04f, .96f));
                RaycastHit hit;
                if (!SpeedMapScan.DropToSurface(xz, bounds, acceptRoot, exclude, out hit)) continue;
                Vector3 n = hit.normal;
                if (n.y < .78f) continue;
                Vector3 p = hit.point;
                // Must have generous vertical sky clearance so launch rockets cleanly into open air
                if (SpeedMapScan.Clearance(p + n * .6f, Vector3.up, 22f) < 16f) continue;
                if (!SpeedMapScan.SphereFree(p + n * 1.4f, .7f)) continue;
                bool nearBoost = false;
                for (int k = 0; k < PadPositions.Count; k++)
                    if ((PadPositions[k] - p).sqrMagnitude < 7f * 7f) { nearBoost = true; break; }
                if (nearBoost) continue;
                // Slightly bias toward lower decks so players can always rocket up into the aerial cover
                float heightFrac = Mathf.Clamp01((p.y - min.y) / Mathf.Max(1f, size.y));
                Vector3 towardCenter = Vector3.ProjectOnPlane(bounds.center - p, Vector3.up);
                Vector3 fwd = towardCenter.sqrMagnitude > 4f ? towardCenter.normalized : Vector3.forward;
                candidates.Add(new Candidate { Pos = p, Normal = n, Fwd = fwd, Score = (1f - heightFrac * .65f) + (float)rng.NextDouble() * .55f });
            }
            candidates.Sort((a, b) => b.Score.CompareTo(a.Score));
            var chosen = new List<Candidate>();
            float[] spacing = { 22f, 14f, 9f };
            for (int pass = 0; pass < spacing.Length && chosen.Count < target; pass++)
                for (int i = 0; i < candidates.Count && chosen.Count < target; i++)
                {
                    bool ok = true;
                    for (int j = 0; j < chosen.Count && ok; j++) ok = (chosen[j].Pos - candidates[i].Pos).sqrMagnitude >= spacing[pass] * spacing[pass];
                    if (ok) chosen.Add(candidates[i]);
                }
            if (jumpPadMesh == null) jumpPadMesh = BuildJumpPadMesh();
            var material = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Transparent, false, 1.3f, 6.5f);
            for (int i = 0; i < chosen.Count; i++)
            {
                var c = chosen[i];
                var go = new GameObject("SPEED jump pad " + i);
                go.transform.SetParent(root, false);
                go.transform.SetPositionAndRotation(c.Pos, Quaternion.LookRotation(c.Fwd, c.Normal));
                Vector3 launchDir = (c.Normal * .92f + c.Fwd * .34f).normalized;
                var jp = new JumpLauncher { T = go.transform, Pos = c.Pos, LaunchDir = launchDir, Normal = c.Normal };
                jp.R = SpeedGlowMaterials.Attach(go, jumpPadMesh, material);
                jumpLaunchers.Add(jp);
                JumpPadPositions.Add(c.Pos);
            }
        }

        static Mesh BuildJumpPadMesh()
        {
            var b = new SpeedMeshBuilder { Shade = true, Ambient = .7f };
            // Heavy octagonal dark-steel launch base + glowing electric cyan outer ring + pulsing volt inner rings
            b.Torus(new Vector3(0, .06f, 0), Quaternion.Euler(90, 0, 0), JumpPadRadius, .16f, 8, 5, SpeedPalette.Cyan);
            b.Shade = false;
            b.Pulse = new Vector2(0f, 1f);
            b.Torus(new Vector3(0, .12f, 0), Quaternion.Euler(90, 0, 0), JumpPadRadius * .68f, .10f, 8, 4, SpeedPalette.Volt);
            b.Pulse = new Vector2(2.1f, 1f);
            b.Torus(new Vector3(0, .42f, 0), Quaternion.Euler(90, 0, 0), JumpPadRadius * .46f, .07f, 8, 4, SpeedPalette.WithAlpha(SpeedPalette.Cyan, .85f));
            b.Pulse = new Vector2(4.2f, 1f);
            b.Torus(new Vector3(0, .78f, 0), Quaternion.Euler(90, 0, 0), JumpPadRadius * .28f, .05f, 8, 4, SpeedPalette.WithAlpha(SpeedPalette.Volt, .75f));
            b.Pulse = Vector2.zero;
            return b.Build("SPEED jump pad");
        }

        static bool Footprint(Vector3 p, Vector3 n, Vector3 right, Vector3 fwd)
        {
            for (int i = 0; i < 4; i++)
            {
                Vector3 corner = p + right * ((i & 1) == 0 ? -PadWidth * .5f : PadWidth * .5f) + fwd * ((i & 2) == 0 ? -PadLength * .5f : PadLength * .5f);
                RaycastHit h;
                if (!Physics.Raycast(corner + n * 1.2f, -n, out h, 2.4f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return false;
                if (Mathf.Abs(Vector3.Dot(h.point - p, n)) > .45f) return false;
            }
            return true;
        }

        void BuildRings(Transform acceptRoot, string mapId, Transform exclude, Bounds bounds)
        {
            var rng = new System.Random(SpeedMapScan.StableSeed(mapId, 23));
            int target = Scaled(rng.Next(8, 13));
            int attempts = Scaled(300), pool = Scaled(90);
            var candidates = new List<Candidate>();
            Vector3 min = bounds.min, size = bounds.size;
            for (int attempt = 0; attempt < attempts && candidates.Count < pool; attempt++)
            {
                Vector3 xz = new Vector3(min.x + size.x * SpeedMapScan.Range(rng, .06f, .94f), 0, min.z + size.z * SpeedMapScan.Range(rng, .06f, .94f));
                float alt = SpeedMapScan.Range(rng, 10f, 38f);
                float yawOffset = SpeedMapScan.Range(rng, 0f, 45f);
                float jitter = (float)rng.NextDouble();
                RaycastHit hit;
                if (!SpeedMapScan.DropToSurface(xz, bounds, acceptRoot, exclude, out hit)) continue;
                Vector3 center = hit.point + Vector3.up * alt;
                if (center.y > bounds.max.y + 30f) continue;
                if (!SpeedMapScan.SphereFree(center, RingRadius + .8f)) continue;
                if (SpeedMapScan.Clearance(center, Vector3.up, 6f) < 5f) continue;
                float best = -1, bestF = 0, bestB = 0; Vector3 bestDir = Vector3.forward;
                for (int k = 0; k < 8; k++)
                {
                    float yaw = (k * 45f + yawOffset) * Mathf.Deg2Rad;
                    Vector3 dir = new Vector3(Mathf.Cos(yaw), 0, Mathf.Sin(yaw));
                    float f = SpeedMapScan.Clearance(center, dir, 70f), b = SpeedMapScan.Clearance(center, -dir, 70f);
                    float s = Mathf.Min(f, b) + .5f * Mathf.Max(f, b);
                    if (s > best) { best = s; bestF = f; bestB = b; bestDir = dir; }
                }
                if (Mathf.Min(bestF, bestB) < 22f) continue;
                float altPref = .25f * (1f - Mathf.Abs(alt - 22f) / 16f);
                candidates.Add(new Candidate { Pos = center, Normal = Vector3.up, Fwd = bestDir, Score = (bestF + bestB) / 140f + altPref + jitter * .3f });
            }
            candidates.Sort((a, b) => b.Score.CompareTo(a.Score));
            var chosen = new List<Candidate>();
            float[] spacing = { 70f, 45f, 32f };
            for (int pass = 0; pass < spacing.Length && chosen.Count < target; pass++)
                for (int i = 0; i < candidates.Count && chosen.Count < target; i++)
                {
                    bool ok = true;
                    for (int j = 0; j < chosen.Count && ok; j++) ok = (chosen[j].Pos - candidates[i].Pos).sqrMagnitude >= spacing[pass] * spacing[pass];
                    if (ok) chosen.Add(candidates[i]);
                }
            if (ringCoreMesh == null) BuildRingMeshes();
            var core = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false, 1.4f, 5f);
            var halo = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false);
            for (int i = 0; i < chosen.Count; i++)
            {
                var c = chosen[i];
                var go = new GameObject("SPEED sky boost ring " + i);
                go.transform.SetParent(root, false);
                go.transform.SetPositionAndRotation(c.Pos, Quaternion.LookRotation(c.Fwd, Vector3.up));
                var spinner = new GameObject("Spinner").transform;
                spinner.SetParent(go.transform, false);
                var ring = new Ring { T = go.transform, Spinner = spinner, Center = c.Pos, Normal = c.Fwd };
                ring.Core = SpeedGlowMaterials.Attach(spinner.gameObject, ringCoreMesh, core);
                var haloGo = new GameObject("Halo");
                haloGo.transform.SetParent(go.transform, false);
                ring.Halo = SpeedGlowMaterials.Attach(haloGo, ringHaloMesh, halo);
                rings.Add(ring);
                RingCenters.Add(c.Pos);
                RingNormals.Add(c.Fwd);
            }
        }

        // ---------------------------------------------------------------- meshes

        static Mesh BuildPadMesh()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            float hw = PadWidth * .5f, hl = PadLength * .5f;
            Color ink = SpeedPalette.WithAlpha(SpeedPalette.Ink, .86f);
            b.Quad(new Vector3(-hw, .035f, -hl), new Vector3(-hw, .035f, hl), new Vector3(hw, .035f, hl), new Vector3(hw, .035f, -hl), ink);
            // Crimson frame and glowing side rails.
            float t = .13f, y = .045f;
            Color crimson = SpeedPalette.Crimson;
            b.Quad(new Vector3(-hw, y, -hl), new Vector3(-hw, y, hl), new Vector3(-hw + t, y, hl), new Vector3(-hw + t, y, -hl), crimson);
            b.Quad(new Vector3(hw - t, y, -hl), new Vector3(hw - t, y, hl), new Vector3(hw, y, hl), new Vector3(hw, y, -hl), crimson);
            b.Quad(new Vector3(-hw, y, -hl), new Vector3(-hw, y, -hl + t), new Vector3(hw, y, -hl + t), new Vector3(hw, y, -hl), crimson);
            b.Quad(new Vector3(-hw, y, hl - t), new Vector3(-hw, y, hl), new Vector3(hw, y, hl), new Vector3(hw, y, hl - t), crimson);
            // Low glowing walls on the long edges so the pad reads from a distance and at a glance.
            Color glowBottom = SpeedPalette.WithAlpha(SpeedPalette.Crimson, .75f), glowTop = SpeedPalette.WithAlpha(SpeedPalette.Crimson, 0f);
            b.QuadColors(new Vector3(-hw, .04f, -hl), new Vector3(-hw, .42f, -hl), new Vector3(-hw, .42f, hl), new Vector3(-hw, .04f, hl), glowBottom, glowTop, glowTop, glowBottom);
            b.QuadColors(new Vector3(hw, .04f, -hl), new Vector3(hw, .42f, -hl), new Vector3(hw, .42f, hl), new Vector3(hw, .04f, hl), glowBottom, glowTop, glowTop, glowBottom);
            // Three pulsing chevrons; the pulse travels from back to front.
            for (int i = 0; i < 3; i++)
            {
                b.Pulse = new Vector2(i * 1.3f, 1f);
                Color c = i == 1 ? SpeedPalette.Crimson : SpeedPalette.Volt;
                b.Chevron(new Vector3(0, 0, -1.45f + i * 1.45f), Vector3.right, Vector3.forward, Vector3.up, 2.45f, 1.05f, .42f, .058f, c);
            }
            b.Pulse = Vector2.zero;
            return b.Build("SPEED boost pad");
        }

        static void BuildRingMeshes()
        {
            var b = new SpeedMeshBuilder { Shade = true, Ambient = .7f };
            b.Torus(Vector3.zero, Quaternion.identity, RingRadius, .2f, 8, 6, SpeedPalette.Violet);
            // Volt speed chevrons on the inner rim, pointing through the ring (+Z); the pulse chases around the ring.
            b.Shade = false;
            for (int k = 0; k < 8; k++)
            {
                float a = (k * 45f + 22.5f) * Mathf.Deg2Rad;
                Vector3 radial = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0);
                Vector3 tangent = new Vector3(-Mathf.Sin(a), Mathf.Cos(a), 0);
                b.Pulse = new Vector2(k * .78f, 1f);
                b.Chevron(radial * (RingRadius - .42f), tangent, Vector3.forward, -radial, .55f, .5f, .16f, 0f, SpeedPalette.Volt);
            }
            ringCoreMesh = b.Build("SPEED sky ring core");
            var h = new SpeedMeshBuilder { Shade = false };
            h.Torus(Vector3.zero, Quaternion.identity, RingRadius, .62f, 8, 4, SpeedPalette.WithAlpha(SpeedPalette.Violet, .32f));
            ringHaloMesh = h.Build("SPEED sky ring halo");
        }

        // ---------------------------------------------------------------- runtime

        public void Step(float dt, ref SpeedPlayerProbe probe, SpeedBoostSystem system, bool collect)
        {
            if (block == null) block = new MaterialPropertyBlock();
            float spin = Time.time * 40f;
            for (int i = 0; i < pads.Count; i++)
            {
                var pad = pads[i];
                if (pad.T == null) continue;
                pad.Cooldown = Mathf.Max(0f, pad.Cooldown - dt);
                if (probe.Valid)
                {
                    float dist2 = (pad.Pos - probe.Head).sqrMagnitude;
                    pad.R.enabled = dist2 < 240f * 240f;
                    if (collect && pad.Cooldown <= 0f && dist2 < 64f)
                    {
                        Vector3 d = probe.Feet - pad.Pos;
                        float lx = Vector3.Dot(d, pad.Right), lz = Vector3.Dot(d, pad.Fwd), ly = Vector3.Dot(d, pad.Normal);
                        if (Mathf.Abs(lx) <= PadWidth * .5f + .45f && Mathf.Abs(lz) <= PadLength * .5f + .6f && ly >= -.6f && ly <= 2.4f)
                        {
                            pad.Cooldown = PadCooldown;
                            pad.Flash = 1f;
                            system.TriggerBoost(SpeedBoostKind.BoostPad, pad.Fwd, PadImpulse, PadDuration, PadSpeedMult, PadThrust, PadMaxSpeed, PadDrag, "BOOST PAD");
                            SpeedModifierBus.RaiseSfx("boost_pad", pad.Pos, .85f);
                            system.Sparks(pad.Pos + pad.Normal * .3f, SpeedPalette.Volt, 18, pad.Fwd * 6f);
                        }
                    }
                }
                Flash(pad.R, ref pad.Flash, dt);
            }
            for (int i = 0; i < jumpLaunchers.Count; i++)
            {
                var jp = jumpLaunchers[i];
                if (jp.T == null) continue;
                jp.Cooldown = Mathf.Max(0f, jp.Cooldown - dt);
                if (probe.Valid)
                {
                    float dist2 = (jp.Pos - probe.Head).sqrMagnitude;
                    jp.R.enabled = dist2 < 260f * 260f;
                    if (collect && jp.Cooldown <= 0f && dist2 < 64f)
                    {
                        Vector3 d = probe.Feet - jp.Pos;
                        float ly = Vector3.Dot(d, jp.Normal);
                        float horiz2 = (d - jp.Normal * ly).sqrMagnitude;
                        if (horiz2 <= (JumpPadRadius + .45f) * (JumpPadRadius + .45f) && ly >= -.6f && ly <= 2.3f)
                        {
                            jp.Cooldown = JumpPadCooldown;
                            jp.Flash = 1f;
                            bool launched = system.Rig != null && system.Rig.TryLaunchPad(jp.LaunchDir, JumpPadSpeed);
                            if (!launched) SpeedModifierBus.RaiseVelocityImpulse(jp.LaunchDir, JumpPadSpeed);
                            SpeedModifierBus.RaiseSfx("boost_pad", jp.Pos, .9f);
                            system.Sparks(jp.Pos + jp.Normal * .4f, SpeedPalette.Cyan, 24, jp.LaunchDir * 9f);
                        }
                    }
                }
                Flash(jp.R, ref jp.Flash, dt);
            }
            for (int i = 0; i < rings.Count; i++)
            {
                var ring = rings[i];
                if (ring.T == null) continue;
                ring.Spinner.localRotation = Quaternion.Euler(0, 0, spin + i * 17f);
                ring.Cooldown = Mathf.Max(0f, ring.Cooldown - dt);
                if (collect && probe.Valid && ring.Cooldown <= 0f && Passed(ring, probe.PreviousBodyCenter, probe.BodyCenter))
                {
                    ring.Cooldown = RingCooldown;
                    ring.Flash = 1f;
                    Vector3 v = probe.Velocity;
                    float sign = Vector3.Dot(v, ring.Normal) >= 0f ? 1f : -1f;
                    Vector3 dir = v.sqrMagnitude > 1f ? (ring.Normal * sign * .6f + v.normalized * .4f).normalized : ring.Normal * sign;
                    system.TriggerBoost(SpeedBoostKind.SkyRing, dir, RingImpulse, RingDuration, RingSpeedMult, RingThrust, RingMaxSpeed, RingDrag, "SKY RING");
                    SpeedModifierBus.RaiseSfx("boost_ring", ring.Center, .9f);
                    system.Sparks(ring.Center, SpeedPalette.Violet, 28, dir * 8f);
                }
                Flash(ring.Core, ref ring.Flash, dt);
            }
        }

        static bool Passed(Ring ring, Vector3 prev, Vector3 cur)
        {
            Vector3 c = ring.Center, n = ring.Normal;
            if ((cur - c).sqrMagnitude > 60f * 60f) return false;
            float s0 = Vector3.Dot(prev - c, n), s1 = Vector3.Dot(cur - c, n);
            if (s0 * s1 > 0f || Mathf.Approximately(s0, s1)) return false;
            float t = s0 / (s0 - s1);
            Vector3 p = prev + (cur - prev) * t;
            return (p - c).sqrMagnitude <= (RingRadius * 1.15f) * (RingRadius * 1.15f);
        }

        void Flash(MeshRenderer r, ref float flash, float dt)
        {
            if (r == null || flash <= 0f) return;
            flash = Mathf.Max(0f, flash - dt * 2.2f);
            if (flash <= 0f) { r.SetPropertyBlock(null); return; }
            block.Clear();
            block.SetColor("_Color", Color.white * (1f + 1.6f * flash));
            r.SetPropertyBlock(block);
        }
    }
}
#endif
