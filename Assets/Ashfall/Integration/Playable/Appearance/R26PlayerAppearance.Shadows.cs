#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.World;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        internal readonly struct PlayerShadowDraw
        {
            public readonly Mesh Mesh;
            public readonly Matrix4x4 Matrix;
            public readonly Bounds WorldBounds;
            public PlayerShadowDraw(Mesh mesh, Matrix4x4 matrix, Bounds worldBounds)
            {
                Mesh = mesh;
                Matrix = matrix;
                WorldBounds = worldBounds;
            }
        }

        const int ShadowWideSides = 12, ShadowWideRings = 3; // 1.0.4: rounder silhouettes
        const int ShadowWideVerts = ShadowWideSides * ShadowWideRings + 2; // 26
        const int ShadowLimbSides = 8, ShadowLimbRings = 2;
        const int ShadowLimbVerts = ShadowLimbSides * ShadowLimbRings + 2; // 14
        const int ShadowLimbCount = 13; // Twelve limb segments and the neck.
        const int ShadowTotalVerts = ShadowWideVerts * 2 + ShadowLimbVerts * ShadowLimbCount;

        static readonly Vector2[] ShadowRing8 = BuildShadowRing(ShadowWideSides);
        static readonly Vector2[] ShadowRing6 = BuildShadowRing(ShadowLimbSides);
        static readonly int[] ShadowProxyIndices = BuildShadowProxyIndices();
        static readonly List<R23PlayerAppearance> ActiveShadowOwners = new List<R23PlayerAppearance>(16);
        static Material sharedShadowProxyMaterial;
        static bool shadowProxyShaderMissing;

        GameObject shadowProxyNode;
        Mesh shadowProxyMesh;
        MeshRenderer shadowProxyRenderer;
        Vector3[] shadowProxyVertices;
        Vector3[] shadowProxyNormals;
        Renderer shadowGhostProbe;
        bool shadowProxyRegistered;

        readonly Vector3[] shadowArmShoulder = new Vector3[2];
        readonly Vector3[] shadowArmElbow = new Vector3[2];
        readonly Vector3[] shadowArmWrist = new Vector3[2];
        readonly Vector3[] shadowArmHandTip = new Vector3[2];
        bool shadowArmsMoved;   // since the shadow was last drawn
        readonly Vector3[] shadowLegHip = new Vector3[2];
        readonly Vector3[] shadowLegKnee = new Vector3[2];
        readonly Vector3[] shadowLegFoot = new Vector3[2];
        readonly Vector3[] shadowLegBootForward = new Vector3[2];

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetShadowProxies()
        {
            ActiveShadowOwners.Clear();
            if (sharedShadowProxyMaterial != null) Destroy(sharedShadowProxyMaterial);
            sharedShadowProxyMaterial = null;
            shadowProxyShaderMissing = false;
        }

        internal static Material SharedPlayerShadowMaterial
        {
            get
            {
                if (sharedShadowProxyMaterial != null) return sharedShadowProxyMaterial;
                if (shadowProxyShaderMissing) return null;
                var shader = Resources.Load<Shader>("R26PlayerShadowProxy");
                if (shader == null || !shader.isSupported)
                {
                    shadowProxyShaderMissing = true;
                    return null;
                }
                sharedShadowProxyMaterial = new Material(shader)
                {
                    name = "R26 player shadow proxy",
                    hideFlags = HideFlags.DontSave
                };
                return sharedShadowProxyMaterial;
            }
        }

        internal static void CollectActiveShadowCasters(List<PlayerShadowDraw> target)
        {
            target.Clear();
            for (int i = ActiveShadowOwners.Count - 1; i >= 0; i--)
            {
                var owner = ActiveShadowOwners[i];
                if (owner == null)
                {
                    ActiveShadowOwners.RemoveAt(i);
                    continue;
                }
                if (!owner.isActiveAndEnabled || owner.shadowProxyRenderer == null || !owner.shadowProxyRenderer.enabled || owner.shadowProxyMesh == null)
                    continue;
                if (owner.shadowProxyRenderer.shadowCastingMode == ShadowCastingMode.Off) continue;
                var t = owner.shadowProxyNode.transform;
                target.Add(new PlayerShadowDraw(owner.shadowProxyMesh, t.localToWorldMatrix, owner.shadowProxyRenderer.bounds));
            }
        }

        void ConfigureBodyShadowCasting()
        {
            shadowGhostProbe = null;
            if (PreviewMode || current == null || current.Root == null) return;
            // Replace expensive per-part full-body shadow casting (14-16 renderers, 6k-62k tris per player)
            // with one 408-triangle articulated caster per player.
            foreach (var r in current.Root.GetComponentsInChildren<Renderer>(true))
                if (r != null) r.shadowCastingMode = ShadowCastingMode.Off;
            if (current.Parts.TryGetValue("Jacket", out var jacket) && jacket != null)
            {
                var filter = jacket.GetComponent<MeshFilter>();
                shadowGhostProbe = filter != null ? WornRenderer(filter) : jacket.GetComponentInChildren<Renderer>(true);
            }
        }

        bool EnsurePlayerShadowProxy()
        {
            if (shadowProxyRenderer != null) return true;
            var mat = SharedPlayerShadowMaterial;
            if (mat == null) return false;

            shadowProxyVertices = new Vector3[ShadowTotalVerts];
            shadowProxyNormals = new Vector3[ShadowTotalVerts];
            shadowProxyMesh = new Mesh { name = "R26 player shadow proxy" };
            shadowProxyMesh.MarkDynamic();
            shadowProxyMesh.SetVertices(shadowProxyVertices);
            shadowProxyMesh.SetNormals(shadowProxyNormals);
            shadowProxyMesh.SetIndices(ShadowProxyIndices, MeshTopology.Triangles, 0, false);

            shadowProxyNode = new GameObject("R26 player shadow proxy");
            shadowProxyNode.layer = 0; // Layer 0 is in Rig.Head and sun culling masks; ShadowsOnly never renders visibly.
            shadowProxyNode.transform.SetParent(transform, false);
            shadowProxyNode.AddComponent<MeshFilter>().sharedMesh = shadowProxyMesh;
            shadowProxyRenderer = shadowProxyNode.AddComponent<MeshRenderer>();
            shadowProxyRenderer.sharedMaterial = mat;
            shadowProxyRenderer.shadowCastingMode = ShadowCastingMode.ShadowsOnly;
            shadowProxyRenderer.receiveShadows = false;
            shadowProxyRenderer.lightProbeUsage = LightProbeUsage.Off;
            shadowProxyRenderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            shadowProxyRenderer.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
            shadowProxyRenderer.enabled = false;
            return true;
        }

        void PresentPlayerShadow(BodyFrame frame)
        {
            if (PreviewMode || current == null || !tracked || !isActiveAndEnabled)
            {
                HidePlayerShadow();
                return;
            }
            if (!R26MapVisualSettings.ShadowsEnabled(R26MapVisualSettings.ShadowAmount))
            {
                HidePlayerShadow();
                return;
            }
            if (shadowGhostProbe != null && shadowGhostProbe.sharedMaterial != null &&
                shadowGhostProbe.sharedMaterial.renderQueue >= (int)RenderQueue.Transparent)
            {
                HidePlayerShadow();
                return;
            }
            if (!EnsurePlayerShadowProxy()) return;
            if (shadowProxyRenderer.shadowCastingMode == ShadowCastingMode.Off)
            {
                HidePlayerShadow();
                return;
            }

            Vector3 origin = frame.Hip;
            shadowProxyNode.transform.SetPositionAndRotation(origin, Quaternion.identity);

            int cursor = 0;
            // 1. Sculpted torso (pelvis -> waist -> broad shoulders), aligned to body frame.
            WriteTorso(cursor, frame, origin);
            cursor += ShadowWideVerts;

            // 2. Head from the posed AvatarHead and kit bounds.
            Vector3 neck = WriteHead(cursor, frame, origin);
            cursor += ShadowWideVerts;

            // 3. Arms + hands (6 segments) and legs + boots (6 segments).
            for (int i = 0; i < 2; i++)
            {
                Vector3 s = shadowArmShoulder[i] - origin;
                Vector3 e = shadowArmElbow[i] - origin;
                Vector3 w = shadowArmWrist[i] - origin;
                Vector3 h = shadowArmHandTip[i] - origin;
                WriteLimb(cursor, s, e, 0.068f, 0.054f, 0.025f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, e, w, 0.052f, 0.042f, 0.020f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, w, h, 0.044f, 0.036f, 0.015f); cursor += ShadowLimbVerts;

                Vector3 hip = shadowLegHip[i] - origin;
                Vector3 knee = shadowLegKnee[i] - origin;
                Vector3 foot = shadowLegFoot[i] - origin;
                Vector3 bootFwd = shadowLegBootForward[i];
                if (bootFwd.sqrMagnitude < 1e-4f) bootFwd = frame.Front; else bootFwd.Normalize();
                Vector3 heel = foot - bootFwd * 0.055f - Vector3.up * 0.025f;
                Vector3 toe = foot + bootFwd * 0.155f - Vector3.up * 0.025f;
                WriteLimb(cursor, hip, knee, 0.084f, 0.064f, 0.035f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, knee, foot, 0.060f, 0.046f, 0.025f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, heel, toe, 0.052f, 0.042f, 0.015f); cursor += ShadowLimbVerts;
            }
            WriteLimb(cursor, frame.Shoulder - origin, neck, 0.066f, 0.060f, 0.02f);

            shadowProxyMesh.SetVertices(shadowProxyVertices);
            shadowProxyMesh.SetNormals(shadowProxyNormals);
            shadowProxyMesh.RecalculateBounds();
            shadowProxyRenderer.enabled = true; shadowArmsMoved = false;
            if (!shadowProxyRegistered)
            {
                ActiveShadowOwners.Add(this);
                shadowProxyRegistered = true;
            }
        }

        void RefreshPlayerShadowArms()
        {
            if (!shadowArmsMoved || shadowProxyRenderer == null || !shadowProxyRenderer.enabled || shadowProxyVertices == null) return; shadowArmsMoved = false;
            Vector3 origin = shadowProxyNode.transform.position;
            int cursor = ShadowWideVerts * 2;
            for (int i = 0; i < 2; i++)
            {
                Vector3 s = shadowArmShoulder[i] - origin;
                Vector3 e = shadowArmElbow[i] - origin;
                Vector3 w = shadowArmWrist[i] - origin;
                Vector3 h = shadowArmHandTip[i] - origin;
                WriteLimb(cursor, s, e, 0.068f, 0.054f, 0.025f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, e, w, 0.052f, 0.042f, 0.020f); cursor += ShadowLimbVerts;
                WriteLimb(cursor, w, h, 0.044f, 0.036f, 0.015f); cursor += ShadowLimbVerts;
                cursor += ShadowLimbVerts * 3; // skip legs
            }
            shadowProxyMesh.SetVertices(shadowProxyVertices);
            shadowProxyMesh.SetNormals(shadowProxyNormals);
            shadowProxyMesh.RecalculateBounds();
        }

        void WriteTorso(int start, BodyFrame frame, Vector3 origin)
        {
            Vector3 hip = frame.Hip - origin;
            Vector3 shoulder = frame.Shoulder - origin;
            Vector3 up = shoulder - hip;
            float len = up.magnitude;
            Vector3 axis = len > 1e-4f ? up / len : frame.Up;
            Vector3 tx = Vector3.ProjectOnPlane(frame.Right, axis);
            tx = tx.sqrMagnitude > 1e-4f ? tx.normalized : Perp(axis);
            Vector3 tz = Vector3.Cross(tx, axis).normalized;

            Vector3 c0 = hip - axis * 0.03f;
            Vector3 c1 = Vector3.Lerp(hip, shoulder, 0.42f);
            Vector3 c2 = shoulder - axis * 0.02f;
            WriteRing8(start, 0, c0, tx, tz, 0.165f, 0.110f);
            WriteRing8(start, 1, c1, tx, tz, 0.148f, 0.100f);
            WriteRing8(start, 2, c2, tx, tz, 0.215f, 0.118f);
            int bot = start + ShadowWideVerts - 2;
            shadowProxyVertices[bot] = hip - axis * 0.09f;
            shadowProxyNormals[bot] = -axis;
            shadowProxyVertices[bot + 1] = shoulder + axis * 0.055f;
            shadowProxyNormals[bot + 1] = axis;
        }

        Vector3 WriteHead(int start, BodyFrame frame, Vector3 origin)
        {
            Vector3 headCenter, headUp, headRight;
            float rx = 0.098f, ry = 0.125f, rz = 0.110f;
            if (jointHead != null && joints != null)
            {
                Bounds hb = joints.HeadBounds;
                headCenter = jointHead.TransformPoint(hb.center) - origin;
                headUp = jointHead.up;
                headRight = jointHead.right;
                rx = Mathf.Clamp(hb.extents.x * 0.86f, 0.085f, 0.16f);
                ry = Mathf.Clamp(hb.extents.y * 0.88f, 0.105f, 0.19f);
                rz = Mathf.Clamp(hb.extents.z * 0.86f, 0.090f, 0.17f);
            }
            else
            {
                headCenter = frame.Eye - origin + frame.Up * 0.02f;
                headUp = frame.Up;
                headRight = frame.Right;
            }
            Vector3 axis = headUp.sqrMagnitude > 1e-4f ? headUp.normalized : Vector3.up;
            Vector3 tx = Vector3.ProjectOnPlane(headRight, axis);
            tx = tx.sqrMagnitude > 1e-4f ? tx.normalized : Perp(axis);
            Vector3 tz = Vector3.Cross(tx, axis).normalized;

            WriteRing8(start, 0, headCenter - axis * (ry * 0.68f), tx, tz, rx * 0.62f, rz * 0.62f);
            WriteRing8(start, 1, headCenter + axis * (ry * 0.05f), tx, tz, rx, rz);
            WriteRing8(start, 2, headCenter + axis * (ry * 0.68f), tx, tz, rx * 0.72f, rz * 0.72f);
            int bot = start + ShadowWideVerts - 2;
            shadowProxyVertices[bot] = headCenter - axis * (ry * 1.12f);
            shadowProxyNormals[bot] = -axis;
            shadowProxyVertices[bot + 1] = headCenter + axis * ry;
            shadowProxyNormals[bot + 1] = axis;
            return headCenter - axis * (ry * 0.68f);
        }

        void WriteRing8(int start, int ring, Vector3 center, Vector3 tx, Vector3 tz, float rx, float rz)
        {
            int offset = start + ring * ShadowWideSides;
            for (int i = 0; i < ShadowWideSides; i++)
            {
                Vector2 s = ShadowRing8[i];
                Vector3 dir = tx * (s.x * rx) + tz * (s.y * rz);
                shadowProxyVertices[offset + i] = center + dir;
                shadowProxyNormals[offset + i] = (tx * (s.x / rx) + tz * (s.y / rz)).normalized;
            }
        }

        void WriteLimb(int start, Vector3 a, Vector3 b, float ra, float rb, float capPad)
        {
            Vector3 delta = b - a;
            float len = delta.magnitude;
            Vector3 axis = len > 1e-4f ? delta / len : Vector3.down;
            Vector3 tx = Perp(axis);
            Vector3 tz = Vector3.Cross(tx, axis);
            int ring1 = start + ShadowLimbSides;
            for (int i = 0; i < ShadowLimbSides; i++)
            {
                Vector2 s = ShadowRing6[i];
                Vector3 unit = tx * s.x + tz * s.y;
                shadowProxyVertices[start + i] = a + unit * ra;
                shadowProxyNormals[start + i] = unit;
                shadowProxyVertices[ring1 + i] = b + unit * rb;
                shadowProxyNormals[ring1 + i] = unit;
            }
            int bot = start + ShadowLimbVerts - 2;
            shadowProxyVertices[bot] = a - axis * (ra * 0.75f + capPad);
            shadowProxyNormals[bot] = -axis;
            shadowProxyVertices[bot + 1] = b + axis * (rb * 0.75f + capPad);
            shadowProxyNormals[bot + 1] = axis;
        }

        static Vector3 Perp(Vector3 axis)
        {
            return Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.forward).normalized;
        }

        void HidePlayerShadow()
        {
            if (shadowProxyRenderer != null) shadowProxyRenderer.enabled = false;
            if (shadowProxyRegistered)
            {
                ActiveShadowOwners.Remove(this);
                shadowProxyRegistered = false;
            }
        }

        void DisposePlayerShadow()
        {
            HidePlayerShadow();
            if (shadowProxyMesh != null) Destroy(shadowProxyMesh);
            if (shadowProxyNode != null) Destroy(shadowProxyNode);
            shadowProxyMesh = null;
            shadowProxyNode = null;
            shadowProxyRenderer = null;
            shadowGhostProbe = null;
        }

        static Vector2[] BuildShadowRing(int sides)
        {
            var ring = new Vector2[sides];
            for (int i = 0; i < sides; i++)
            {
                float angle = 2f * Mathf.PI * i / sides;
                ring[i] = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
            }
            return ring;
        }

        static void AppendTubeIndices(List<int> indices, int start, int sides, int rings)
        {
            int bottom = start + sides * rings;
            int top = bottom + 1;
            int lastRing = start + sides * (rings - 1);
            for (int i = 0; i < sides; i++)
            {
                int next = (i + 1) % sides;
                // Outward-facing CW winding for Unity left-handed coordinates (Cull Back).
                indices.Add(bottom); indices.Add(start + i); indices.Add(start + next);
                for (int r = 0; r < rings - 1; r++)
                {
                    int low = start + r * sides;
                    int high = low + sides;
                    indices.Add(low + i); indices.Add(high + i); indices.Add(low + next);
                    indices.Add(high + i); indices.Add(high + next); indices.Add(low + next);
                }
                indices.Add(top); indices.Add(lastRing + next); indices.Add(lastRing + i);
            }
        }

        static int[] BuildShadowProxyIndices()
        {
            var indices = new List<int>(1200);
            int cursor = 0;
            // Torso & head (8 sides, 3 rings)
            AppendTubeIndices(indices, cursor, ShadowWideSides, ShadowWideRings); cursor += ShadowWideVerts;
            AppendTubeIndices(indices, cursor, ShadowWideSides, ShadowWideRings); cursor += ShadowWideVerts;
            // Limb and neck segments (6 sides, 2 rings).
            for (int i = 0; i < ShadowLimbCount; i++)
            {
                AppendTubeIndices(indices, cursor, ShadowLimbSides, ShadowLimbRings);
                cursor += ShadowLimbVerts;
            }
            return indices.ToArray();
        }
    }
}
#endif
