#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Input;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        readonly struct SilhouetteRendererEntry
        {
            public readonly Renderer Renderer;
            public readonly Material CutoutSource;
            public readonly int Submesh;

            public SilhouetteRendererEntry(Renderer renderer, Material cutoutSource, int submesh)
            {
                Renderer = renderer;
                CutoutSource = cutoutSource;
                Submesh = submesh;
            }
        }

        int silhouetteTeam = -1;
        bool allyGhostThroughWalls;
        bool silhouetteRegistered;
        Material silhouetteMaterial;
        int silhouetteMaterialTeam = -1;
        Transform silhouetteCachedBody;
        bool silhouetteCachedHands;
        int silhouetteCachedEquipBuilds = -1;
        int silhouetteCachedBodyChildren = -1;
        readonly List<SilhouetteRendererEntry> silhouetteEntries = new List<SilhouetteRendererEntry>(24);
        readonly List<Renderer> silhouetteScratch = new List<Renderer>(24);
        readonly List<Material> silhouetteSourceMaterials = new List<Material>(4);
        readonly Dictionary<Material, Material> silhouetteCutoutMaterials = new Dictionary<Material, Material>();

        public bool TeamSilhouetteActive { get { return silhouetteRegistered; } }

        internal void ReceiveTeamSilhouette(int team, bool showBody)
        {
            allyGhostThroughWalls = team >= 0;
            if (!showBody) team = -1;
            if (silhouetteTeam == team) return;
            silhouetteTeam = team;
            if (team < 0) HideTeamSilhouette();
        }

        void PresentTeamSilhouette()
        {
            if (silhouetteTeam < 0 || !Visible || target == null || !target.Tracked || GhostVisible)
            {
                HideTeamSilhouette();
                return;
            }
            var bodyRoot = appearance == null ? null : appearance.CurrentVisualRoot;
            if (bodyRoot == null)
            {
                HideTeamSilhouette();
                return;
            }
            int bodyChildren = bodyRoot.childCount;
            if (bodyRoot != silhouetteCachedBody ||
                handsReady != silhouetteCachedHands ||
                EquipmentBuilds != silhouetteCachedEquipBuilds ||
                bodyChildren != silhouetteCachedBodyChildren)
            {
                RebuildSilhouetteEntries(bodyRoot);
                silhouetteCachedBody = bodyRoot;
                silhouetteCachedHands = handsReady;
                silhouetteCachedEquipBuilds = EquipmentBuilds;
                silhouetteCachedBodyChildren = bodyChildren;
            }
            if (silhouetteEntries.Count == 0)
            {
                HideTeamSilhouette();
                return;
            }
            if (!silhouetteRegistered)
            {
                TeamSilhouetteOverlay.Register(this);
                silhouetteRegistered = true;
            }
        }

        void RebuildSilhouetteEntries(Transform bodyRoot)
        {
            silhouetteEntries.Clear();
            ClearSilhouetteCutouts();
            CollectSilhouetteRoot(bodyRoot);
            if (handsReady)
            {
                CollectSilhouetteRoot(left);
                CollectSilhouetteRoot(right);
            }
            for (int h = 0; h < remoteWeapons.Length; h++)
                if (remoteWeapons[h] != null) CollectSilhouetteRoot(remoteWeapons[h]);
        }

        void CollectSilhouetteRoot(Transform root)
        {
            if (root == null) return;
            silhouetteScratch.Clear();
            root.GetComponentsInChildren<Renderer>(true, silhouetteScratch);
            for (int i = 0; i < silhouetteScratch.Count; i++)
            {
                var r = silhouetteScratch[i];
                if (r == null) continue;
                if (r.shadowCastingMode == ShadowCastingMode.ShadowsOnly) continue;
                if (r.GetComponent<R26ScopeGlint>() != null) continue;
                Mesh mesh = null;
                var smr = r as SkinnedMeshRenderer;
                if (smr != null)
                {
                    mesh = smr.sharedMesh;
                }
                else if (r is MeshRenderer)
                {
                    var filter = r.GetComponent<MeshFilter>();
                    mesh = filter == null ? null : filter.sharedMesh;
                }
                else continue;
                if (mesh == null || mesh.subMeshCount <= 0) continue;
                r.GetSharedMaterials(silhouetteSourceMaterials);
                int submeshes = Mathf.Min(mesh.subMeshCount, silhouetteSourceMaterials.Count);
                for (int sub = 0; sub < submeshes; sub++)
                {
                    var source = silhouetteSourceMaterials[sub];
                    if (source == null || source.renderQueue >= (int)RenderQueue.Transparent) continue;
                    var cutout = source.IsKeywordEnabled("_ALPHATEST_ON") && source.HasProperty("_BaseMap") &&
                        source.HasProperty("_BaseColor") && source.HasProperty("_Cutoff") ? source : null;
                    silhouetteEntries.Add(new SilhouetteRendererEntry(r, cutout, sub));
                }
            }
            silhouetteScratch.Clear();
            silhouetteSourceMaterials.Clear();
        }

        internal bool TryGetSilhouetteBounds(out Bounds bounds)
        {
            if (head == null)
            {
                bounds = default(Bounds);
                return false;
            }
            Vector3 center = (transform.position + head.position) * 0.5f;
            bounds = new Bounds(center, new Vector3(2.8f, 2.8f, 2.8f));
            return true;
        }

        void HideTeamSilhouette()
        {
            if (!silhouetteRegistered) return;
            TeamSilhouetteOverlay.Unregister(this);
            silhouetteRegistered = false;
        }

        void DisposeTeamSilhouette()
        {
            HideTeamSilhouette();
            if (silhouetteMaterial != null) Destroy(silhouetteMaterial);
            ClearSilhouetteCutouts();
            silhouetteEntries.Clear();
            silhouetteScratch.Clear();
            silhouetteCachedBody = null;
            silhouetteCachedEquipBuilds = -1;
            silhouetteCachedBodyChildren = -1;
        }

        void ClearSilhouetteCutouts()
        {
            foreach (var material in silhouetteCutoutMaterials.Values) Destroy(material);
            silhouetteCutoutMaterials.Clear();
        }

        // Single URP RenderGraph pass shared across all active teammate avatars.
        // Reuses each avatar's already-skinned SkinnedMeshRenderer/MeshRenderer GPU buffers
        // in one RasterRenderPass using URP's active stereo color and depth attachments.
        internal static class TeamSilhouetteOverlay
        {
            internal readonly struct DrawItem
            {
                public readonly Renderer Renderer;
                public readonly Material Material;
                public readonly Material MaskMaterial;
                public readonly int Submesh;
                public DrawItem(Renderer renderer, Material material, int submesh, Material maskMaterial)
                {
                    Renderer = renderer;
                    Material = material;
                    Submesh = submesh;
                    MaskMaterial = maskMaterial;
                }
            }

            static readonly int TeamTintId = Shader.PropertyToID("_TeamTint");
            static readonly int GroundYId = Shader.PropertyToID("_SilhouetteGroundY");
            static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");
            static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
            static readonly int CutoffId = Shader.PropertyToID("_Cutoff");
            static readonly List<R24LanRemoteAvatar> Active = new List<R24LanRemoteAvatar>(12);
            static Shader silhouetteShader;
            static bool shaderMissing;
            static Material markMaterial;
            static TeamSilhouettePass pass;
            static bool subscribed;

            [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
            static void Reset()
            {
                if (subscribed)
                {
                    RenderPipelineManager.beginCameraRendering -= OnBeginCameraRendering;
                    subscribed = false;
                }
                Active.Clear();
                if (markMaterial != null) UnityEngine.Object.Destroy(markMaterial);
                markMaterial = null;
                silhouetteShader = null;
                shaderMissing = false;
                pass = null;
            }

            public static void Register(R24LanRemoteAvatar avatar)
            {
                if (avatar == null) return;
                if (!Active.Contains(avatar)) Active.Add(avatar);
                if (!subscribed)
                {
                    RenderPipelineManager.beginCameraRendering += OnBeginCameraRendering;
                    subscribed = true;
                }
            }

            public static void Unregister(R24LanRemoteAvatar avatar)
            {
                Active.Remove(avatar);
                if (Active.Count == 0 && subscribed)
                {
                    RenderPipelineManager.beginCameraRendering -= OnBeginCameraRendering;
                    subscribed = false;
                }
            }

            static bool EnsureMaterials()
            {
                if (markMaterial != null) return true;
                if (shaderMissing) return false;
                if (silhouetteShader == null) silhouetteShader = Resources.Load<Shader>("R26TeamSilhouette");
                if (silhouetteShader == null || !silhouetteShader.isSupported)
                {
                    shaderMissing = true;
                    return false;
                }
                markMaterial = new Material(silhouetteShader) { name = "Teammate silhouette mask", hideFlags = HideFlags.DontSave };
                if (pass == null) pass = new TeamSilhouettePass();
                return true;
            }

            static Material MaterialForAvatar(R24LanRemoteAvatar avatar)
            {
                var mat = avatar.silhouetteMaterial;
                if (mat == null)
                {
                    mat = new Material(silhouetteShader) { name = "Teammate silhouette", hideFlags = HideFlags.DontSave };
                    avatar.silhouetteMaterial = mat;
                    avatar.silhouetteMaterialTeam = -1;
                }
                if (avatar.silhouetteMaterialTeam != avatar.silhouetteTeam)
                {
                    var tint = R24TacticalMap.TeamColor(avatar.silhouetteTeam);
                    mat.SetColor(TeamTintId, tint);
                    foreach (var cutout in avatar.silhouetteCutoutMaterials.Values) cutout.SetColor(TeamTintId, tint);
                    avatar.silhouetteMaterialTeam = avatar.silhouetteTeam;
                }
                // Grounded boot art can extend through the floor. Keep that contact out of the highlight.
                float groundY = avatar.target.Supported && !avatar.target.Riding ? avatar.transform.position.y : -1000000f;
                mat.SetFloat(GroundYId, groundY);
                foreach (var cutout in avatar.silhouetteCutoutMaterials.Values) cutout.SetFloat(GroundYId, groundY);
                return mat;
            }

            static void AppendSilhouetteDraws(R24LanRemoteAvatar avatar, int cameraMask, List<DrawItem> target)
            {
                var material = MaterialForAvatar(avatar);
                foreach (var entry in avatar.silhouetteEntries)
                {
                    var renderer = entry.Renderer;
                    if (renderer == null || !renderer.enabled || renderer.forceRenderingOff || !renderer.gameObject.activeInHierarchy)
                        continue;
                    if ((cameraMask & (1 << renderer.gameObject.layer)) == 0) continue;
                    var source = entry.CutoutSource;
                    if (source == null)
                    {
                        target.Add(new DrawItem(renderer, material, entry.Submesh, markMaterial));
                        continue;
                    }
                    if (!avatar.silhouetteCutoutMaterials.TryGetValue(source, out var cutout))
                    {
                        cutout = new Material(material);
                        cutout.EnableKeyword("_ALPHATEST_ON");
                        cutout.SetTexture(BaseMapId, source.GetTexture(BaseMapId));
                        cutout.SetTextureScale(BaseMapId, source.GetTextureScale(BaseMapId));
                        cutout.SetTextureOffset(BaseMapId, source.GetTextureOffset(BaseMapId));
                        cutout.SetColor(BaseColorId, source.GetColor(BaseColorId));
                        cutout.SetFloat(CutoffId, source.GetFloat(CutoffId));
                        avatar.silhouetteCutoutMaterials.Add(source, cutout);
                    }
                    target.Add(new DrawItem(renderer, cutout, entry.Submesh, cutout));
                }
            }

            static void OnBeginCameraRendering(ScriptableRenderContext context, Camera camera)
            {
                if (Active.Count == 0 || camera == null) return;
                if (camera.cameraType != CameraType.Game && camera.cameraType != CameraType.VR) return;
                if ((camera.cullingMask & (1 << 18)) == 0 || (camera.cullingMask & 1) == 0) return;
                if (camera.name.StartsWith("Planar reflection", StringComparison.Ordinal)) return;
                if (!EnsureMaterials()) return;
                var urp = camera.GetUniversalAdditionalCameraData();
                if (urp == null || urp.scriptableRenderer == null) return;
                urp.scriptableRenderer.EnqueuePass(pass);
            }

            sealed class TeamSilhouettePass : ScriptableRenderPass
            {
                static readonly ProfilingSampler Sampler = new ProfilingSampler("R26 Teammate Silhouette");
                readonly Plane[] frustum = new Plane[6];
                readonly List<DrawItem> scratchDraws = new List<DrawItem>(160);

                sealed class PassData
                {
                    public readonly List<DrawItem> Draws = new List<DrawItem>(160);
                }

                public TeamSilhouettePass()
                {
                    renderPassEvent = RenderPassEvent.AfterRenderingTransparents;
                }

                public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
                {
                    if (Active.Count == 0 || markMaterial == null) return;
                    var resourceData = frameData.Get<UniversalResourceData>();
                    var cameraData = frameData.Get<UniversalCameraData>();
                    if (!resourceData.activeColorTexture.IsValid() || !resourceData.activeDepthTexture.IsValid()) return;
                    var camera = cameraData.camera;
                    if (camera == null) return;

                    if (cameraData.xr.enabled)
                        GeometryUtility.CalculateFrustumPlanes(cameraData.xr.cullingParams.cullingMatrix, frustum);
                    else
                        GeometryUtility.CalculateFrustumPlanes(camera, frustum);
                    int cameraMask = camera.cullingMask;
                    scratchDraws.Clear();

                    for (int i = Active.Count - 1; i >= 0; i--)
                    {
                        var avatar = Active[i];
                        if (avatar == null)
                        {
                            Active.RemoveAt(i);
                            continue;
                        }
                        if (!avatar.isActiveAndEnabled || !avatar.Visible || avatar.GhostVisible || avatar.silhouetteTeam < 0)
                            continue;
                        Bounds bounds;
                        if (!avatar.TryGetSilhouetteBounds(out bounds) || !GeometryUtility.TestPlanesAABB(frustum, bounds))
                            continue;
                        AppendSilhouetteDraws(avatar, cameraMask, scratchDraws);
                    }

                    if (scratchDraws.Count == 0) return;

                    using (var builder = renderGraph.AddRasterRenderPass<PassData>("R26 Teammate Silhouette", out var passData, Sampler))
                    {
                        passData.Draws.Clear();
                        for (int i = 0; i < scratchDraws.Count; i++) passData.Draws.Add(scratchDraws[i]);

                        builder.SetRenderAttachment(resourceData.activeColorTexture, 0, AccessFlags.Write);
                        builder.SetRenderAttachmentDepth(resourceData.activeDepthTexture, AccessFlags.ReadWrite);
                        builder.AllowPassCulling(false);

                        if (cameraData.xr.enabled)
                        {
                            builder.EnableFoveatedRasterization(cameraData.xr.supportsFoveatedRendering && resourceData.isActiveTargetBackBuffer);
                            if (!cameraData.xr.isQuadViewInnerPass)
                                builder.SetExtendedFeatureFlags(ExtendedFeatureFlags.MultiviewRenderRegionsCompatible);
                        }

                        builder.SetRenderFunc(static (PassData data, RasterGraphContext rgContext) =>
                        {
                            var cmd = rgContext.cmd;
                            var draws = data.Draws;
                            int count = draws.Count;
                            // Pass 0: mark every visible teammate pixel in stencil bit 1.
                            for (int i = 0; i < count; i++)
                            {
                                var item = draws[i];
                                if (item.Renderer != null && item.Renderer.enabled && item.Renderer.gameObject.activeInHierarchy)
                                    cmd.DrawRenderer(item.Renderer, item.MaskMaterial, item.Submesh, 0);
                            }
                            // Pass 1: draw occluded silhouette where ZTest Greater AND stencil bits 1&2 == 0.
                            for (int i = 0; i < count; i++)
                            {
                                var item = draws[i];
                                if (item.Renderer != null && item.Renderer.enabled && item.Renderer.gameObject.activeInHierarchy)
                                    cmd.DrawRenderer(item.Renderer, item.Material, item.Submesh, 1);
                            }
                        });
                    }
                }
            }
        }
    }
}
#endif
