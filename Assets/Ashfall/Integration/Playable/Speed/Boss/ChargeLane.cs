#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// Where an attack is going to go, painted on the floor: arrows that run along it, amber while the boss is still aiming, white
    /// hot once it cannot change its mind. In the air it is a straight ribbon.
    /// </summary>
    public sealed class ChargeLane : MonoBehaviour
    {
        const int Steps = 28; readonly Vector3[] verts = new Vector3[(Steps + 1) * 4]; readonly Color[] colours = new Color[(Steps + 1) * 4]; readonly Vector2[] uv = new Vector2[(Steps + 1) * 4]; readonly float[] ground = new float[Steps + 1];
        Mesh mesh; MeshRenderer skin; float run;
        internal static ChargeLane Create(Transform parent) { var l = new GameObject("Charge lane").AddComponent<ChargeLane>(); l.transform.SetParent(parent, false); l.Build(); return l; }
        void Build()
        {
            mesh = new Mesh { name = "Charge lane" }; mesh.MarkDynamic(); var tris = new int[Steps * 18]; int t = 0;
            for (int i = 0; i < Steps; i++) for (int s = 0; s < 3; s++) { int a = i * 4 + s, b = a + 1, c = a + 4, d = a + 5; tris[t++] = a; tris[t++] = c; tris[t++] = b; tris[t++] = b; tris[t++] = c; tris[t++] = d; }
            mesh.vertices = verts; mesh.colors = colours; mesh.uv = uv; mesh.triangles = tris; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1000f); skin = SpeedGlowMaterials.Attach(gameObject, mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); gameObject.SetActive(false);
        }
        internal void Hide() { if (gameObject.activeSelf) gameObject.SetActive(false); }
        /// <summary>from is on the ground (or in the air), way a unit vector. power 0 to 1 widens and brightens it.</summary>
        internal void Show(Vector3 from, Vector3 way, float length, float half, float power, bool locked, bool air, Color aim, float dt)
        {
            SpeedRoomStage.Lane(from, way, length, half, power, locked, air, aim); if (!gameObject.activeSelf) gameObject.SetActive(true); transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); run += dt * (locked ? 34f : 9f + 14f * power);
            Vector3 side = Vector3.Cross(Vector3.up, way); side = side.sqrMagnitude > .001f ? side.normalized : Vector3.right; float w = half * Mathf.Lerp(.35f, 1f, power); Color c = locked ? new Color(1f, .93f, .78f) : aim; float step = length / Steps, y = from.y;
            for (int i = 0; i <= Steps; i++)
            {
                float d = i * step; Vector3 p = from + way * d; RaycastHit hit;
                if (!air) { if (Physics.Raycast(new Vector3(p.x, y + 2.4f, p.z), Vector3.down, out hit, 9f, BotPuppet.World, QueryTriggerInteraction.Ignore)) y = hit.point.y; ground[i] = y; p.y = y + .10f; }
                float phase = Mathf.Repeat(d - run, 5.2f) / 5.2f, arrow = Mathf.SmoothStep(0f, 1f, phase), fade = Mathf.Clamp01(d / 3f) * Mathf.Clamp01((length - d) / (length * .35f)), a = fade * (.18f + .62f * arrow) * Mathf.Lerp(.5f, 1f, power); int v = i * 4;
                // Arrow heads: the middle runs ahead of the rims.
                Vector3 ahead = way * (step * .9f); verts[v] = p - side * w; verts[v + 1] = p - side * w * .32f + ahead; verts[v + 2] = p + side * w * .32f + ahead; verts[v + 3] = p + side * w;
                Color rim = c; rim.a = fade * (locked ? .95f : .55f); Color mid = c; mid.a = a * .55f; colours[v] = colours[v + 3] = rim; colours[v + 1] = colours[v + 2] = mid;
            }
            mesh.vertices = verts; mesh.colors = colours; mesh.bounds = new Bounds(from + way * length * .5f, Vector3.one * (length + 20f));
        }
        void OnDestroy() { if (mesh != null) Destroy(mesh); }
    }
}
#endif
