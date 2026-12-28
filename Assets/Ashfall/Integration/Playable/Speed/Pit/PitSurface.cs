#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The water's top, drawn over the whole room it stands in (one mesh, one draw). It follows PitWater.Top, so rising water rises.</summary>
    internal sealed class PitSurface
    {
        static readonly int IdGlow = Shader.PropertyToID("_Glow"); readonly GameObject body; readonly Mesh mesh; readonly Material material; readonly MeshRenderer renderer; int room = -2, boxes; float shift;
        internal PitSurface(Transform stage)
        {
            body = new GameObject("Pit water"); body.transform.SetParent(stage, false); body.transform.localPosition = Vector3.zero; mesh = new Mesh { name = "pit water", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; mesh.MarkDynamic(); material = new Material(Resources.Load<Shader>("PitSurface"));
            body.AddComponent<MeshFilter>().sharedMesh = mesh; renderer = body.AddComponent<MeshRenderer>(); renderer.sharedMaterial = material; renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; renderer.receiveShadows = false; renderer.enabled = false;
        }
        internal void Draw(PitRun run)
        {
            var water = run.Water; int now = run.Script == null ? -1 : run.Script.RoomNow; bool on = water.On && now >= 0 && water.Top < 900f; if (!on) { if (renderer.enabled) renderer.enabled = false; return; }
            int crossed = 0; var all = run.Floor.Rooms[now].Boxes; for (int i = 0; i < all.Length; i++) if (all[i].min.y < water.Top && all[i].max.y > water.Top) crossed |= 1 << (i & 31); if (now != room || crossed != boxes) { room = now; boxes = crossed; Build(all, water.Top, run.Stage.position); }
            renderer.enabled = crossed != 0; if (crossed == 0) return; var glow = run.Floor.LightAt(new Vector3(run.Eye.x, water.Top + 1.2f, run.Eye.z)); material.SetVector(IdGlow, new Vector4(glow.r, glow.g, glow.b, 1f));
        }
        void Build(Bounds[] all, float top, Vector3 home)
        {
            var points = new List<Vector3>(); var faces = new List<int>(); foreach (var b in all)
            {
                if (b.min.y >= top || b.max.y <= top) continue; int nx = Mathf.Clamp(Mathf.CeilToInt(b.size.x / 1.6f), 1, 60), nz = Mathf.Clamp(Mathf.CeilToInt(b.size.z / 1.6f), 1, 60), first = points.Count;
                for (int z = 0; z <= nz; z++) for (int x = 0; x <= nx; x++) points.Add(new Vector3(Mathf.Lerp(b.min.x, b.max.x, x / (float)nx), top, Mathf.Lerp(b.min.z, b.max.z, z / (float)nz)) - home);
                for (int z = 0; z < nz; z++) for (int x = 0; x < nx; x++) { int a = first + z * (nx + 1) + x; faces.Add(a); faces.Add(a + nx + 1); faces.Add(a + 1); faces.Add(a + 1); faces.Add(a + nx + 1); faces.Add(a + nx + 2); }
            }
            mesh.Clear(); mesh.SetVertices(points); mesh.SetTriangles(faces, 0); var bounds = mesh.bounds; bounds.Expand(new Vector3(0f, 80f, 0f)); mesh.bounds = bounds; // the shader moves it up and down
        }
        internal void Dispose() { Object.Destroy(body); Object.Destroy(mesh); Object.Destroy(material); }
    }
}
#endif
