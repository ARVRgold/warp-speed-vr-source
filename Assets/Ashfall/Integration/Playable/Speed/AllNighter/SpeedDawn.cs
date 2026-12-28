#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Survive all twelve waves and the sun comes up: a morning climbs the sky in front of you while the light on the whole map
    /// turns from its own color to gold. It stays up until the map goes. LIGHTS OUT ends with it.
    /// </summary>
    public sealed class SpeedDawn : MonoBehaviour
    {
        const float Seconds = 16f, Settle = 1.4f;
        static Mesh ball;
        Transform head; R27ForgeEnvironment light; Material skin; float age; Vector3 way;
        public static SpeedDawn Active { get; private set; }
        /// <summary>0 night, 1 morning.</summary>
        public float Rise { get { float k = Mathf.Clamp01((age - .3f) / Seconds); return k * k * (3f - 2f * k); } }

        internal static SpeedDawn Begin(Transform parent, Transform head, R27ForgeEnvironment light)
        {
            if (Active != null) return Active; var shader = Resources.Load<Shader>("SpeedDawn"); if (shader == null || head == null) return null;
            var go = new GameObject("Sunrise"); go.transform.SetParent(parent, false); var d = go.AddComponent<SpeedDawn>(); d.head = head; d.light = light; d.skin = new Material(shader) { name = "Sunrise" };
            go.AddComponent<MeshFilter>().sharedMesh = Ball(); var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = d.skin;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            Active = d; d.Look(); d.Paint(); return d;
        }

        void Look() { Vector3 f = head.forward; f.y = 0f; if (f.sqrMagnitude > .01f) way = f.normalized; else if (way == Vector3.zero) way = Vector3.forward; }

        void LateUpdate()
        {
            if (head == null) { Destroy(gameObject); return; }
            transform.SetPositionAndRotation(head.position, Quaternion.identity);
            if (age < Settle) Look();
            age += Mathf.Min(.1f, Time.deltaTime); Paint();
        }

        void Paint()
        {
            float k = Rise, up = Mathf.Lerp(-4f, 15f, k) * Mathf.Deg2Rad;
            skin.SetVector("_ToSun", way * Mathf.Cos(up) + Vector3.up * Mathf.Sin(up)); skin.SetFloat("_Rise", k);
            if (light != null) light.Dawn(k);
        }

        void OnDestroy()
        {
            if (Active == this) Active = null; if (skin != null) Destroy(skin); if (light != null) light.Dawn(0f);
        }

        // A ball of radius one, coarse is enough: the picture is made per pixel.
        static Mesh Ball()
        {
            if (ball != null) return ball; const int R = 12, N = 24; var v = new Vector3[(R + 1) * (N + 1)]; var t = new int[R * N * 6]; int n = 0;
            for (int r = 0; r <= R; r++) for (int i = 0; i <= N; i++) { float a = Mathf.PI * r / R, b = Mathf.PI * 2f * i / N; v[r * (N + 1) + i] = new Vector3(Mathf.Sin(a) * Mathf.Cos(b), Mathf.Cos(a), Mathf.Sin(a) * Mathf.Sin(b)); }
            for (int r = 0; r < R; r++) for (int i = 0; i < N; i++) { int a = r * (N + 1) + i, b = a + N + 1; t[n++] = a; t[n++] = b; t[n++] = a + 1; t[n++] = a + 1; t[n++] = b; t[n++] = b + 1; }
            ball = new Mesh { name = "Sunrise ball", vertices = v, triangles = t }; ball.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f); return ball;
        }
    }
}
#endif
