#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// The two pictures every map print starts from (0.3.1): the place in its real colors, and its shape (surface normal, height, depth)
    /// from the same orthographic camera. Both are written raw; tools/map-prints/print.py turns them into the inked print.
    /// </summary>
    public static class V031RaceMapShots
    {
        const string ShapeSource = @"Shader ""Hidden/Ashfall/MapPrintShape""
{
    Properties { _Cull (""Cull"", Float) = 2 }
    SubShader { Pass { Cull [_Cull] ZWrite On ZTest LEqual
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include ""UnityCG.cginc""
        struct appdata { float4 vertex:POSITION; float3 normal:NORMAL; };
        struct v2f { float4 pos:SV_POSITION; float3 world:TEXCOORD0; };
        float4 _PrintEye, _PrintForward;
        v2f vert(appdata v) { v2f o; o.world = mul(unity_ObjectToWorld, v.vertex).xyz; o.pos = UnityObjectToClipPos(v.vertex); return o; }
        float4 frag(v2f i) : SV_Target
        {
            float3 n = normalize(cross(ddy(i.world), ddx(i.world))); if (dot(n, _PrintForward.xyz) > 0) n = -n;
            return float4(n.x, n.z, i.world.y, dot(i.world - _PrintEye.xyz, _PrintForward.xyz));
        }
        ENDHLSL
    } }
}";
        static Shader shape; static Material shapeBack, shapeOff;

        /// <summary>Everything that would only smear a print: see-through surfaces (light beams, glows). Returns what was switched off.</summary>
        public static List<Renderer> HideGlows(IEnumerable<Renderer> all, List<string> names)
        {
            var hidden = new List<Renderer>();
            foreach (var r in all)
            {
                if (r == null || !r.enabled) continue;
                var ms = r.sharedMaterials; bool solid = false; foreach (var m in ms) if (m != null && m.renderQueue < 2900) solid = true;
                if (solid && !(r is ParticleSystemRenderer) && !(r is LineRenderer) && !(r is TrailRenderer)) continue;
                r.enabled = false; hidden.Add(r); if (names != null) names.Add(r.name);
            }
            return hidden;
        }

        /// <summary>Writes NAME.color.png (background magenta) and NAME.shape.bin (float32 x 4 per pixel, bottom row first; depth 0 = nothing).</summary>
        public static void Take(string path, Transform root, IEnumerable<Renderer> drawn, Vector3 eye, Quaternion look, float width, float height, float far, int w, int h)
        {
            var go = new GameObject("Map print camera"); var target = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32) { name = "Map print color" }; var shapes = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear) { name = "Map print shape" };
            bool fog = RenderSettings.fog; var active = RenderTexture.active;
            try
            {
                target.Create(); shapes.Create();
                go.transform.SetPositionAndRotation(eye, look);
                var cam = go.AddComponent<Camera>(); cam.enabled = false; cam.GetUniversalAdditionalCameraData().allowXRRendering = false;
                cam.orthographic = true; cam.aspect = width / height; cam.orthographicSize = height * .5f; cam.nearClipPlane = .1f; cam.farClipPlane = far;
                cam.cullingMask = 1; cam.allowHDR = false; cam.allowMSAA = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0, 1, 0); cam.targetTexture = target;
                RenderSettings.fog = false;
                cam.Render(); cam.Render();
                RenderTexture.active = target; var shot = new Texture2D(w, h, TextureFormat.RGB24, false); shot.ReadPixels(new Rect(0, 0, w, h), 0, 0); shot.Apply(); File.WriteAllBytes(path + ".color.png", shot.EncodeToPNG()); UnityEngine.Object.Destroy(shot);

                if (shape == null) { shape = ShaderUtil.CreateShaderAsset(ShapeSource, true); if (shape == null || !shape.isSupported) throw new InvalidOperationException("Map print shape shader"); shapeBack = new Material(shape); shapeBack.SetFloat("_Cull", 2); shapeOff = new Material(shape); shapeOff.SetFloat("_Cull", 0); }
                var forward = look * Vector3.forward;
                foreach (var m in new[] { shapeBack, shapeOff }) { m.SetVector("_PrintEye", eye); m.SetVector("_PrintForward", forward); }
                var cb = new CommandBuffer { name = "Map print shape" };
                cb.SetRenderTarget(shapes); cb.ClearRenderTarget(true, true, Color.clear);
                cb.SetViewProjectionMatrices(cam.worldToCameraMatrix, cam.projectionMatrix);
                foreach (var r in drawn)
                {
                    if (r == null || !r.enabled || r.forceRenderingOff || !r.gameObject.activeInHierarchy || r.gameObject.layer != 0) continue;
                    var ms = r.sharedMaterials; var f = r.GetComponent<MeshFilter>(); int subs = f != null && f.sharedMesh != null ? f.sharedMesh.subMeshCount : ms.Length;
                    for (int i = 0; i < Mathf.Min(subs, ms.Length); i++)
                    {
                        if (ms[i] == null || ms[i].renderQueue >= 2900) continue;
                        bool both = !ms[i].HasProperty("_Cull") || ms[i].GetFloat("_Cull") < .5f;
                        cb.DrawRenderer(r, both ? shapeOff : shapeBack, i, 0);
                    }
                }
                Graphics.ExecuteCommandBuffer(cb); cb.Release();
                RenderTexture.active = shapes; var raw = new Texture2D(w, h, TextureFormat.RGBAFloat, false, true); raw.ReadPixels(new Rect(0, 0, w, h), 0, 0); raw.Apply(); File.WriteAllBytes(path + ".shape.bin", raw.GetRawTextureData()); UnityEngine.Object.Destroy(raw);
            }
            finally
            {
                RenderTexture.active = active; RenderSettings.fog = fog; UnityEngine.Object.Destroy(go);
                target.Release(); UnityEngine.Object.Destroy(target); shapes.Release(); UnityEngine.Object.Destroy(shapes);
            }
        }
    }
}
#endif
