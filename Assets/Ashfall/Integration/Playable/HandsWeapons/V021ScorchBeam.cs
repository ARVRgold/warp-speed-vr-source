#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.2.1 SCORCHLINE (campaign/speed/v021/beam/LOG.md): presentation of one continuous heat beam. The caller owns all
    // gameplay (ticks, damage, ammo) and calls Present every frame the beam is on and Stop the frame it ends; this view
    // never aims, fires or damages anything. One instance per shooter: the local hands, the lobby preview, and one per
    // remote actor. A soft glow ribbon, a hot core, a contact bloom and one looping hum; no per-frame allocation.
    internal sealed class V021ScorchBeam : IDisposable
    {
        public const float TickRate = 12f, Range = 80f;
        const int Points = 14;
        static Texture2D falloff;
        readonly GameObject root;
        readonly LineRenderer glow, core, spot;
        readonly Material glowMaterial, coreMaterial, spotMaterial;
        readonly AudioSource hum;
        readonly Vector3[] glowPoints = new Vector3[Points], corePoints = new Vector3[Points];
        readonly float baseGain, seed;
        float volume = 1;
        bool on;
        public bool Visible { get { return on; } }
        public bool Audible { get { return hum != null && hum.isPlaying; } }
        public Vector3 WorldStart { get; private set; }
        public Vector3 WorldEnd { get; private set; }
        public bool Contact { get; private set; }
        /// <summary>How many times the beam switched on (tests: one per held trigger pull).</summary>
        public int Ignitions { get; private set; }

        public V021ScorchBeam(Transform parent, string name, float gain = .5f, float maxDistance = 45f)
        {
            root = new GameObject(name);
            if (parent != null) root.transform.SetParent(parent, false);
            var shader = Resources.Load<Shader>("R23GunFeedback");
            glowMaterial = NewMaterial(shader, "Scorch beam glow");
            coreMaterial = NewMaterial(shader, "Scorch beam core");
            spotMaterial = NewMaterial(shader, "Scorch beam contact");
            glow = NewLine("Scorch beam glow", glowMaterial, Points);
            core = NewLine("Scorch beam core", coreMaterial, Points);
            spot = NewLine("Scorch beam contact", spotMaterial, 2);
            var voice = new GameObject("Scorch beam hum");
            voice.transform.SetParent(root.transform, false);
            hum = voice.AddComponent<AudioSource>();
            hum.playOnAwake = false; hum.loop = true; hum.spatialBlend = 1; hum.dopplerLevel = 0; hum.priority = 40;
            hum.rolloffMode = AudioRolloffMode.Logarithmic; hum.minDistance = 1.5f; hum.maxDistance = maxDistance;
            baseGain = gain; seed = UnityEngine.Random.value * 100f;
            ApplyVolume();
        }

        static Material NewMaterial(Shader shader, string name)
        {
            var m = new Material(shader) { name = name, enableInstancing = true };
            m.SetTexture("_MainTex", Falloff);
            m.SetFloat("_Cull", 0); m.SetFloat("_Depth", 4);
            m.renderQueue = 3010;
            return m;
        }

        LineRenderer NewLine(string name, Material material, int count)
        {
            var node = new GameObject(name);
            node.transform.SetParent(root.transform, false);
            var line = node.AddComponent<LineRenderer>();
            line.useWorldSpace = true; line.positionCount = count; line.textureMode = LineTextureMode.Stretch;
            line.numCapVertices = 3; line.shadowCastingMode = ShadowCastingMode.Off; line.receiveShadows = false;
            line.sharedMaterial = material; line.enabled = false;
            return line;
        }

        // Colours stay at or below 1.0 so the orange survives LDR blending (HDR values clip to yellow).
        // Soft across the ribbon (v), even along it (u): a bright centre fading to clear edges.
        static Texture2D Falloff
        {
            get
            {
                if (falloff != null) return falloff;
                falloff = new Texture2D(4, 32, TextureFormat.RGBA32, false) { name = "Scorch beam falloff", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
                var pixels = new Color32[4 * 32];
                for (int y = 0; y < 32; y++)
                {
                    float v = (y + .5f) / 32f * 2f - 1f; float a = Mathf.Exp(-v * v * 4.5f);
                    for (int x = 0; x < 4; x++) pixels[y * 4 + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(a * 255));
                }
                falloff.SetPixels32(pixels); falloff.Apply(false, true);
                return falloff;
            }
        }

        public void SetClip(AudioClip clip) { if (hum != null && hum.clip != clip) { bool was = hum.isPlaying; hum.clip = clip; if (was && clip != null) hum.Play(); } }
        public void SetVolume(float value) { volume = Mathf.Clamp01(value); ApplyVolume(); }
        void ApplyVolume() { if (hum != null) hum.volume = baseGain * volume; }

        /// <summary>Draw the beam from the emitter to its end this frame and keep the hum running.</summary>
        public void Present(Vector3 from, Vector3 to, Vector3 viewer, bool contact, Vector3 normal)
        {
            if (root == null) return;
            Vector3 span = to - from; float length = span.magnitude;
            if (length < .01f || float.IsNaN(length) || float.IsInfinity(length)) { Stop(); return; }
            if (!on) { on = true; Ignitions++; if (hum.clip != null) { hum.time = UnityEngine.Random.Range(0f, Mathf.Max(0f, hum.clip.length - .05f)); hum.Play(); } }
            WorldStart = from; WorldEnd = to; Contact = contact;
            Vector3 dir = span / length;
            Vector3 side = Vector3.Cross(dir, viewer - from); if (side.sqrMagnitude < 1e-8f) side = Vector3.Cross(dir, Vector3.up); if (side.sqrMagnitude < 1e-8f) side = Vector3.right;
            side.Normalize(); Vector3 lift = Vector3.Cross(side, dir);
            float t = Time.unscaledTime + seed;
            // An unstable, living beam: two slow wobbles that grow with distance, pinned at the emitter.
            for (int i = 0; i < Points; i++)
            {
                float f = i / (float)(Points - 1), d = f * length;
                float amp = Mathf.Min(.0025f + .0018f * d, .035f) * Mathf.SmoothStep(0, 1, Mathf.Clamp01(d / .25f));
                float a = Mathf.Sin(t * 23f + d * 1.7f) * .6f + Mathf.Sin(t * 41f - d * 3.1f) * .4f;
                float b = Mathf.Sin(t * 29f + d * 2.3f + 1.3f) * .5f + Mathf.Sin(t * 53f - d * 1.1f) * .5f;
                Vector3 p = from + dir * d;
                glowPoints[i] = p + (side * a + lift * b) * amp;
                corePoints[i] = p + (side * a + lift * b) * amp * .35f;
            }
            float flicker = .82f + .18f * Mathf.PerlinNoise(t * 9f, seed);
            glow.SetPositions(glowPoints); core.SetPositions(corePoints);
            glow.startWidth = .06f * flicker; glow.endWidth = .042f * flicker;
            core.startWidth = .011f; core.endWidth = .007f;
            glowMaterial.SetColor("_Color", new Color(1f, .34f * flicker, .05f, .7f * flicker));
            coreMaterial.SetColor("_Color", new Color(1f, .78f, .5f, 1f));
            glow.enabled = core.enabled = true;
            if (contact)
            {
                Vector3 n = normal.sqrMagnitude > .5f ? normal.normalized : -dir;
                spot.SetPosition(0, to + n * .004f); spot.SetPosition(1, to + n * .03f);
                float w = .11f + .05f * Mathf.PerlinNoise(t * 13f, seed + 7f);
                spot.startWidth = spot.endWidth = w;
                spotMaterial.SetColor("_Color", new Color(1f, .45f, .12f, .9f));
                spot.enabled = true;
            }
            else spot.enabled = false;
            hum.transform.position = from;
            hum.pitch = .97f + .06f * flicker;
        }

        /// <summary>End the beam now: lines hidden and the hum cut on the same frame.</summary>
        public void Stop()
        {
            if (glow != null) glow.enabled = false;
            if (core != null) core.enabled = false;
            if (spot != null) spot.enabled = false;
            if (hum != null && hum.isPlaying) hum.Stop();
            on = false; Contact = false;
        }

        public void Dispose()
        {
            Stop();
            if (root != null) UnityEngine.Object.Destroy(root);
            if (glowMaterial != null) UnityEngine.Object.Destroy(glowMaterial);
            if (coreMaterial != null) UnityEngine.Object.Destroy(coreMaterial);
            if (spotMaterial != null) UnityEngine.Object.Destroy(spotMaterial);
        }
    }
}
#endif
