#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    /// <summary>
    /// F1 (B5): one fixed-size mesh with a slot of 3 cross-sections (54 vertices, 108 indices) per road segment.
    /// The index buffer is built once; only slots that changed in a frame are uploaded (geometry on birth and
    /// expiry, the small timing stream on hardening and early dissolve). Dead slots are all-zero, degenerate
    /// triangles. One renderer, one material, one draw call. Timing lives in a vertex stream (TEXCOORD2), so the
    /// shader no longer needs a per-frame 240-entry array.
    /// </summary>
    internal sealed class SpeedSkyRoadMesh : IDisposable
    {
        const int VerticesPerSection = 18, VerticesPerSlot = VerticesPerSection * 3, IndicesPerSlot = (VerticesPerSection / 2) * 6 * 2;
        const int MaxRun = 32;
        const byte GeometryDirty = 1, TimingDirty = 2;
        const MeshUpdateFlags Quiet = MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontRecalculateBounds |
            MeshUpdateFlags.DontNotifyMeshUsers | MeshUpdateFlags.DontResetBoneBounds;
        static readonly int ClockId = Shader.PropertyToID("_RoadClock");

        [StructLayout(LayoutKind.Sequential)]
        struct RoadVertex
        {
            public Vector3 Position;
            public Color Primary;
            public Vector4 Coordinates; // slot, across, surface (0 deck, 1 curb, 2 keel), distance along
            public Vector4 Style;       // accent rgb, pattern id
        }

        readonly Mesh mesh;
        readonly Material material;
        readonly MeshRenderer renderer;
        readonly int slotCount;
        readonly byte[] dirty;
        readonly List<int> dirtySlots = new List<int>(64);
        readonly RoadVertex[] geometry = new RoadVertex[MaxRun * VerticesPerSlot];
        readonly Vector4[] timing = new Vector4[MaxRun * VerticesPerSlot];
        int drawnSlots = -1, drawnFirst = -1;
        bool boundsDirty;

        internal SpeedSkyRoadMesh(GameObject world, int slotCount)
        {
            Shader shader = Resources.Load<Shader>("SpeedSkyRoad");
            if (shader == null) throw new InvalidOperationException("SPEED sky road shader is missing.");
            if (slotCount * VerticesPerSlot > ushort.MaxValue) throw new ArgumentOutOfRangeException(nameof(slotCount));
            this.slotCount = slotCount;
            dirty = new byte[slotCount];
            material = new Material(shader) { name = "SPEED sky road asphalt and curbs" };
            mesh = new Mesh { name = "Joined SPEED sky road ribbon" };
            mesh.MarkDynamic();

            int vertexCount = slotCount * VerticesPerSlot, indexCount = slotCount * IndicesPerSlot;
            mesh.SetVertexBufferParams(vertexCount,
                new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3, 0),
                new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.Float32, 4, 0),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 4, 0),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.Float32, 4, 0),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord2, VertexAttributeFormat.Float32, 4, 1));
            // Start with every slot degenerate (the scratch arrays are still zero here).
            for (int at = 0; at < vertexCount; at += geometry.Length)
            {
                int count = Mathf.Min(geometry.Length, vertexCount - at);
                mesh.SetVertexBufferData(geometry, 0, at, count, 0, Quiet);
                mesh.SetVertexBufferData(timing, 0, at, count, 1, Quiet);
            }

            var indices = new ushort[indexCount];
            int n = 0;
            for (int slot = 0; slot < slotCount; slot++)
            {
                int start = slot * VerticesPerSlot, middle = start + VerticesPerSection, end = middle + VerticesPerSection;
                Join(indices, ref n, start, middle);
                Join(indices, ref n, middle, end);
            }
            mesh.SetIndexBufferParams(indexCount, IndexFormat.UInt16);
            mesh.SetIndexBufferData(indices, 0, 0, indexCount, Quiet);
            mesh.subMeshCount = 1;
            SetDrawRange(0, 0, new Bounds());

            world.AddComponent<MeshFilter>().sharedMesh = mesh;
            renderer = world.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            renderer.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
            renderer.enabled = false;
        }

        internal void MarkSegment(int slot) => Mark(slot, GeometryDirty | TimingDirty);
        internal void MarkTiming(int slot) => Mark(slot, TimingDirty);
        internal void MarkCleared(int slot) => Mark(slot, GeometryDirty);

        void Mark(int slot, byte bits)
        {
            if ((uint)slot >= (uint)slotCount) return;
            if (dirty[slot] == 0) dirtySlots.Add(slot);
            dirty[slot] |= bits;
            if ((bits & GeometryDirty) != 0) boundsDirty = true;
        }

        // F2: the draw covers only [firstSlot, usedSlots), the alive span, so burned-away trails stop costing vertex work.
        internal void Flush(SpeedSkyRoads.Segment[] slots, int firstSlot, int usedSlots, int alive, float now, float dissolve)
        {
            // Scene teardown (leaving play mode, map unload) can destroy the renderer before SpeedSkyRoads.OnDisable resets.
            if (renderer == null) return;
            if (dirtySlots.Count > 0)
            {
                dirtySlots.Sort();
                UploadRuns(slots, GeometryDirty);
                UploadRuns(slots, TimingDirty);
                for (int i = 0; i < dirtySlots.Count; i++) dirty[dirtySlots[i]] = 0;
                dirtySlots.Clear();
            }
            if (firstSlot > usedSlots) firstSlot = usedSlots;
            if (boundsDirty || usedSlots != drawnSlots || firstSlot != drawnFirst)
            {
                SetDrawRange(firstSlot, usedSlots, AliveBounds(slots, firstSlot, usedSlots));
                boundsDirty = false;
            }
            renderer.enabled = alive > 0;
            if (renderer.enabled) material.SetVector(ClockId, new Vector4(now, dissolve, 0f, 0f));
        }

        void UploadRuns(SpeedSkyRoads.Segment[] slots, byte bit)
        {
            int runStart = -1, runLength = 0;
            for (int i = 0; i < dirtySlots.Count; i++)
            {
                int slot = dirtySlots[i];
                if ((dirty[slot] & bit) == 0) continue;
                if (runLength > 0 && (slot != runStart + runLength || runLength == MaxRun))
                {
                    Upload(bit, runStart, runLength);
                    runLength = 0;
                }
                if (runLength == 0) runStart = slot;
                int offset = runLength * VerticesPerSlot;
                if (bit == GeometryDirty) WriteGeometry(slots[slot], slot, offset);
                else WriteTiming(slots[slot], offset);
                runLength++;
            }
            if (runLength > 0) Upload(bit, runStart, runLength);
        }

        void Upload(byte bit, int firstSlot, int count)
        {
            int vertices = count * VerticesPerSlot, at = firstSlot * VerticesPerSlot;
            if (bit == GeometryDirty) mesh.SetVertexBufferData(geometry, 0, at, vertices, 0, Quiet);
            else mesh.SetVertexBufferData(timing, 0, at, vertices, 1, Quiet);
        }

        void WriteTiming(SpeedSkyRoads.Segment segment, int offset)
        {
            // w: whole part = road kind (SpeedSkyRoads.RoadKind), fraction = how hot it was laid (HEAT, 0..0.9).
            var value = segment.Alive ? new Vector4(segment.Born, segment.HardenedAt, segment.Expires, segment.Kind + Mathf.Clamp01(segment.Glow) * .9f) : Vector4.zero;
            for (int i = 0; i < VerticesPerSlot; i++) timing[offset + i] = value;
        }

        void WriteGeometry(SpeedSkyRoads.Segment segment, int slot, int offset)
        {
            if (!segment.Alive)
            {
                Array.Clear(geometry, offset, VerticesPerSlot);
                return;
            }
            var primary = segment.PrimaryColor;
            var accent = new Vector4(segment.AccentColor.r, segment.AccentColor.g, segment.AccentColor.b, segment.PatternId);
            WriteSection(segment.Start, offset, slot, primary, accent);
            WriteSection(segment.Middle, offset + VerticesPerSection, slot + .5f, primary, accent);
            WriteSection(segment.End, offset + VerticesPerSection * 2, slot + 1f, primary, accent);
        }

        void WriteSection(in SpeedSkyRoads.Section section, int at, float slot, Color primary, Vector4 accentAndPattern)
        {
            float half = section.Width * .5f;
            float inset = Mathf.Min(.075f, half * .3f);
            Vector3 left = section.Center - section.Right * half;
            Vector3 right = section.Center + section.Right * half;
            Vector3 leftInner = left + section.Right * inset;
            Vector3 rightInner = right - section.Right * inset;
            Vector3 lift = section.Normal * .055f;
            Vector3 leftBottom = left - section.Normal * .10f;
            Vector3 rightBottom = right - section.Normal * .10f;
            Vector3 keel = section.Center - section.Normal * .18f;
            float along = section.Distance;
            float railUv = inset / section.Width;

            Pair(ref at, left, right, 0f, 1f, 0f, along, slot, primary, accentAndPattern);                              // deck
            Pair(ref at, leftInner, leftInner + lift, railUv, railUv, 1f, along, slot, primary, accentAndPattern);     // inner curb
            Pair(ref at, left + lift, leftInner + lift, 0f, railUv, 1f, along, slot, primary, accentAndPattern);       // left rail top
            Pair(ref at, leftBottom, left + lift, 0f, 0f, 1f, along, slot, primary, accentAndPattern);                   // left outer wall
            Pair(ref at, rightInner + lift, rightInner, 1f - railUv, 1f - railUv, 1f, along, slot, primary, accentAndPattern);
            Pair(ref at, rightInner + lift, right + lift, 1f - railUv, 1f, 1f, along, slot, primary, accentAndPattern); // right rail top
            Pair(ref at, right + lift, rightBottom, 1f, 1f, 1f, along, slot, primary, accentAndPattern);
            Pair(ref at, keel, leftBottom, .5f, 0f, 2f, along, slot, primary, accentAndPattern);                       // underside
            Pair(ref at, rightBottom, keel, 1f, .5f, 2f, along, slot, primary, accentAndPattern);
        }

        void Pair(ref int at, Vector3 a, Vector3 b, float acrossA, float acrossB, float surface, float along, float slot, Color primary, Vector4 accentAndPattern)
        {
            geometry[at++] = new RoadVertex { Position = a, Primary = primary, Coordinates = new Vector4(slot, acrossA, surface, along), Style = accentAndPattern };
            geometry[at++] = new RoadVertex { Position = b, Primary = primary, Coordinates = new Vector4(slot, acrossB, surface, along), Style = accentAndPattern };
        }

        static void Join(ushort[] indices, ref int n, int start, int end)
        {
            for (int i = 0; i < VerticesPerSection; i += 2)
            {
                int a = start + i, b = end + i;
                indices[n++] = (ushort)a; indices[n++] = (ushort)b; indices[n++] = (ushort)(a + 1);
                indices[n++] = (ushort)(a + 1); indices[n++] = (ushort)b; indices[n++] = (ushort)(b + 1);
            }
        }

        static Bounds AliveBounds(SpeedSkyRoads.Segment[] slots, int firstSlot, int usedSlots)
        {
            bool any = false;
            Bounds bounds = default;
            for (int i = firstSlot; i < usedSlots; i++)
            {
                var segment = slots[i];
                if (!segment.Alive) continue;
                if (!any) { bounds = new Bounds(segment.Start.Center, Vector3.zero); any = true; }
                else bounds.Encapsulate(segment.Start.Center);
                bounds.Encapsulate(segment.Middle.Center);
                bounds.Encapsulate(segment.End.Center);
            }
            if (any) bounds.Expand(3.4f); // widest road (2.8 m) plus curbs and keel, on every side
            return bounds;
        }

        void SetDrawRange(int firstSlot, int usedSlots, Bounds bounds)
        {
            drawnSlots = usedSlots;
            drawnFirst = firstSlot;
            int count = Mathf.Max(0, usedSlots - firstSlot);
            if (count == 0) firstSlot = 0;   // an empty draw: keep the vertex window inside the buffer
            // Indices stay absolute (the index buffer is built once); firstVertex/vertexCount bound the vertex fetch.
            mesh.SetSubMesh(0, new SubMeshDescriptor(firstSlot * IndicesPerSlot, count * IndicesPerSlot, MeshTopology.Triangles)
            {
                firstVertex = firstSlot * VerticesPerSlot,
                vertexCount = Mathf.Max(1, count * VerticesPerSlot),
                bounds = bounds
            }, Quiet);
            mesh.bounds = bounds;
        }

        public void Dispose()
        {
            SpeedSkyRoads.DisposeObject(mesh);
            SpeedSkyRoads.DisposeObject(material);
        }
    }
}
#endif
