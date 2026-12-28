#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Floating, spinning, grabbable speed items (Nitro Canister, Phantom Overdrive Cell, Shock-Surge Orb,
    /// Triple-Charge Boost Pack) scattered deterministically over any Forge map. Collected by reaching out
    /// with either VR hand or by running/flying through. Owned and stepped by <see cref="SpeedBoostSystem"/>.
    /// </summary>
    public sealed class SpeedBoostPickups
    {
        public const float RespawnSeconds = 14f;
        public const float HandReach = .95f;
        public const float BodyReach = 1.65f;
        const float SpawnInSeconds = .55f;

        sealed class Item
        {
            public SpeedBoostKind Kind;
            public Transform T, Spinner, Orbit;
            public Vector3 Home;
            public float Respawn, SpawnIn = 1f, Phase;
            public bool Available = true;
        }

        readonly List<Item> items = new List<Item>();
        Transform root;
        static readonly Dictionary<SpeedBoostKind, Mesh> meshes = new Dictionary<SpeedBoostKind, Mesh>();
        static Mesh tripleCapsule, haloMesh;

        public int Count { get { return items.Count; } }
        public int AvailableCount { get { int n = 0; foreach (var i in items) if (i.Available) n++; return n; } }

        public void Build(Transform mapRoot, string mapId, Transform exclude, Transform parent, SpeedBoostPads pads)
        {
            Clear();
            if (pads == null || !pads.HasBounds) return;
            Bounds bounds = pads.MapBounds;
            var rng = new System.Random(SpeedMapScan.StableSeed(mapId, 37));
            int target = rng.Next(16, 25);
            var spots = new List<Vector3>();
            var air = new List<bool>();
            // 1) Along ring flight lines: lead-in and exit of half the rings.
            for (int i = 0; i < pads.RingCenters.Count && spots.Count < target / 4; i++)
            {
                float side = rng.NextDouble() < .5 ? -1f : 1f;
                Vector3 p = pads.RingCenters[i] + pads.RingNormals[i] * side * SpeedMapScan.Range(rng, 12f, 20f);
                if (SpeedMapScan.SphereFree(p, 1.4f) && Spaced(spots, p, 8f)) { spots.Add(p); air.Add(true); }
            }
            // 2) Ground items (and ledge items) on walkable surfaces, 3) open-air items above terrain.
            Vector3 min = bounds.min, size = bounds.size;
            for (int attempt = 0; attempt < 500 && spots.Count < target; attempt++)
            {
                Vector3 xz = new Vector3(min.x + size.x * SpeedMapScan.Range(rng, .04f, .96f), 0, min.z + size.z * SpeedMapScan.Range(rng, .04f, .96f));
                bool wantAir = rng.NextDouble() < .3;
                float alt = wantAir ? SpeedMapScan.Range(rng, 6f, 22f) : 1.4f;
                RaycastHit hit;
                if (!SpeedMapScan.DropToSurface(xz, bounds, pads.AcceptRoot, exclude, out hit)) continue;
                if (!wantAir && hit.normal.y < .72f) continue;
                Vector3 p = hit.point + Vector3.up * alt;
                if (!SpeedMapScan.SphereFree(p, wantAir ? 1.6f : .7f)) continue;
                if (!Spaced(spots, p, 8f) || !Spaced(pads.PadPositions, p, 5f)) continue;
                spots.Add(p); air.Add(wantAir);
            }
            // Deterministic kinds: at least two of each, then air favours Overdrive/Shock and ground favours Nitro/Triple.
            var kinds = new SpeedBoostKind[spots.Count];
            for (int i = 0; i < spots.Count; i++)
            {
                if (i < 8) { kinds[i] = (SpeedBoostKind)(1 + i % 4); continue; }
                double r = rng.NextDouble();
                kinds[i] = air[i]
                    ? (r < .2 ? SpeedBoostKind.NitroCanister : r < .55 ? SpeedBoostKind.PhantomOverdrive : r < .85 ? SpeedBoostKind.ShockSurge : SpeedBoostKind.TripleCharge)
                    : (r < .4 ? SpeedBoostKind.NitroCanister : r < .6 ? SpeedBoostKind.PhantomOverdrive : r < .75 ? SpeedBoostKind.ShockSurge : SpeedBoostKind.TripleCharge);
            }
            // Shuffle the guaranteed kinds so spot order does not decide them.
            for (int i = Mathf.Min(8, kinds.Length) - 1; i > 0; i--) { int j = rng.Next(i + 1); var t = kinds[i]; kinds[i] = kinds[j]; kinds[j] = t; }

            root = new GameObject("SPEED boost pickups").transform;
            root.SetParent(parent, false);
            var solid = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false);
            var glow = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false);
            EnsureMeshes();
            for (int i = 0; i < spots.Count; i++)
            {
                var kind = kinds[i];
                var go = new GameObject("SPEED pickup " + Label(kind) + " " + i);
                go.transform.SetParent(root, false);
                go.transform.position = spots[i];
                var item = new Item { Kind = kind, T = go.transform, Home = spots[i], Phase = (float)rng.NextDouble() * 6.28f };
                item.Spinner = new GameObject("Spinner").transform;
                item.Spinner.SetParent(go.transform, false);
                SpeedGlowMaterials.Attach(item.Spinner.gameObject, meshes[kind], solid);
                if (kind == SpeedBoostKind.TripleCharge)
                {
                    item.Orbit = new GameObject("Orbit").transform;
                    item.Orbit.SetParent(go.transform, false);
                    for (int k = 0; k < 3; k++)
                    {
                        var cap = new GameObject("Boost capsule " + k).transform;
                        cap.SetParent(item.Orbit, false);
                        float a = k * 120f * Mathf.Deg2Rad;
                        cap.localPosition = new Vector3(Mathf.Cos(a) * .42f, 0, Mathf.Sin(a) * .42f);
                        cap.localRotation = Quaternion.Euler(0, -k * 120f, 18f);
                        SpeedGlowMaterials.Attach(cap.gameObject, tripleCapsule, solid);
                    }
                }
                var halo = new GameObject("Halo");
                halo.transform.SetParent(go.transform, false);
                halo.transform.localScale = Vector3.one * .78f;
                var haloRenderer = SpeedGlowMaterials.Attach(halo, haloMesh, glow);
                var tint = new MaterialPropertyBlock();
                tint.SetColor("_Color", KindColor(kind) * .55f);
                haloRenderer.SetPropertyBlock(tint);
                items.Add(item);
            }
        }

        static bool Spaced(List<Vector3> list, Vector3 p, float spacing)
        {
            for (int i = 0; i < list.Count; i++) if ((list[i] - p).sqrMagnitude < spacing * spacing) return false;
            return true;
        }

        public void Clear()
        {
            items.Clear();
            if (root != null) Object.Destroy(root.gameObject);
            root = null;
        }

        /// <summary>Make every item available again (match reset).</summary>
        public void RespawnAll()
        {
            foreach (var item in items)
            {
                item.Available = true; item.SpawnIn = 1f; item.Respawn = 0f;
                if (item.T != null) item.T.gameObject.SetActive(true);
            }
        }

        public static string Label(SpeedBoostKind kind)
        {
            switch (kind)
            {
                case SpeedBoostKind.NitroCanister: return "NITRO";
                case SpeedBoostKind.PhantomOverdrive: return "OVERDRIVE";
                case SpeedBoostKind.ShockSurge: return "SHOCK SURGE";
                case SpeedBoostKind.TripleCharge: return "TRIPLE";
                case SpeedBoostKind.BoostPad: return "BOOST PAD";
                case SpeedBoostKind.SkyRing: return "SKY RING";
                default: return "";
            }
        }

        public static Color KindColor(SpeedBoostKind kind)
        {
            switch (kind)
            {
                case SpeedBoostKind.NitroCanister: return SpeedPalette.Crimson;
                case SpeedBoostKind.PhantomOverdrive: return SpeedPalette.Violet;
                case SpeedBoostKind.ShockSurge: return SpeedPalette.Cyan;
                case SpeedBoostKind.TripleCharge: return SpeedPalette.Gold;
                case SpeedBoostKind.SkyRing: return SpeedPalette.Violet;
                default: return SpeedPalette.Volt;
            }
        }

        // ---------------------------------------------------------------- runtime

        public void Step(float dt, ref SpeedPlayerProbe probe, SpeedBoostSystem system, bool collect)
        {
            float time = Time.time;
            for (int i = 0; i < items.Count; i++)
            {
                var item = items[i];
                if (item.T == null) continue;
                if (!item.Available)
                {
                    item.Respawn -= dt;
                    if (item.Respawn > 0f) continue;
                    item.Available = true; item.SpawnIn = 0f;
                    item.T.gameObject.SetActive(true);
                }
                if (probe.Valid)
                {
                    bool near = (item.Home - probe.Head).sqrMagnitude < 190f * 190f;
                    if (item.T.gameObject.activeSelf != near) item.T.gameObject.SetActive(near);
                    if (!near) continue;
                }
                // Spin, bob and the spawn-in pop (ease-out-back).
                item.SpawnIn = Mathf.Min(1f, item.SpawnIn + dt / SpawnInSeconds);
                float s = EaseOutBack(item.SpawnIn);
                item.T.localScale = Vector3.one * Mathf.Max(.001f, s);
                item.T.position = item.Home + Vector3.up * (Mathf.Sin(time * 2.1f + item.Phase) * .15f);
                item.Spinner.localRotation = Quaternion.Euler(item.Kind == SpeedBoostKind.NitroCanister ? 14f : 0f, time * 95f + item.Phase * 57f, 0f);
                if (item.Orbit != null) item.Orbit.localRotation = Quaternion.Euler(0, -time * 190f, 0);
                if (!collect || !probe.Valid || item.SpawnIn < .5f) continue;
                Vector3 p = item.T.position;
                bool grabbed = probe.LeftTracked && (probe.LeftHand - p).sqrMagnitude <= HandReach * HandReach
                    || probe.RightTracked && (probe.RightHand - p).sqrMagnitude <= HandReach * HandReach;
                bool touched = SpeedMapScan.ClosestDistanceToSegment(p, probe.PreviousBodyCenter, probe.BodyCenter) <= BodyReach;
                if (!grabbed && !touched) continue;
                item.Available = false;
                item.Respawn = AllNighter.RiffMods.PickupSeconds;
                item.T.gameObject.SetActive(false);
                system.ApplyPickup(item.Kind, p);
                SpeedModifierBus.RaiseSfx("boost_pickup", p, .85f);
                system.Sparks(p, KindColor(item.Kind), 26, probe.Velocity * .35f);
            }
        }

        static float EaseOutBack(float t)
        {
            const float c1 = 1.70158f, c3 = c1 + 1f;
            float u = t - 1f;
            return 1f + c3 * u * u * u + c1 * u * u;
        }

        // ---------------------------------------------------------------- meshes

        static void EnsureMeshes()
        {
            if (meshes.Count == 4 && tripleCapsule != null && haloMesh != null) return;
            meshes.Clear();
            meshes[SpeedBoostKind.NitroCanister] = NitroMesh();
            meshes[SpeedBoostKind.PhantomOverdrive] = OverdriveMesh();
            meshes[SpeedBoostKind.ShockSurge] = ShockMesh();
            meshes[SpeedBoostKind.TripleCharge] = TripleCoreMesh();
            tripleCapsule = CapsuleMesh();
            var h = new SpeedMeshBuilder { Shade = false };
            h.Sphere(Vector3.zero, 1f, 6, 10, new Color(1f, 1f, 1f, .35f));
            haloMesh = h.Build("SPEED pickup halo");
        }

        static Mesh NitroMesh()
        {
            var b = new SpeedMeshBuilder();
            Quaternion q = Quaternion.identity;
            b.Frustum(new Vector3(0, -.42f, 0), q, .22f, .22f, .66f, 12, SpeedPalette.Crimson, SpeedPalette.Steel);
            b.Frustum(new Vector3(0, -.1f, 0), q, .232f, .232f, .07f, 12, SpeedPalette.Volt, SpeedPalette.Volt);       // volt band
            b.Frustum(new Vector3(0, -.48f, 0), q, .2f, .2f, .06f, 12, SpeedPalette.Steel, SpeedPalette.Steel);       // base ring
            b.Frustum(new Vector3(0, .24f, 0), q, .16f, .1f, .1f, 10, SpeedPalette.Steel, SpeedPalette.Steel);        // valve cap
            b.Shade = false;
            b.Pulse = new Vector2(0f, 1f);
            b.Frustum(new Vector3(0, .34f, 0), q, .12f, 0f, .32f, 8, SpeedPalette.Orange, SpeedPalette.Orange);       // flame
            b.Frustum(new Vector3(0, .34f, 0), q, .07f, 0f, .46f, 6, SpeedPalette.Gold, SpeedPalette.Gold);           // flame core
            return b.Build("SPEED nitro canister");
        }

        static Mesh OverdriveMesh()
        {
            var b = new SpeedMeshBuilder { Ambient = .62f };
            b.Octahedron(Vector3.zero, .36f, 1.45f, SpeedPalette.Violet, SpeedPalette.Hex(0x5A, 0x20, 0xC8));
            b.Shade = false;
            b.Torus(Vector3.zero, Quaternion.Euler(90f, 0, 0), .52f, .035f, 16, 4, SpeedPalette.Volt);
            b.Torus(Vector3.zero, Quaternion.Euler(30f, 0, 0), .46f, .025f, 14, 4, SpeedPalette.Volt);
            return b.Build("SPEED phantom overdrive cell");
        }

        static Mesh ShockMesh()
        {
            var b = new SpeedMeshBuilder { Ambient = .7f };
            b.Sphere(Vector3.zero, .3f, 6, 10, SpeedPalette.Cyan);
            Vector3[] dirs =
            {
                Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back,
                new Vector3(1,1,1), new Vector3(-1,1,1), new Vector3(1,1,-1), new Vector3(-1,1,-1),
                new Vector3(1,-1,1), new Vector3(-1,-1,1), new Vector3(1,-1,-1), new Vector3(-1,-1,-1),
            };
            for (int i = 0; i < dirs.Length; i++)
            {
                Vector3 d = dirs[i].normalized;
                b.Frustum(d * .24f, Quaternion.FromToRotation(Vector3.up, d), .07f, 0f, .26f, 5, SpeedPalette.Volt, SpeedPalette.Volt, false, false);
            }
            return b.Build("SPEED shock surge orb");
        }

        static Mesh TripleCoreMesh()
        {
            var b = new SpeedMeshBuilder { Ambient = .7f };
            b.Sphere(Vector3.zero, .13f, 5, 8, SpeedPalette.Volt);
            b.Shade = false;
            b.Torus(Vector3.zero, Quaternion.Euler(90f, 0, 0), .42f, .018f, 18, 3, SpeedPalette.WithAlpha(SpeedPalette.Gold, 1f));
            return b.Build("SPEED triple charge core");
        }

        static Mesh CapsuleMesh()
        {
            var b = new SpeedMeshBuilder();
            Quaternion side = Quaternion.Euler(0, 0, 90f); // capsule axis along X, the orbit tangent at rest
            b.Frustum(new Vector3(-.13f, 0, 0), Quaternion.Euler(0, 0, -90f), .075f, .075f, .26f, 10, SpeedPalette.Gold, SpeedPalette.Gold, false, false);
            b.Frustum(new Vector3(.13f, 0, 0), Quaternion.Euler(0, 0, -90f), .075f, 0f, .1f, 10, SpeedPalette.Volt, SpeedPalette.Volt, false, false);
            b.Frustum(new Vector3(-.13f, 0, 0), side, .075f, .03f, .08f, 10, SpeedPalette.Crimson, SpeedPalette.Crimson, false, true);
            return b.Build("SPEED triple boost capsule");
        }
    }
}
#endif
