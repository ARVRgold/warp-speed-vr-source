#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // The visual offer and its grab target follow the selected mesh, including changes
    // between finishes while the magazine is out. Bounds stay available on hidden parts.
    internal sealed class R24MagazineClearance
    {
        readonly Transform model, loose;
        readonly MeshFilter[] receiver, magazine;

        Mesh measuredMagazine;
        Vector3 downwardAxis = Vector3.down;

        public R24MagazineClearance(Transform model, Transform loose)
        {
            this.model = model;
            this.loose = loose;
            var body = new List<MeshFilter>();
            foreach (var part in model.GetComponentsInChildren<MeshFilter>(true))
                if (part.name.StartsWith("Body/", System.StringComparison.Ordinal)) body.Add(part);
            receiver = body.ToArray();
            magazine = loose.GetComponentsInChildren<MeshFilter>(true);
        }

        public static Vector3 Seat(MeshFilter seated, Vector3 fallback)
        {
            var mesh = seated == null ? null : seated.sharedMesh;
            return mesh == null || mesh.vertexCount == 0 ? fallback : seated.transform.TransformPoint(mesh.bounds.center);
        }

        public Vector3 Offer(Vector3 seat, Vector3 originalTravel, bool topFeed)
        {
            // A top-fed magazine approaches from behind and above. For an underside
            // magazine, keep its center in the same receiver plane throughout insertion.
            var axis = topFeed ? model.up : -model.up;
            float gap = .035f;
            float edge = float.NegativeInfinity, near = float.PositiveInfinity;
            foreach (var part in receiver)
                Project(part, axis, seat, ref edge, true);
            var looseAxis = loose.rotation * (Quaternion.Inverse(model.rotation) * axis);
            foreach (var part in magazine)
                Project(part, looseAxis, loose.position, ref near, false);
            float distance = Mathf.Max(Vector3.Dot(originalTravel, axis), edge - near + gap);
            if (!topFeed)
            {
                // Preserve the line of an angled well as well as the magazine's rotation.
                // Divide by the vertical component so the separation still clears the entire body.
                Vector3 travel = DownwardAxis();
                return seat + model.TransformDirection(travel) * (Mathf.Max(.12f, distance) / -travel.y);
            }
            return seat + model.forward * Mathf.Min(0, Vector3.Dot(originalTravel, model.forward)) + axis * distance;
        }

        Vector3 DownwardAxis()
        {
            var part = magazine.Length == 0 ? null : magazine[0];
            var mesh = part == null ? null : part.sharedMesh;
            if (mesh == measuredMagazine) return downwardAxis;
            measuredMagazine = mesh;
            downwardAxis = Vector3.down;
            if (mesh == null || !mesh.isReadable || mesh.vertexCount < 3) return downwardAxis;
            var bounds = mesh.bounds;
            if (bounds.size.y < .035f) return downwardAxis;
            var vertices = mesh.vertices;
            var indices = mesh.triangles;
            float lower = bounds.min.y + .56f * bounds.size.y;
            float upper = bounds.min.y + .83f * bounds.size.y;
            if (!TrySliceCenter(vertices, indices, lower, out var low) ||
                !TrySliceCenter(vertices, indices, upper, out var high)) return downwardAxis;
            // Sample the straight feed section above a curved magazine's base.
            Vector3 delta = low - high;
            float slope = Mathf.Max(.0001f, -delta.y);
            downwardAxis = new Vector3(Mathf.Clamp(delta.x / slope, -.45f, .45f), -1,
                Mathf.Clamp(delta.z / slope, -.72f, .72f)).normalized;
            return downwardAxis;
        }

        static bool TrySliceCenter(Vector3[] vertices, int[] indices, float height, out Vector3 center)
        {
            Vector3 min = Vector3.positiveInfinity, max = Vector3.negativeInfinity;
            for (int i = 0; i < indices.Length; i += 3)
            {
                for (int edge = 0; edge < 3; edge++)
                {
                    var a = vertices[indices[i + edge]];
                    var b = vertices[indices[i + (edge + 1) % 3]];
                    if ((a.y < height) == (b.y < height)) continue;
                    var p = Vector3.LerpUnclamped(a, b, (height - a.y) / (b.y - a.y));
                    min = Vector3.Min(min, p);
                    max = Vector3.Max(max, p);
                }
            }
            center = (min + max) * .5f;
            return !float.IsInfinity(min.y);
        }

        static void Project(MeshFilter part, Vector3 axis, Vector3 origin, ref float limit, bool farthest)
        {
            var mesh = part.sharedMesh;
            if (mesh == null || mesh.vertexCount == 0) return;
            var bounds = mesh.bounds;
            var m = part.transform.localToWorldMatrix;
            float center = Vector3.Dot(m.MultiplyPoint3x4(bounds.center) - origin, axis);
            var e = bounds.extents;
            float radius = Mathf.Abs(Vector3.Dot(m.MultiplyVector(Vector3.right), axis)) * e.x
                         + Mathf.Abs(Vector3.Dot(m.MultiplyVector(Vector3.up), axis)) * e.y
                         + Mathf.Abs(Vector3.Dot(m.MultiplyVector(Vector3.forward), axis)) * e.z;
            limit = farthest ? Mathf.Max(limit, center + radius) : Mathf.Min(limit, center - radius);
        }
    }
}
#endif
