#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Baked art for the five 0.3.0 gliders (tools/speed-models/build_v030_gliders.py) and the four of the characters of THE PIT
    /// (0.4.0, tools/speed-gliders, with more moving parts: SpeedGliderMovers.cs): one skinbin of rigid parts, one
    /// paint map and one mask map each, drawn with Ashfall/Speed Glider. Meshes and materials load on first use and are
    /// shared by every glider of that kind. Glider space matches the DELTA: +Z nose, +Y up, origin at the hang point,
    /// grips at (±.36, -.30, .06), span ±1.45 m. DELTA itself has no art here, so TryCreate returns false for it.
    /// </summary>
    public static class SpeedGliderModels
    {
        internal sealed class Kind
        {
            internal string Id;
            internal string[] Parts;
            /// <summary>Right wing hinge, hinge axis and folded angle. The left wing mirrors them.</summary>
            internal Vector3 Hinge, Axis;
            internal float Folded;
            /// <summary>Tail fin hinge (MIC STAND only).</summary>
            internal Vector3 FinHinge, FinAxis;
            internal float FinFolded;
            internal Color Primary, Accent;
            /// <summary>One for every part after the hub, or null: then the wings above fold and nothing else moves.</summary>
            internal Mover[] Movers;
            /// <summary>Where a thump pushes the speaker cones.</summary>
            internal Vector3 Pump = Vector3.forward;
            internal bool Tried;
            internal Mesh[] Meshes;
            internal Material Opaque, Faded;
        }

        internal enum Ease : byte { Glide, Snap, Slam }

        /// <summary>
        /// How one part hangs, unfolds and lives. It turns about At; Fold and Slide lead back to the folded bundle and are gone at
        /// To (From and To in the deploy, or in the second after it when Slow). In flight it turns about Axis: degrees per degree
        /// of bank, with the speed, while speeding up (braking turns it the other way), under WARP, and a wag that never stops.
        /// A framed part has its mesh in its own frame, so it can close like an umbrella (Squash) and breathe with the beat.
        /// glider_look.py pose() holds the same maths for the previews: change both together.
        /// </summary>
        internal struct Mover
        {
            internal int Parent;
            internal Vector3 At, FoldAxis, Slide, Squash, Axis, SpinAxis;
            internal float From, To, Fold, Bank, Gauge, Rush, Warp, Wag, Rate, Phase, Spin, Breathe;
            internal Quaternion Frame;
            internal bool Slow, Framed;
            internal Ease Ease;
        }

        const string Root = "SpeedGliders/";
        static readonly string[] Wings = { "Hub", "RWing", "LWing" };
        // Fold table and default colors: glider_render.py RIG holds the same numbers for the previews.
        static readonly Kind[] Kinds =
        {
            new Kind { Id = "switchblade", Parts = Wings, Hinge = new Vector3(.105f, .045f, .27f), Axis = Vector3.up, Folded = -119f, Primary = Hex(0xC4122F), Accent = Hex(0xF2ECDD) },
            new Kind { Id = "sledgehammer", Parts = Wings, Hinge = new Vector3(.16f, .075f, 0f), Axis = Vector3.forward, Folded = 96f, Primary = Hex(0xF2A900), Accent = Hex(0xE8E4DA) },
            new Kind { Id = "baton", Parts = Wings, Hinge = new Vector3(.05f, .02f, 0f), Axis = Vector3.up, Folded = 47f, Primary = Hex(0x9C1C3C), Accent = Hex(0xF5F0E4) },
            new Kind { Id = "amp_stack", Parts = Wings, Hinge = new Vector3(.24f, -.02f, -.02f), Axis = Vector3.up, Folded = 72f, Primary = Hex(0x6A2FD0), Accent = Hex(0xF4EFE2) },
            new Kind { Id = "mic_stand", Parts = new[] { "Hub", "RWing", "LWing", "Fin" }, Hinge = new Vector3(.05f, .045f, -.53f), Axis = new Vector3(-.21f, .978f, 0f), Folded = 73f,
                FinHinge = new Vector3(0f, .115f, -.53f), FinAxis = Vector3.left, FinFolded = 57f, Primary = Hex(0xFF1E56), Accent = Hex(0xC8FF00) },
        };

        static Color Hex(int rgb) { return new Color((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f, 1f); }

        static Kind Find(string id)
        {
            for (int i = 0; i < Kinds.Length; i++) if (string.Equals(Kinds[i].Id, id, StringComparison.OrdinalIgnoreCase)) return Kinds[i];
            var more = SpeedGliderMovers.Kinds;
            for (int i = 0; i < more.Length; i++) if (string.Equals(more[i].Id, id, StringComparison.OrdinalIgnoreCase)) return more[i];
            return null;
        }

        /// <summary>The colors the glider wears without a team: the paint it was designed in.</summary>
        public static bool TryDefaultColors(string id, out Color primary, out Color accent)
        {
            var kind = Find(id);
            primary = kind != null ? kind.Primary : Color.white; accent = kind != null ? kind.Accent : Color.white;
            return kind != null;
        }

        /// <summary>
        /// Builds one glider under <paramref name="parent"/>, folded and opaque in its own colors. Pass null for
        /// <paramref name="shared"/> to use the baked paint (the normal case); a material given there replaces it on every
        /// part. False when the id has no baked art or it failed to load: keep the DELTA then.
        /// </summary>
        public static bool TryCreate(string id, Transform parent, Material shared, out SpeedGliderRig rig)
        {
            rig = null;
            var kind = Find(id);
            if (kind == null || parent == null || !Load(kind)) return false;
            rig = new SpeedGliderRig(kind, parent, shared);
            return true;
        }

        static bool Load(Kind kind)
        {
            if (kind.Meshes != null && kind.Meshes[0] != null && kind.Opaque != null) return true;
            if (kind.Tried && kind.Meshes == null) return false;
            kind.Tried = true; kind.Meshes = null;
            var data = Resources.Load<TextAsset>(Root + kind.Id);
            var albedo = Resources.Load<Texture2D>(Root + kind.Id + "-albedo");
            var mask = Resources.Load<Texture2D>(Root + kind.Id + "-mask");
            var shader = Resources.Load<Shader>(Root + "SpeedGlider");
            if (data == null || albedo == null || mask == null || shader == null || !shader.isSupported)
            {
                Debug.LogWarning("WARP glider art unavailable for " + kind.Id + " (resources or shader missing); the DELTA stays.");
                return false;
            }
            var meshes = new Mesh[kind.Parts.Length];
            try
            {
                using (var reader = new BinaryReader(new MemoryStream(data.bytes, false)))
                {
                    if (reader.ReadInt32() != 0x53363252 || reader.ReadInt32() != 2 || reader.ReadInt32() != meshes.Length)
                        throw new InvalidDataException("glider skinbin header");
                    for (int s = 0; s < meshes.Length; s++)
                    {
                        int length = reader.ReadInt32();
                        if (length < 1 || length > 16) throw new InvalidDataException("glider part name");
                        string name = Encoding.ASCII.GetString(reader.ReadBytes(length));
                        int slot = Array.IndexOf(kind.Parts, name);
                        if (slot < 0 || meshes[slot] != null || reader.ReadInt32() != 0) throw new InvalidDataException("glider part " + name);
                        meshes[slot] = ReadMesh(reader, kind.Id + " " + name);
                    }
                    if (reader.BaseStream.Position != reader.BaseStream.Length) throw new InvalidDataException("glider skinbin trailing bytes");
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException)
            {
                for (int i = 0; i < meshes.Length; i++) SpeedGliderRig.Destroy(meshes[i]);
                Debug.LogWarning("WARP glider art unavailable for " + kind.Id + ": " + error.Message);
                return false;
            }
            kind.Opaque = NewMaterial(shader, albedo, mask, "WARP glider " + kind.Id);
            kind.Faded = NewMaterial(shader, albedo, mask, "WARP glider " + kind.Id + " look-through");
            kind.Opaque.SetVector("_Pump", kind.Pump); kind.Faded.SetVector("_Pump", kind.Pump);
            kind.Faded.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            kind.Faded.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            kind.Faded.SetOverrideTag("RenderType", "Transparent");
            kind.Faded.renderQueue = (int)RenderQueue.Transparent;
            kind.Meshes = meshes;
            return true;
        }

        static Material NewMaterial(Shader shader, Texture albedo, Texture mask, string name)
        {
            var material = new Material(shader) { name = name, hideFlags = HideFlags.DontSave, enableInstancing = true };
            material.SetTexture("_AlbedoTex", albedo);
            material.SetTexture("_MaskTex", mask);
            return material;
        }

        internal static Mesh ReadMesh(BinaryReader reader, string name)
        {
            int vertices = reader.ReadInt32(), indices = reader.ReadInt32();
            if (vertices < 1 || vertices > 65535 || indices < 3 || indices > 196605 || indices % 3 != 0 ||
                reader.BaseStream.Length - reader.BaseStream.Position < vertices * 52L + indices * 4L)
                throw new InvalidDataException("mesh size " + name);
            var positions = new Vector3[vertices];
            var normals = new Vector3[vertices];
            var uv = new Vector2[vertices];
            var colors = new Color32[vertices];
            bool whips = false;
            for (int i = 0; i < vertices; i++)
            {
                positions[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                normals[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                float tangents = reader.ReadSingle() + reader.ReadSingle() + reader.ReadSingle() + reader.ReadSingle();
                uv[i] = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                uint packed = reader.ReadUInt32();
                colors[i] = new Color32((byte)packed, (byte)(packed >> 8), (byte)(packed >> 16), 255);
                whips |= colors[i].r != 0;
                if (!float.IsFinite(positions[i].sqrMagnitude + normals[i].sqrMagnitude + uv[i].sqrMagnitude + tangents))
                    throw new InvalidDataException("mesh vertex " + name);
            }
            var triangles = new int[indices];
            for (int i = 0; i < indices; i++)
            {
                triangles[i] = reader.ReadInt32();
                if ((uint)triangles[i] >= (uint)vertices) throw new InvalidDataException("mesh index " + name);
            }
            var mesh = new Mesh { name = "Glider " + name, hideFlags = HideFlags.DontSave };
            mesh.vertices = positions;
            mesh.normals = normals;
            mesh.uv = uv;
            mesh.colors32 = colors;
            mesh.triangles = triangles;
            mesh.RecalculateBounds();
            if (whips) { var bounds = mesh.bounds; bounds.Expand(new Vector3(.44f, .32f, .05f)); mesh.bounds = bounds; }   // room for the vertex whip
            mesh.UploadMeshData(true);
            return mesh;
        }
    }

    /// <summary>
    /// One glider in the world. The caller owns the parent transform (position, heading, pitch, bank and a constant
    /// uniform scale); the rig does the unfolding itself, so do not squash the parent while it deploys.
    /// Call Pose every frame while visible; Tint, Fade and Glow only store values that the next Pose draws.
    /// </summary>
    public sealed class SpeedGliderRig : IDisposable
    {
        static readonly int PrimaryId = Shader.PropertyToID("_Primary"), AccentId = Shader.PropertyToID("_Accent"), StateId = Shader.PropertyToID("_State");
        const float OpaqueAbove = .985f, WarpRise = 6f, WarpFall = 2.5f, HeatFollow = 7f;
        // Gliders with movers: the show after the deploy lasts a second; how soon a new speed is the usual one; casters in degrees per second.
        const float SlowSeconds = 1f, SpeedFollow = 1.4f, RushGain = 3f, WheelIdle = 70f, WheelSpeed = 900f, WheelWarp = 700f;

        readonly SpeedGliderModels.Kind kind;
        readonly GameObject root;
        readonly Transform[] parts;
        readonly MeshRenderer[] renderers;
        readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        readonly Material replacement;
        Color primary, accent;
        float alpha = 1f, heatTarget, heat, warp, phase, beat, lastTime = float.NaN;
        float slow, usual, wheel;
        bool warpOn, faded, fresh;

        public string Id { get { return kind.Id; } }
        public GameObject Root { get { return root; } }
        /// <summary>The part that folds: 1 the right wing, -1 the left.</summary>
        public Transform Wing(int side) { return parts.Length > 2 ? parts[side > 0 ? 1 : 2] : root.transform; }
        public bool Disposed { get { return root == null; } }

        internal SpeedGliderRig(SpeedGliderModels.Kind kind, Transform parent, Material shared)
        {
            this.kind = kind; replacement = shared; primary = kind.Primary; accent = kind.Accent;
            root = new GameObject("WARP glider " + kind.Id) { layer = parent.gameObject.layer };
            root.transform.SetParent(parent, false);
            parts = new Transform[kind.Parts.Length]; renderers = new MeshRenderer[parts.Length];
            for (int i = 0; i < parts.Length; i++)
            {
                var part = new GameObject(kind.Parts[i]) { layer = root.layer };
                int up = kind.Movers != null && i > 0 ? kind.Movers[i - 1].Parent : 0;      // the hub, or the part it hangs on
                part.transform.SetParent(up > 0 ? parts[up] : root.transform, false);
                part.AddComponent<MeshFilter>().sharedMesh = kind.Meshes[i];
                var renderer = part.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = shared != null ? shared : kind.Opaque;
                renderer.shadowCastingMode = ShadowCastingMode.Off;
                renderer.receiveShadows = false;
                renderer.lightProbeUsage = LightProbeUsage.Off;
                renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
                parts[i] = part.transform; renderers[i] = renderer;
            }
            Pose(0f, 0f, 0f, 0f);
            fresh = true;
        }

        /// <summary>
        /// open01: 0 folded, 1 flying (linear in time; the rig adds each glider's own snap). bankDeg: positive rolls right,
        /// flexes the wings. speed01: how hard cables and ribbons whip. time: any running clock in seconds.
        /// </summary>
        public void Pose(float open01, float bankDeg, float speed01, float time)
        {
            if (root == null) return;
            open01 = Mathf.Clamp01(open01); speed01 = Mathf.Clamp01(speed01);
            float dt = float.IsNaN(lastTime) ? 0f : Mathf.Clamp(time - lastTime, 0f, .1f);
            lastTime = time;
            heat = Mathf.Lerp(heat, heatTarget, 1f - Mathf.Exp(-HeatFollow * dt));
            warp = Mathf.MoveTowards(warp, warpOn ? 1f : 0f, dt * (warpOn ? WarpRise : WarpFall));
            phase = Mathf.Repeat(phase + dt * (5f + 9f * speed01 + 4f * warp), Mathf.PI * 200f);      // both whip waves close after 100 turns
            beat = Mathf.Repeat(beat + dt * (1.9f + .6f * heat), 1f);
            float thump = Mathf.Exp(-beat * 5f) * (.25f + .75f * Mathf.Max(heat, warp));

            // The folded bundle grows out of the pilot's back in the first third, then the wings snap.
            float grow = Mathf.SmoothStep(0f, 1f, open01 / .35f);
            root.transform.localScale = Vector3.one * Mathf.Lerp(.30f, 1f, grow);
            float fold = 1f - Ease(kind.Id, open01), flex = Mathf.Clamp(bankDeg, -50f, 50f) * .09f * open01;
            float flutter = Mathf.Sin(phase * 1.7f) * .55f * speed01 * open01;
            if (kind.Movers != null) Move(open01, bankDeg, speed01, dt, thump);
            else for (int i = 1; i < parts.Length; i++)
            {
                if (i == 3) { Turn(parts[i], kind.FinHinge, Quaternion.AngleAxis(kind.FinFolded * fold, kind.FinAxis)); continue; }
                float side = i == 1 ? 1f : -1f;
                var axis = new Vector3(kind.Axis.x, kind.Axis.y * side, kind.Axis.z * side);
                var hinge = new Vector3(kind.Hinge.x * side, kind.Hinge.y, kind.Hinge.z);
                Turn(parts[i], hinge, Quaternion.AngleAxis(flex + flutter * side, Vector3.forward) * Quaternion.AngleAxis(kind.Folded * fold, axis));
            }

            block.SetVector(PrimaryId, new Vector4(primary.r, primary.g, primary.b, heat));
            block.SetVector(AccentId, new Vector4(accent.r, accent.g, accent.b, warp));
            block.SetVector(StateId, new Vector4(alpha, phase, speed01, thump));
            bool fade = alpha < OpaqueAbove;
            for (int i = 0; i < renderers.Length; i++)
            {
                if (fade != faded && replacement == null) renderers[i].sharedMaterial = fade ? kind.Faded : kind.Opaque;
                renderers[i].SetPropertyBlock(block);
            }
            faded = fade;
        }

        void Move(float open, float bank, float speed, float dt, float thump)
        {
            // Whoever is first drawn in full flight (a rival far away, a still picture) has had the show already.
            slow = fresh && open > .5f ? open : Mathf.Min(open, slow + dt / SlowSeconds);
            usual = fresh ? speed : Mathf.Lerp(usual, speed, 1f - Mathf.Exp(-SpeedFollow * dt));
            fresh = false;
            bank = Mathf.Clamp(bank, -50f, 50f);
            float rush = Mathf.Clamp((speed - usual) * RushGain, -1f, 1f);
            wheel = Mathf.Repeat(wheel + dt * (WheelIdle + WheelSpeed * speed + WheelWarp * warp), 360f);
            for (int i = 1; i < parts.Length; i++)
            {
                ref var m = ref kind.Movers[i - 1];
                float k = Eased(m.Ease, Mathf.Clamp01(((m.Slow ? slow : open) - m.From) / (m.To - m.From))), f = 1f - k;
                float live = m.Bank * bank + m.Gauge * speed + m.Rush * rush + m.Warp * warp;
                if (m.Wag != 0f) live += m.Wag * Mathf.Sin(phase * m.Rate + m.Phase) * (.3f + .7f * speed);
                var turn = Quaternion.AngleAxis(live * Mathf.Min(k, 1f), m.Axis);
                if (m.Fold != 0f) turn *= Quaternion.AngleAxis(m.Fold * f, m.FoldAxis);
                if (m.Spin != 0f) turn *= Quaternion.AngleAxis(wheel * m.Spin, m.SpinAxis);
                var part = parts[i];
                if (!m.Framed) { part.localPosition = m.At + m.Slide * f - turn * m.At; part.localRotation = turn; continue; }
                part.localPosition = m.At + m.Slide * f;
                part.localRotation = turn * m.Frame;
                part.localScale = Vector3.LerpUnclamped(Vector3.one, m.Squash, f) * (1f + m.Breathe * thump);
            }
        }

        static float Eased(SpeedGliderModels.Ease style, float x)
        {
            float u = x - 1f;
            switch (style)
            {
                case SpeedGliderModels.Ease.Snap: return 1f + 2.4f * u * u * u + 1.4f * u * u;
                case SpeedGliderModels.Ease.Slam: return x < .72f ? Mathf.Pow(x / .72f, 2.2f) : 1f - .07f * Mathf.Sin(Mathf.PI * (x - .72f) / .28f);
                default: return x * x * (3f - 2f * x);
            }
        }

        static void Turn(Transform part, Vector3 hinge, Quaternion turn)
        {
            part.localPosition = hinge - turn * hinge;
            part.localRotation = turn;
        }

        /// <summary>How far each glider is unfolded at a point of the deploy: a flick, a slam with a bounce, a spring, a glide.</summary>
        static float Ease(string id, float open)
        {
            float u = open - 1f;
            switch (id)
            {
                case "switchblade": return 1f + 2.4f * u * u * u + 1.4f * u * u;
                case "sledgehammer": return open < .72f ? Mathf.Pow(open / .72f, 2.2f) : 1f - .07f * Mathf.Sin(Mathf.PI * (open - .72f) / .28f);
                case "baton": return 1f + 2f * u * u * u + u * u;
                default: return open * open * (3f - 2f * open);
            }
        }

        /// <summary>Team or unlock colors. White leaves the neutral undercoat.</summary>
        public void Tint(Color primary, Color accent) { this.primary = primary; this.accent = accent; }

        /// <summary>Back to the colors the glider was designed in.</summary>
        public void ResetTint() { primary = kind.Primary; accent = kind.Accent; }

        /// <summary>Look-through for the pilot: 1 opaque.</summary>
        public void Fade(float alpha) { this.alpha = Mathf.Clamp01(alpha); }

        /// <summary>HEAT 0..1 heats blades, vents, coils and cones from red to orange; WARP burns them white.</summary>
        public void Glow(float heat01, bool warp) { heatTarget = Mathf.Clamp01(heat01); warpOn = warp; }

        public void SetActive(bool active)
        {
            if (root == null || root.activeSelf == active) return;
            if (!active) lastTime = float.NaN;
            root.SetActive(active);
        }

        public void Dispose() { Destroy(root); }

        internal static void Destroy(Object item)
        {
            if (item == null) return;
            if (Application.isPlaying) Object.Destroy(item); else Object.DestroyImmediate(item);
        }
    }
}
#endif
