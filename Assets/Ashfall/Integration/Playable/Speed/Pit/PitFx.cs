#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal enum PitBit : byte { Puff, Star, Spark, Ring, Band, Disc, Drop, Confetti, Note, Feather, Bolt, Swirl, Heart, Fluff, Streak, Chevron }

    /// <summary>Everything that flies, splashes and flashes, and every warning on the floor: printed cartoon bits in one mesh and one draw call.</summary>
    internal sealed class PitFx
    {
        const int Most = 1100;
        struct Bit { public Vector3 P, V; public float Age, Life, From, To, Turn, Spin, Fall, Drag, Floor; public Color32 Ink; public PitBit Cell; public byte Mode; } // mode 0 faces you, 1 lies flat, 2 stretched along its way, 3 a line from P to V
        internal sealed class Mark { public Vector3 At; public float Radius, Age, Life, Yaw, Length; public Color Ink; public bool Done; public int Shape; } // shape 0 circle, 1 lane, 2 ring only
        [StructLayout(LayoutKind.Sequential)] struct Corner { public Vector3 P; public Color32 C; public Vector2 U; }
        readonly Bit[] bits = new Bit[Most]; int used; readonly List<Mark> marks = new List<Mark>(); readonly Corner[] corners = new Corner[(Most + 260) * 4]; readonly Mesh mesh; readonly GameObject body; internal readonly Material Material;
        readonly System.Random random = new System.Random(7); int quads;
        internal int Used { get { return used; } }
        internal float R(float a, float b) { return a + (b - a) * (float)random.NextDouble(); }
        internal Vector3 Sphere() { float z = R(-1, 1), a = R(0, 6.2831853f), r = Mathf.Sqrt(1 - z * z); return new Vector3(r * Mathf.Cos(a), z, r * Mathf.Sin(a)); }

        internal PitFx(Transform parent, Texture2D atlas)
        {
            body = new GameObject("Pit bits"); body.transform.SetParent(parent, false); body.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); mesh = new Mesh { name = "pit bits" }; mesh.MarkDynamic();
            mesh.SetVertexBufferParams(corners.Length, new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2));
            int n = corners.Length / 4; var index = new ushort[n * 6]; for (int i = 0; i < n; i++) { int v = i * 4, t = i * 6; index[t] = (ushort)v; index[t + 1] = (ushort)(v + 1); index[t + 2] = (ushort)(v + 2); index[t + 3] = (ushort)v; index[t + 4] = (ushort)(v + 2); index[t + 5] = (ushort)(v + 3); }
            mesh.SetIndexBufferParams(index.Length, IndexFormat.UInt16); mesh.SetIndexBufferData(index, 0, 0, index.Length); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 4000f);
            Material = new Material(Resources.Load<Shader>("PitFx")); Material.SetTexture("_Atlas", atlas); body.AddComponent<MeshFilter>().sharedMesh = mesh; var r = body.AddComponent<MeshRenderer>(); r.sharedMaterial = Material; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off;
        }

        void Add(Bit b) { if (used >= Most) { int old = random.Next(Most); bits[old] = b; return; } bits[used++] = b; }

        // ---- words of this language
        internal void Burst(PitBit cell, Vector3 at, int count, float speed, float size, float life, Color ink, float fall = 6f, Vector3 way = default(Vector3), float spread = 1f, float grow = 1f)
        {
            for (int i = 0; i < count; i++) Add(new Bit { Cell = cell, P = at + Sphere() * size * .4f, V = way + Sphere() * speed * R(.35f, 1f) * spread, Life = life * R(.6f, 1.15f), From = size * R(.7f, 1.2f), To = size * grow * R(.7f, 1.2f), Turn = R(0, 6.28f), Spin = R(-7, 7), Fall = fall, Drag = 1.6f, Ink = ink, Floor = float.NegativeInfinity });
        }
        internal void Pop(PitBit cell, Vector3 at, float from, float to, float life, Color ink) { Add(new Bit { Cell = cell, P = at, Life = life, From = from, To = to, Turn = R(0, 6.28f), Ink = ink }); }
        internal void Flat(PitBit cell, Vector3 at, float from, float to, float life, Color ink) { Add(new Bit { Cell = cell, P = at + Vector3.up * .03f, Life = life, From = from, To = to, Turn = R(0, 6.28f), Ink = ink, Mode = 1 }); }
        internal void Line(Vector3 a, Vector3 b, float width, float life, Color ink, PitBit cell = PitBit.Streak) { Add(new Bit { Cell = cell, P = a, V = b, Life = life, From = width, To = width * .3f, Ink = ink, Mode = 3 }); }
        /// <summary>A cord, drawn for this picture only (from Extra): no ghosts behind it.</summary>
        internal void Cord(Vector3 a, Vector3 b, float width, Color32 ink, Vector3 eye) { var side = Vector3.Cross(b - a, eye - a).normalized * width; Quad(a - side, b - side, b + side, a + side, PitBit.Streak, ink); }
        internal void Sparks(Vector3 at, Vector3 normal, int count, Color ink, float speed = 6f) { for (int i = 0; i < count; i++) Add(new Bit { Cell = PitBit.Spark, P = at, V = (normal + Sphere() * .8f) * speed * R(.4f, 1f), Life = R(.15f, .4f), From = R(.05f, .1f), To = .02f, Fall = 9f, Ink = ink, Mode = 2, Floor = float.NegativeInfinity }); }
        /// <summary>The comic star of a blow that landed.</summary>
        internal void Hit(Vector3 at, float size, Color ink) { Pop(PitBit.Star, at, size * .45f, size, .16f, ink); Pop(PitBit.Star, at, size * .25f, size * .62f, .2f, Color.white); }
        /// <summary>The glint before a blow. Yellow: you can stop it. Red: get out of the way.</summary>
        internal void Glint(Vector3 at, bool stoppable, float size = .5f) { var c = stoppable ? new Color(1f, .92f, .25f) : new Color(1f, .16f, .2f); Pop(PitBit.Star, at, size * 1.5f, size * .1f, .34f, c); Pop(PitBit.Star, at, size * .7f, 0f, .4f, Color.white); }
        internal void Dust(Vector3 at, float size, Color ink) { for (int i = 0; i < 7; i++) { float a = i * .9f; Add(new Bit { Cell = PitBit.Puff, P = at + Vector3.up * .08f, V = new Vector3(Mathf.Sin(a), .25f, Mathf.Cos(a)) * size * 3f, Life = R(.35f, .6f), From = size * .35f, To = size * .75f, Turn = R(0, 6), Spin = R(-2, 2), Drag = 4f, Fall = -.4f, Ink = ink, Floor = float.NegativeInfinity }); } }
        internal void Confetti(Vector3 at, int count, float speed) { for (int i = 0; i < count; i++) Add(new Bit { Cell = PitBit.Confetti, P = at, V = (Vector3.up * .9f + Sphere()) * speed * R(.4f, 1f), Life = R(1.2f, 2.6f), From = .07f, To = .07f, Turn = R(0, 6), Spin = R(-12, 12), Drag = 1.9f, Fall = 2.6f, Ink = Color.HSVToRGB(R(0, 1), .75f, 1f), Floor = float.NegativeInfinity }); }

        /// <summary>A warning on the floor: the circle fills until the blow lands.</summary>
        internal Mark Warn(Vector3 at, float radius, float seconds, Color ink) { var m = new Mark { At = at, Radius = radius, Life = seconds, Ink = ink }; marks.Add(m); return m; }
        internal Mark Lane(Vector3 at, float yaw, float width, float length, float seconds, Color ink) { var m = new Mark { At = at, Radius = width * .5f, Length = length, Yaw = yaw, Life = seconds, Ink = ink, Shape = 1 }; marks.Add(m); return m; }
        /// <summary>Puddles, rings, ink on the visor: drawn with the bits, every frame.</summary>
        internal void Forget() { used = 0; marks.Clear(); } internal System.Action<PitFx> Extra; internal void Clear() { used = 0; marks.Clear(); Upload(); }

        internal void Step(float dt, Vector3 eye, Quaternion look)
        {
            quads = 0; Vector3 right = look * Vector3.right, up = look * Vector3.up;
            for (int i = marks.Count - 1; i >= 0; i--)
            {
                var m = marks[i]; m.Age += dt; if (m.Done || m.Age >= m.Life) { marks.RemoveAt(i); continue; }
                float t = m.Age / m.Life; var ink = m.Ink; ink.a = .85f; var fill = m.Ink; fill.a = .34f + .2f * t; var at = m.At + Vector3.up * .035f;
                if (m.Shape == 1)
                {
                    var q = Quaternion.Euler(0, m.Yaw, 0); Vector3 f = q * Vector3.forward, s = q * Vector3.right * m.Radius; int n = Mathf.Clamp(Mathf.CeilToInt(m.Length / (m.Radius * 2f)), 1, 14); float step = m.Length / n;
                    for (int k = 0; k < n; k++) { var c = at + f * (step * (k + .5f)); float lit = Mathf.Clamp01(1.4f - Mathf.Abs(t * n * 1.25f - k)); var chevron = ink; chevron.a = .25f + .6f * lit; Quad(c - s - f * step * .5f, c - s + f * step * .5f, c + s + f * step * .5f, c + s - f * step * .5f, PitBit.Chevron, chevron); }
                }
                else { Vector3 x = Vector3.right * m.Radius, z = Vector3.forward * m.Radius; Quad(at - x - z, at - x + z, at + x + z, at + x - z, PitBit.Ring, ink); float r = m.Shape == 2 ? 0f : Mathf.Lerp(.08f, 1f, t); if (r > 0f) { x *= r; z *= r; Quad(at - x - z, at - x + z, at + x + z, at + x - z, PitBit.Disc, fill); } }
            }
            for (int i = 0; i < used; i++)
            {
                var b = bits[i]; b.Age += dt; if (b.Age >= b.Life) { bits[i--] = bits[--used]; continue; }
                if (b.Mode != 3) { b.V.y -= b.Fall * dt; b.V *= Mathf.Exp(-b.Drag * dt); b.P += b.V * dt; b.Turn += b.Spin * dt; }
                bits[i] = b; float t = b.Age / b.Life, size = Mathf.Lerp(b.From, b.To, 1f - (1f - t) * (1f - t)) * .5f; Color32 ink = b.Ink; ink.a = (byte)(ink.a * (t < .7f ? 1f : (1f - t) / .3f)); if (size < .002f) continue;
                if (b.Mode == 0) { float far = (b.P - eye).magnitude; size = Mathf.Min(size, far * .4f); /* a cloud or a flash never fills the view, and right in front of the eyes it is thin air */ if (far < 1.3f && b.To > .15f) ink.a = (byte)(ink.a * Mathf.Clamp01((far - .3f) / 1f)); float c = Mathf.Cos(b.Turn) * size, s = Mathf.Sin(b.Turn) * size; Vector3 x = right * c + up * s, y = up * c - right * s; Quad(b.P - x - y, b.P - x + y, b.P + x + y, b.P + x - y, b.Cell, ink); }
                else if (b.Mode == 1) { float c = Mathf.Cos(b.Turn) * size, s = Mathf.Sin(b.Turn) * size; Vector3 x = new Vector3(c, 0, s), y = new Vector3(-s, 0, c); Quad(b.P - x - y, b.P - x + y, b.P + x + y, b.P + x - y, b.Cell, ink); }
                else
                {
                    Vector3 a = b.P, e = b.Mode == 3 ? b.V : b.P - b.V * .05f, along = e - a, side = Vector3.Cross(along, eye - a).normalized; if (side.sqrMagnitude < .5f) continue; Vector3 near = side * Mathf.Min(size, (a - eye).magnitude * .045f), away = side * Mathf.Min(size, (e - eye).magnitude * .045f); /* a trail that starts in your hand is a thread there, not a road */ Quad(a - near, e - away, e + away, a + near, b.Cell, ink);
                }
            }
            Extra?.Invoke(this); Upload();
        }
        /// <summary>A plain filled patch with straight edges (the middle of the disc): lit tiles.</summary>
        internal void Fill(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color32 ink)
        {
            int v = quads * 4; if (v + 4 > corners.Length) return; quads++; int k = (int)PitBit.Disc; var mid = new Vector2((k & 3) * .25f + .125f, 1f - ((k >> 2) + 1) * .25f + .125f);
            corners[v] = new Corner { P = a, C = ink, U = mid }; corners[v + 1] = new Corner { P = b, C = ink, U = mid }; corners[v + 2] = new Corner { P = c, C = ink, U = mid }; corners[v + 3] = new Corner { P = d, C = ink, U = mid };
        }
        internal void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, PitBit cell, Color32 ink)
        {
            int v = quads * 4; if (v + 4 > corners.Length) return; quads++; int k = (int)cell; float u = (k & 3) * .25f, w = 1f - ((k >> 2) + 1) * .25f; const float e = .003f, s = .25f - 2 * e; u += e; w += e;
            corners[v] = new Corner { P = a, C = ink, U = new Vector2(u, w) }; corners[v + 1] = new Corner { P = b, C = ink, U = new Vector2(u, w + s) }; corners[v + 2] = new Corner { P = c, C = ink, U = new Vector2(u + s, w + s) }; corners[v + 3] = new Corner { P = d, C = ink, U = new Vector2(u + s, w) };
        }
        void Upload()
        {
            const MeshUpdateFlags quiet = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers;
            if (quads > 0) mesh.SetVertexBufferData(corners, 0, 0, quads * 4, 0, quiet); mesh.SetSubMesh(0, new SubMeshDescriptor(0, quads * 6), quiet); body.SetActive(quads > 0);
        }
        internal void Dispose() { if (body != null) Object.Destroy(body); if (mesh != null) Object.Destroy(mesh); if (Material != null) Object.Destroy(Material); }
    }
}
#endif
