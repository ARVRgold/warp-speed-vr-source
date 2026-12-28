#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    // Builds fresh pieces in metres, with a centred X/Z footprint and the base at Y = 0.
    public static class R26BuilderStamps
    {
        const int MaxStampPieces = 40;
        static readonly IReadOnlyList<(string Name, Action<Layout> Build)> stamps = Array.AsReadOnly(
            new (string, Action<Layout>)[]
            {
                ("STAIRS", l => StairFlight(l, 1.25f, -2f, 8)),
                ("RAMP WITH RAILS", RampWithRails),
                ("LOW COVER", LowCover),
                ("DOORWAY WALL", DoorwayWall),
                ("WINDOW WALL", WindowWall),
                ("CORNER WALL", CornerWall),
                ("CRATE STACK", CrateStack),
                ("WALKWAY BRIDGE", WalkwayBridge),
                ("GATEWAY", Gateway),
                ("FIRING BUNKER", FiringBunker),
                ("RAMP PLATFORM", RampPlatform),
                ("GABLE HOUSE", GableHouse),
                ("WATCHTOWER", Watchtower),
                ("COLONNADE", Colonnade),
                ("ZIGZAG COVER", ZigzagCover),
                ("DOME SHELTER", DomeShelter),
                ("TERRACED PYRAMID", TerracedPyramid),
                ("FIELD FENCE", FieldFence),
                ("PINE TREE", PineTree),
                ("BOULDER CLUSTER", BoulderCluster),
            });

        public static int Count { get { return stamps.Count; } }
        public static string Name(int index) { return stamps[StampIndex(index)].Name; }

        public static List<R26BuilderPiece> Build(int index, int color, int finish)
        {
            var layout = new Layout(color, finish);
            stamps[StampIndex(index)].Build(layout);
            return layout.Pieces;
        }

        static int StampIndex(int index) { return index >= 0 && index < Count ? index : 0; }

        public static List<string> Validate()
        {
            var problems = new List<string>();
            var names = new HashSet<string>(StringComparer.Ordinal);
            if (Count < 18) problems.Add($"Library has {Count} stamps (minimum 18).");
            for (int i = 0; i < Count; i++)
            {
                string name = Name(i), label = $"Stamp {i + 1} ({name})";
                if (name.Length == 0 || name.Length > 18) problems.Add($"{label}: name must be 1 to 18 characters.");
                if (!names.Add(name)) problems.Add($"{label}: duplicate name.");
                foreach (char c in name)
                    if (!(c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == ' ' || c == '-'))
                    {
                        problems.Add($"{label}: invalid character '{c}' in name.");
                        break;
                    }

                var pieces = Build(i, 0, 0);
                if (pieces.Count == 0 || pieces.Count > MaxStampPieces)
                    problems.Add($"{label}: {pieces.Count} pieces (expected 1 to {MaxStampPieces}).");

                Vector3 min = Vector3.one * float.PositiveInfinity, max = Vector3.one * float.NegativeInfinity;
                bool boundsValid = pieces.Count > 0;
                for (int j = 0; j < pieces.Count; j++)
                {
                    var p = pieces[j];
                    if (!Finite(p.px) || !Finite(p.py) || !Finite(p.pz) || !Finite(p.qx) || !Finite(p.qy)
                        || !Finite(p.qz) || !Finite(p.qw) || !Finite(p.sx) || !Finite(p.sy) || !Finite(p.sz))
                    {
                        problems.Add($"{label}, piece {j + 1}: non-finite position, rotation or size.");
                        boundsValid = false;
                        continue;
                    }
                    if (!ValidSize(p.sx) || !ValidSize(p.sy) || !ValidSize(p.sz))
                        problems.Add($"{label}, piece {j + 1}: size must be within {R26BuilderRules.MinSize} to {R26BuilderRules.MaxSize} m.");

                    Vector3 half = p.WorldHalfExtents();
                    min = Vector3.Min(min, p.Position - half);
                    max = Vector3.Max(max, p.Position + half);
                }
                if (!boundsValid) continue;
                if (Mathf.Abs(min.y) > .001f) problems.Add($"{label}: base is at Y = {min.y:F4} m (expected 0).");
                Vector3 centre = (min + max) * .5f;
                if (Mathf.Abs(centre.x) > .01f || Mathf.Abs(centre.z) > .01f)
                    problems.Add($"{label}: footprint centre is ({centre.x:F3}, {centre.z:F3}) m (expected 0, 0).");
            }
            return problems;
        }

        static bool Finite(float value) { return !float.IsNaN(value) && !float.IsInfinity(value); }
        static bool ValidSize(float value) { return value >= R26BuilderRules.MinSize && value <= R26BuilderRules.MaxSize; }

        sealed class Layout
        {
            public readonly List<R26BuilderPiece> Pieces = new List<R26BuilderPiece>();
            readonly int color, finish, accent;

            public Layout(int color, int finish)
            {
                this.color = Mathf.Clamp(color, 0, R26BuilderRules.PaletteCount - 1);
                this.finish = Mathf.Clamp(finish, 0, R26BuilderRules.FinishCount - 1);
                Color brush = R26BuilderRules.PaletteColor(this.color);
                // Light stone or charcoal keeps trim legible against both ends of the brush palette.
                accent = .213f * brush.r + .715f * brush.g + .072f * brush.b >= .5f ? 3 : 1;
            }

            // Bounds describe grid-aligned outer faces. An odd number of grid cells puts the centre half a cell in.
            public void Box(float x0, float y0, float z0, float x1, float y1, float z1, bool trim = false)
            {
                Shape(R26BuilderShape.Cube, x0, y0, z0, x1, y1, z1, trim);
            }

            public void Shape(R26BuilderShape shape, float x0, float y0, float z0, float x1, float y1, float z1,
                bool trim = false, int yaw = 0, R26BuilderFinish trimFinish = R26BuilderFinish.Metal)
            {
                Vector3 low = new Vector3(x0, y0, z0), high = new Vector3(x1, y1, z1);
                Vector3 size = high - low;
                if (yaw % 180 != 0) size = new Vector3(size.z, size.y, size.x);
                Add(shape, (low + high) * .5f, size, yaw == 0 ? Quaternion.identity : Quaternion.Euler(0, yaw, 0), trim, trimFinish);
            }

            public void Add(R26BuilderShape shape, Vector3 centre, Vector3 size, Quaternion rotation, bool trim,
                R26BuilderFinish trimFinish = R26BuilderFinish.Metal)
            {
                Pieces.Add(new R26BuilderPiece
                {
                    shape = (int)shape, color = trim ? accent : color, finish = trim ? (int)trimFinish : finish,
                    Position = centre, Size = size, Rotation = rotation, ghost = false,
                });
            }
        }

        static void StairFlight(Layout l, float halfWidth, float startZ, int steps)
        {
            for (int i = 0; i < steps; i++)
            {
                float z = startZ + i * .5f;
                l.Box(-halfWidth, 0, z, halfWidth, (i + 1) * .25f, z + .5f, i == 0 || i == steps - 1);
            }
        }

        static void RampWithRails(Layout l)
        {
            l.Shape(R26BuilderShape.Ramp, -1.5f, 0, -4, 1.5f, 2, 4);
            // A 15-degree rail follows the 1:4 grade closely. The posts sit outside the walkable surface.
            Quaternion tilt = Quaternion.Euler(-15, 0, 0);
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * 1.625f;
                for (int i = -1; i <= 1; i++)
                {
                    float z = i * 3;
                    l.Box(x - .125f, 0, z - .125f, x + .125f, 2 + i * .75f, z + .125f, true);
                }
                l.Add(R26BuilderShape.Cube, new Vector3(side * 1.75f, 2, 0), new Vector3(.25f, .25f, 7.75f), tilt, true);
            }
        }

        static void LowCover(Layout l)
        {
            l.Box(-2, 0, -.5f, 2, .25f, .5f);
            l.Box(-2, .25f, -.25f, 2, 1.25f, .25f);
            l.Box(-2.5f, 0, -.75f, -2, 1, .75f, true);
            l.Box(2, 0, -.75f, 2.5f, 1, .75f, true);
        }

        static void DoorwayWall(Layout l)
        {
            l.Box(-3, 0, -.25f, -1, 2.5f, .25f);
            l.Box(1, 0, -.25f, 3, 2.5f, .25f);
            l.Box(-1, 0, -.5f, -.75f, 2.5f, .5f, true);
            l.Box(.75f, 0, -.5f, 1, 2.5f, .5f, true);
            l.Box(-1, 2.5f, -.5f, 1, 2.75f, .5f, true);
            l.Box(-3, 2.5f, -.25f, -1, 2.75f, .25f);
            l.Box(1, 2.5f, -.25f, 3, 2.75f, .25f);
            l.Box(-3, 2.75f, -.25f, 3, 3.25f, .25f);
        }

        static void WindowWall(Layout l)
        {
            l.Box(-3, 0, -.25f, -1.25f, 2.5f, .25f);
            l.Box(1.25f, 0, -.25f, 3, 2.5f, .25f);
            l.Box(-1.25f, 0, -.25f, 1.25f, .75f, .25f);
            l.Box(-1.25f, .75f, -.5f, 1.25f, 1, .5f, true);
            l.Box(-1.25f, 2.25f, -.5f, 1.25f, 2.5f, .5f, true);
            l.Box(-3, 2.5f, -.25f, 3, 3, .25f);
        }

        static void CornerWall(Layout l)
        {
            l.Box(-2.5f, 0, -2.5f, -1.75f, 2.75f, -1.75f, true);
            l.Box(-1.75f, 0, -2.5f, 2.25f, 2.5f, -2);
            l.Box(-2.5f, 0, -1.75f, -2, 2.5f, 2.25f);
            l.Box(2.25f, 0, -2.5f, 2.5f, 2.25f, -1.75f, true);
            l.Box(-2.5f, 0, 2.25f, -1.75f, 2.25f, 2.5f, true);
        }

        static void Crate(Layout l, float x0, float z0, float x1, float z1, float bottom, float top)
        {
            l.Box(x0, bottom, z0, x1, bottom + .25f, z1, true);
            l.Box(x0 + .125f, bottom + .25f, z0 + .125f, x1 - .125f, top - .25f, z1 - .125f);
            l.Box(x0, top - .25f, z0, x1, top, z1, true);
        }

        static void CrateStack(Layout l)
        {
            Crate(l, -2.25f, -1.5f, .25f, 1.5f, 0, 1.25f);
            Crate(l, .25f, -.75f, 2.25f, 1.25f, 0, 1.5f);
            Crate(l, -2, -1, -.25f, 1.25f, 1.25f, 2.5f);
        }

        static void WalkwayBridge(Layout l)
        {
            l.Shape(R26BuilderShape.Ramp, -1.75f, 0, -6.5f, 1.75f, 1, -3);
            l.Shape(R26BuilderShape.Ramp, -1.75f, 0, 3, 1.75f, 1, 6.5f, yaw: 180);
            l.Box(-1.75f, .5f, -3, 1.75f, 1, 3);
            for (int side = -1; side <= 1; side += 2)
            {
                float z = side * 2;
                l.Box(-1.5f, 0, z - .5f, 1.5f, .5f, z + .5f, true);
                float x = side * 1.625f;
                for (int i = -1; i <= 1; i++)
                    l.Box(x - .125f, 1, i * 2.75f - .125f, x + .125f, 1.75f, i * 2.75f + .125f, true);
                l.Box(x - .125f, 1.75f, -3, x + .125f, 2, 3, true);
            }
        }

        static void Gateway(Layout l)
        {
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * 2.125f;
                l.Box(x - .625f, 0, -.75f, x + .625f, .25f, .75f, true);
                l.Box(x - .5f, .25f, -.5f, x + .5f, 2.5f, .5f);
                l.Box(x - .875f, 2.5f, -.75f, x + .875f, 2.75f, .75f, true);
            }
            l.Box(-3, 2.75f, -.75f, 3, 3.25f, .75f);
            l.Shape(R26BuilderShape.Pyramid, -3, 3.25f, -.75f, 3, 4, .75f, true);
        }

        static void FiringBunker(Layout l)
        {
            l.Box(-3.5f, 0, -2.5f, 3.5f, 1.25f, -2);
            l.Box(-3.5f, 1.75f, -2.5f, 3.5f, 2.75f, -2);
            l.Box(-3.5f, 1.25f, -2.5f, -2.75f, 1.75f, -2);
            l.Box(2.75f, 1.25f, -2.5f, 3.5f, 1.75f, -2);
            l.Box(-.25f, 1.25f, -2.5f, .25f, 1.75f, -2, true);

            l.Box(-3.5f, 0, -2, -3, 2.75f, 2);
            l.Box(3, 0, -2, 3.5f, 2.75f, 2);
            l.Box(-3.5f, 0, 2, -.75f, 2.75f, 2.5f);
            l.Box(.75f, 0, 2, 3.5f, 2.75f, 2.5f);
            l.Box(-.75f, 2.25f, 2, .75f, 2.75f, 2.5f, true);
            l.Box(-3.5f, 2.75f, -2.5f, 3.5f, 3.25f, 2.5f, true);
        }

        static void RampPlatform(Layout l)
        {
            l.Shape(R26BuilderShape.Ramp, -1.25f, 0, -5.75f, 1.25f, 2.5f, 1.75f);
            DeckOnPiers(l, 2.25f, 1.75f, 5.75f, 2.5f);
            DeckCover(l, 2.25f, 1.75f, 5.75f, 2.5f);
        }

        static void DeckOnPiers(Layout l, float halfWidth, float near, float far, float height)
        {
            l.Box(-halfWidth, height - .25f, near, halfWidth, height, far);
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * (halfWidth - .5f);
                l.Box(x - .25f, 0, near + .5f, x + .25f, height - .25f, near + 1, true);
                l.Box(x - .25f, 0, far - 1, x + .25f, height - .25f, far - .5f, true);
            }
        }

        static void DeckCover(Layout l, float halfWidth, float near, float far, float height)
        {
            l.Box(-halfWidth, height, near, -halfWidth + .25f, height + .75f, far, true);
            l.Box(halfWidth - .25f, height, near, halfWidth, height + .75f, far, true);
            l.Box(-halfWidth + .25f, height, far - .25f, halfWidth - .25f, height + .75f, far, true);
        }

        static void GableHouse(Layout l)
        {
            for (int side = -1; side <= 1; side += 2)
            {
                float z = side * 2.875f;
                l.Box(-2.75f, 0, z - .125f, -.75f, 3, z + .125f);
                l.Box(.75f, 0, z - .125f, 2.75f, 3, z + .125f);
                l.Box(-.75f, 2.5f, z - .125f, .75f, 3, z + .125f, true);
                float x = side * 2.625f;
                l.Box(x - .125f, 0, -2.75f, x + .125f, 3, -1);
                l.Box(x - .125f, 0, 1, x + .125f, 3, 2.75f);
                l.Box(x - .125f, 0, -1, x + .125f, .75f, 1);
                l.Box(x - .375f, .75f, -1, x + .375f, 1, 1, true);
                l.Box(x - .125f, 2.25f, -1, x + .125f, 3, 1);
            }
            l.Shape(R26BuilderShape.Roof, -3.25f, 3, -3.25f, 3.25f, 4.25f, 3.25f, true, yaw: 90);
        }

        static void Watchtower(Layout l)
        {
            StairFlight(l, 1, -6, 14);
            DeckOnPiers(l, 2, 1, 6, 3.5f);
            DeckCover(l, 2, 1, 6, 3.5f);
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * 1.625f;
                l.Box(x - .125f, 3.5f, 1.5f, x + .125f, 6, 1.75f);
                l.Box(x - .125f, 3.5f, 5.25f, x + .125f, 6, 5.5f);
            }
            l.Box(-2.25f, 6, 1, 2.25f, 6.25f, 6, true);
        }

        static void Colonnade(Layout l)
        {
            for (int i = -2; i <= 2; i++)
            {
                float x = i * 2;
                l.Box(x - .625f, 0, -.75f, x + .625f, .25f, .75f, true);
                l.Shape(R26BuilderShape.Cylinder, x - .375f, .25f, -.375f, x + .375f, 2.75f, .375f);
                l.Box(x - .625f, 2.75f, -.625f, x + .625f, 3, .625f, true);
            }
            l.Box(-4.75f, 3, -.5f, 4.75f, 3.5f, .5f);
        }

        static void ZigzagCover(Layout l)
        {
            l.Box(-4, 0, -2, -.75f, 1.25f, -1.5f);
            l.Box(-1.25f, 0, -1.5f, -.75f, 1.5f, -.25f, true);
            l.Box(-1.25f, 0, -.25f, 1.25f, 1.25f, .25f);
            l.Box(.75f, 0, .25f, 1.25f, 1.5f, 1.5f, true);
            l.Box(.75f, 0, 1.5f, 4, 1.25f, 2);
        }

        static void DomeShelter(Layout l)
        {
            for (int side = -1; side <= 1; side += 2)
                for (int end = -1; end <= 1; end += 2)
                {
                    float x = side * 1.5f, z = end * 1.5f;
                    l.Box(x - .5f, 0, z - .5f, x + .5f, .25f, z + .5f, true);
                    l.Shape(R26BuilderShape.Cylinder, x - .375f, .25f, z - .375f, x + .375f, 2.5f, z + .375f);
                    l.Box(x - .5f, 2.5f, z - .5f, x + .5f, 2.75f, z + .5f, true);
                }
            l.Shape(R26BuilderShape.Dome, -3, 2.75f, -3, 3, 4.25f, 3);
        }

        static void TerracedPyramid(Layout l)
        {
            for (int i = 0; i < 7; i++)
            {
                float half = 4 - i * .5f;
                l.Box(-half, i * .25f, -half, half, (i + 1) * .25f, half, i == 0 || i == 6);
            }
        }

        static void FieldFence(Layout l)
        {
            for (int i = -2; i <= 2; i++)
            {
                float x = i * 2;
                l.Box(x - .5f, 0, -.5f, x + .5f, .25f, .5f, true);
                l.Box(x - .25f, .25f, -.25f, x + .25f, 1.75f, .25f, true);
            }
            for (int i = -2; i < 2; i++)
            {
                float x = i * 2;
                l.Box(x + .25f, .5f, -.125f, x + 1.75f, .75f, .125f);
                l.Box(x + .25f, 1.25f, -.125f, x + 1.75f, 1.5f, .125f);
                l.Box(x + .875f, .75f, -.125f, x + 1.125f, 1.25f, .125f);
            }
        }

        static void PineTree(Layout l)
        {
            l.Shape(R26BuilderShape.Cylinder, -.375f, 0, -.375f, .375f, 3.5f, .375f, true, trimFinish: R26BuilderFinish.Matte);
            // The solid foliage tiers overlap to support the overhanging skirts.
            l.Shape(R26BuilderShape.Cone, -2.25f, 2.25f, -2.25f, 2.25f, 4.25f, 2.25f);
            l.Shape(R26BuilderShape.Cone, -1.75f, 3.25f, -1.75f, 1.75f, 5.25f, 1.75f);
            l.Shape(R26BuilderShape.Cone, -1.25f, 4.25f, -1.25f, 1.25f, 6, 1.25f);
        }

        static void BoulderCluster(Layout l)
        {
            l.Shape(R26BuilderShape.Dome, -2.75f, 0, -1.75f, .75f, 2.25f, 1.25f);
            l.Shape(R26BuilderShape.Sphere, -.5f, 0, -.75f, 2.75f, 1.5f, 1.75f);
            l.Shape(R26BuilderShape.Sphere, -.5f, 0, -1.75f, 1.5f, 1.25f, .25f, true, trimFinish: R26BuilderFinish.Matte);
            l.Shape(R26BuilderShape.Sphere, -2.5f, 0, .5f, -.75f, .75f, 1.75f);
        }
    }
}
#endif
