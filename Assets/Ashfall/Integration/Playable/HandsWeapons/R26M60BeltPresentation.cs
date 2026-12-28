#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // The donor belt already has eight linked rounds, ordered here from the box to the tray.
    // Keep its four material draws and recycle the original vertex buffers across feed steps.
    internal sealed class R26M60BeltPresentation : IDisposable
    {
        const float FeedSeconds = .075f;
        const int TrayEntrance = 6;
        static readonly Vector3[] Stops =
        {
            new Vector3(-.1882f,.0093f,0), new Vector3(-.1698f,.0157f,0),
            new Vector3(-.1538f,.0254f,0), new Vector3(-.1342f,.0319f,0),
            new Vector3(-.1126f,.0376f,0), new Vector3(-.0927f,.0389f,0),
            new Vector3(-.0714f,.0378f,0), new Vector3(-.0509f,.0337f,0)
        };
        static readonly MeshUpdateFlags UpdateFlags = MeshUpdateFlags.DontRecalculateBounds |
            MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontResetBoneBounds;

        readonly MeshRenderer[] source;
        readonly Strip[] strips;
        readonly Vector3[] offsets = new Vector3[Stops.Length];
        R24M60Owner previousOwner;
        int loaded;
        long shots;
        float start = float.NegativeInfinity, lastTravel = -1;

        public Transform Root { get; }

        public R26M60BeltPresentation(Transform belt)
        {
            source = belt.GetComponentsInChildren<MeshRenderer>(true);
            Root = new GameObject("Local advancing M60 belt").transform;
            Root.SetParent(belt, false);
            Root.gameObject.SetActive(false);
            strips = new Strip[source.Length];
            for (int i = 0; i < strips.Length; i++) strips[i] = new Strip(source[i], Root);
        }

        public void Present(R24M60Owner owner, bool visible)
        {
            if (!visible)
            {
                if (Root.gameObject.activeSelf) SetVisible(false);
                previousOwner = null;
                return;
            }

            int nextLoaded = owner.Loaded;
            long nextShots = owner.Snapshot.Shots;
            bool firing = owner.Stage == R24M60Stage.Ready && owner.BeltFed;
            bool sameOwner = ReferenceEquals(previousOwner, owner);
            if (firing && sameOwner && nextShots > shots && nextLoaded < loaded) start = Time.time;
            else if (!sameOwner || !firing || nextLoaded > loaded) start = float.NegativeInfinity;

            float travel = Mathf.SmoothStep(0, 1, (Time.time - start) / FeedSeconds);
            if (nextLoaded != loaded || travel != lastTravel)
            {
                for (int i = 0; i < offsets.Length; i++)
                {
                    Vector3 prior = i == 0 ? 2 * Stops[0] - Stops[1] : Stops[i - 1];
                    offsets[i] = (prior - Stops[i]) * (1 - travel);
                }
                // The last two stops sit beneath the cover. A short belt ends at the
                // entrance so the last cartridge is visible until the gun feeds it.
                int end = Mathf.Clamp(nextLoaded, TrayEntrance, Stops.Length);
                int first = Mathf.Max(0, end - nextLoaded);
                foreach (var strip in strips) strip.Present(offsets, first, end);
            }
            previousOwner = owner;
            loaded = nextLoaded;
            shots = nextShots;
            lastTravel = travel;
            if (!Root.gameObject.activeSelf) SetVisible(true);
        }

        void SetVisible(bool visible)
        {
            foreach (var renderer in source) renderer.enabled = !visible;
            Root.gameObject.SetActive(visible);
        }

        public void Dispose()
        {
            foreach (var strip in strips) UnityEngine.Object.Destroy(strip.Mesh);
        }

        sealed class Strip
        {
            readonly Vector3[] rest, positions;
            readonly int[] slot, firstIndex;
            readonly Bounds bounds;
            int visibleFrom = -1, visibleUntil = -1;
            public Mesh Mesh { get; }

            public Strip(MeshRenderer renderer, Transform parent)
            {
                var donor = renderer.GetComponent<MeshFilter>().sharedMesh;
                Mesh = UnityEngine.Object.Instantiate(donor);
                Mesh.name = "Moving " + renderer.name;
                Mesh.MarkDynamic();
                rest = donor.vertices;
                positions = new Vector3[rest.Length];
                var triangles = donor.triangles;
                slot = RoundSlots(rest, triangles);
                var ordered = new int[triangles.Length];
                firstIndex = new int[Stops.Length + 1];
                for (int round = 0, at = 0; round < Stops.Length; round++)
                {
                    firstIndex[round] = at;
                    for (int i = 0; i < triangles.Length; i += 3)
                    {
                        if (slot[triangles[i]] != round) continue;
                        ordered[at++] = triangles[i];
                        ordered[at++] = triangles[i + 1];
                        ordered[at++] = triangles[i + 2];
                    }
                }
                firstIndex[Stops.Length] = triangles.Length;
                Mesh.SetIndices(ordered, MeshTopology.Triangles, 0);
                bounds = donor.bounds;
                bounds.Expand(.06f);
                Mesh.bounds = bounds;
                var go = new GameObject(Mesh.name);
                go.layer = renderer.gameObject.layer;
                go.transform.SetParent(parent, false);
                go.AddComponent<MeshFilter>().sharedMesh = Mesh;
                var moving = go.AddComponent<MeshRenderer>();
                moving.sharedMaterial = renderer.sharedMaterial;
                moving.shadowCastingMode = renderer.shadowCastingMode;
                moving.receiveShadows = renderer.receiveShadows;
            }

            public void Present(Vector3[] offsets, int firstVisible, int end)
            {
                for (int i = 0; i < rest.Length; i++) positions[i] = rest[i] + offsets[slot[i]];
                Mesh.SetVertices(positions, 0, positions.Length, UpdateFlags);
                if (visibleFrom == firstVisible && visibleUntil == end) return;
                visibleFrom = firstVisible;
                visibleUntil = end;
                int startIndex = firstIndex[firstVisible];
                var draw = new SubMeshDescriptor(startIndex, firstIndex[end] - startIndex)
                    { bounds = bounds, vertexCount = positions.Length };
                Mesh.SetSubMesh(0, draw, UpdateFlags);
            }
        }

        // Weld coincident donor vertices at load time so split normals and UV seams
        // cannot make half of a link follow a different round.
        static int[] RoundSlots(Vector3[] points, int[] triangles)
        {
            var welded = new Dictionary<Vector3Int, int>();
            var parent = new int[points.Length];
            var sum = new Vector3[points.Length];
            var count = new int[points.Length];
            for (int i = 0; i < points.Length; i++)
            {
                var key = Vector3Int.RoundToInt(points[i] * 100000f);
                int match;
                if (welded.TryGetValue(key, out match)) parent[i] = match;
                else { parent[i] = i; welded.Add(key, i); }
            }
            for (int i = 0; i < triangles.Length; i += 3)
            {
                int root = Find(parent, triangles[i]);
                parent[Find(parent, triangles[i + 1])] = root;
                parent[Find(parent, triangles[i + 2])] = root;
            }
            foreach (int vertex in welded.Values)
            {
                int root = Find(parent, vertex);
                sum[root] += points[vertex];
                count[root]++;
            }
            var slots = new int[points.Length];
            for (int i = 0; i < slots.Length; i++)
            {
                int root = Find(parent, i);
                Vector3 center = sum[root] / count[root];
                float best = float.PositiveInfinity;
                for (int round = 0; round < Stops.Length; round++)
                {
                    float dx = center.x - Stops[round].x, dy = center.y - Stops[round].y;
                    float distance = dx * dx + dy * dy;
                    if (distance < best) { best = distance; slots[i] = round; }
                }
            }
            return slots;
        }

        static int Find(int[] parent, int i)
        {
            while (parent[i] != i) { parent[i] = parent[parent[i]]; i = parent[i]; }
            return i;
        }
    }
}
#endif
