using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if UNITY_6000_0_OR_NEWER
using UnityEngine.Rendering.Universal;
#endif

namespace Ashfall.Integration.Playable.World
{
    public sealed partial class R23PlayableMap
    {
        const int BakedShadowResolution = 2048;
        const int PlayerShadowResolution = 2048; // 1.0.4: 2 cm texels over 40 m (was 4.7 cm)
        const float PlayerShadowHalfExtent = 20f;
        const int BakedProbeResolution = 128;
        const float MaxShadowHalfExtent = 400f;
        const double BakeSliceSeconds = 0.0025;
        const int MaxTrianglesPerBakeSlice = 220000;
        const int MaxDrawsPerBakeSlice = 48;

        struct ShadowCasterEntry
        {
            public Mesh Mesh;
            public Matrix4x4 Matrix;
            public Texture BaseMap;
            public float Cutoff;
            public float UvScale;
            public bool Cutout;
            public Bounds WorldBounds;
        }

        public bool BakedShadowsReady { get; private set; }
        public bool BakedReflectionReady { get; private set; }
        public bool EnvironmentBakeComplete { get { return BakedReflectionReady && (manifest == null || manifest.version != 1 || BakedShadowsReady); } }
        public float ShadowBakeMs { get; private set; }
        public float ReflectionBakeMs { get; private set; }
        public float ShadowTexelMetres { get; private set; }
        public int ShadowCasterCount { get; private set; }
        internal RenderTexture BakedShadowTexture { get { return bakedShadowRT; } }

        RenderTexture bakedShadowRT;
        RenderTexture playerShadowRT;
        RenderTexture bakedEnvRT;
        Material bakedDepthMaterial;
        CommandBuffer playerShadowCmd;
        Cubemap instantSkyCubemap;
        Coroutine envBakeRoutine;
        Matrix4x4 bakedShadowMatrix = Matrix4x4.identity;
        Vector3 bakedLightForward = Vector3.down;
        Vector4 bakedShadowParams;
        Vector4 bakedShadowStrength;
        bool playerShadowSubscribed;
        int playerShadowLastFrame = -1;
        Camera playerShadowLastCamera;
        readonly List<Appearance.R23PlayerAppearance.PlayerShadowDraw> playerShadowDraws = new List<Appearance.R23PlayerAppearance.PlayerShadowDraw>(16);

        bool envBakeVisible;
        bool envSettingsSaved;
        DefaultReflectionMode savedReflectionMode;
        Texture savedCustomReflection;

        static readonly int PropWorldEnvEnabled = Shader.PropertyToID("_R26WorldEnvEnabled");
        static readonly int PropWorldEnvIntensity = Shader.PropertyToID("_R26WorldEnvIntensity");
        static readonly int PropReflTuning = Shader.PropertyToID("_R26ReflTuning");
        static readonly int PropBakedShadowEnabled = Shader.PropertyToID("_R26BakedShadowEnabled");
        static readonly int PropBakedShadowMatrix = Shader.PropertyToID("_R26BakedShadowMatrix");
        static readonly int PropBakedShadowParams = Shader.PropertyToID("_R26BakedShadowParams");
        static readonly int PropBakedShadowStrength = Shader.PropertyToID("_R26BakedShadowStrength");
        static readonly int PropBakedShadowMap = Shader.PropertyToID("_R26StaticSunDepth");
        static readonly int PropPlayerShadowEnabled = Shader.PropertyToID("_R26PlayerShadowEnabled");
        static readonly int PropPlayerShadowMatrix = Shader.PropertyToID("_R26PlayerShadowMatrix");
        static readonly int PropPlayerShadowParams = Shader.PropertyToID("_R26PlayerShadowParams");
        static readonly int PropPlayerShadowMap = Shader.PropertyToID("_R26PlayerSunDepth");
        static readonly int PropBakeClipY = Shader.PropertyToID("_R26BakeClipY");

        IEnumerator BakePrebakedShadows()
        {
            BakedShadowsReady = false;
            ShadowBakeMs = 0f;
            ShadowTexelMetres = 0f;
            ShadowCasterCount = 0;

            if (manifest == null || manifest.version != 1 || geometryRoot == null) yield break;

            var depthShader = Resources.Load<Shader>("R26BakedShadowDepth");
            if (depthShader == null || !depthShader.isSupported)
            {
                Debug.LogWarning("R26BakedShadowDepth shader missing or unsupported; skipping pre-baked shadows.");
                yield break;
            }

            double bakeStart = Time.realtimeSinceStartupAsDouble;
            float enclosureClipY;
            var casters = CollectShadowCasters(out enclosureClipY);
            ShadowCasterCount = casters.Count;
            if (casters.Count == 0) yield break;

            Bounds fullBounds = casters[0].WorldBounds;
            for (int i = 1; i < casters.Count; i++) fullBounds.Encapsulate(casters[i].WorldBounds);

            Bounds shadowBounds = FitShadowCoverageBounds(fullBounds);
            Vector3 lightForward = ResolveBakedLightForward();
            bakedLightForward = lightForward;
            bakedShadowStrength = ResolveBakedShadowStrength();

            if (!SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.Shadowmap)) yield break;
            var descriptor = new RenderTextureDescriptor(BakedShadowResolution, BakedShadowResolution, RenderTextureFormat.Shadowmap, 24);
            descriptor.shadowSamplingMode = ShadowSamplingMode.CompareDepths;
            bakedShadowRT = new RenderTexture(descriptor);
            bakedShadowRT.name = "R26 Static Sun Depth " + MapId;
            bakedShadowRT.wrapMode = TextureWrapMode.Clamp;
            bakedShadowRT.filterMode = FilterMode.Bilinear;
            if (!bakedShadowRT.Create()) yield break;

            bakedDepthMaterial = new Material(depthShader);
            bakedDepthMaterial.name = "R26 Baked Shadow Depth";

            // Fit one static projection to the playable region.
            Vector3 upHint = Mathf.Abs(Vector3.Dot(lightForward, Vector3.up)) > 0.95f ? Vector3.forward : Vector3.up;
            Quaternion lightRot = Quaternion.LookRotation(lightForward, upHint);
            Vector3 right = lightRot * Vector3.right;
            Vector3 up = lightRot * Vector3.up;

            float minX, maxX, minY, maxY, minZ, maxZ;
            ProjectBounds(shadowBounds, right, up, lightForward, out minX, out maxX, out minY, out maxY, out minZ, out maxZ);
            // Pull near plane back to cover tall casters outside the horizontal play clamp.
            float fullMinX, fullMaxX, fullMinY, fullMaxY, fullMinZ, fullMaxZ;
            ProjectBounds(fullBounds, right, up, lightForward, out fullMinX, out fullMaxX, out fullMinY, out fullMaxY, out fullMinZ, out fullMaxZ);
            minZ = Mathf.Min(minZ, fullMinZ) - 16f;
            maxZ = Mathf.Max(maxZ, fullMaxZ) + 12f;

            float halfW = Mathf.Max(8f, (maxX - minX) * 0.5f + 2f);
            float halfH = Mathf.Max(8f, (maxY - minY) * 0.5f + 2f);
            float centerX = (minX + maxX) * 0.5f;
            float centerY = (minY + maxY) * 0.5f;
            float depthSpan = Mathf.Max(16f, maxZ - minZ);
            Vector3 nearOrigin = right * centerX + up * centerY + lightForward * minZ;

            bakedShadowMatrix = BuildShadowSampleMatrix(nearOrigin, right, up, lightForward, halfW, halfH, depthSpan);

            float texelWorld = (2f * Mathf.Max(halfW, halfH)) / BakedShadowResolution;
            ShadowTexelMetres = texelWorld;
            // In metres, 1.5 texels covers the diagonal footprint of bilinear comparison.
            bakedShadowParams = new Vector4(1.5f * texelWorld, 0.012f / depthSpan + 2f / 65535f, 0f, 0f);
            yield return RenderDepthSlices(bakedShadowRT, casters, enclosureClipY);
            if (!IsLoading || bakedShadowRT == null) yield break;

            if (bakedDepthMaterial != null) { Destroy(bakedDepthMaterial); bakedDepthMaterial = null; }
            BakedShadowsReady = true;
            ShadowBakeMs = (float)((Time.realtimeSinceStartupAsDouble - bakeStart) * 1000.0);
        }

        List<ShadowCasterEntry> CollectShadowCasters(out float enclosureClipY)
        {
            var result = new List<ShadowCasterEntry>();
            enclosureClipY = 1e9f;
            float refFloorY = Spawn != Vector3.zero ? Spawn.y : (GameSpawn != Vector3.zero ? GameSpawn.y : WarmupSpawn.y);
            float lowestLidY = float.PositiveInfinity;
            var renderers = geometryRoot.GetComponentsInChildren<MeshRenderer>(true);
            for (int i = 0; i < renderers.Length; i++)
            {
                var r = renderers[i];
                if (r == null || !r.enabled) continue;
                var filter = r.GetComponent<MeshFilter>();
                if (filter == null || filter.sharedMesh == null) continue;
                var mat = r.sharedMaterial;
                if (mat == null) continue;
                string matName = mat.name;
                if (matName == "source-walkthrough" || matName == "pb8a19331") continue;
                if (mat.renderQueue >= (int)RenderQueue.Transparent) continue;

                float cutoff = mat.HasProperty("_Cutoff") ? mat.GetFloat("_Cutoff") : 0f;
                Texture baseMap = cutoff > 0.001f && mat.HasProperty("_BaseMap") ? mat.GetTexture("_BaseMap") : null;
                float uvScale = mat.HasProperty("_R26UvScale") ? mat.GetFloat("_R26UvScale") : 1f;

                Matrix4x4 l2w = r.transform.localToWorldMatrix;
                Bounds wb = TransformMeshBounds(l2w, filter.sharedMesh.bounds);
                // Community boxed arenas (e.g. 10,000 Days, High Ground) place thin high-altitude
                // roof lids (>100 m span, <3.5 m thick, >25 m above spawn) to stop flying out of bounds.
                // Exclude them from the sun bake so interior structures receive real sunlight & shadows.
                if (wb.size.y < 3.5f && Mathf.Max(wb.size.x, wb.size.z) > 100f && wb.min.y > refFloorY + 25f)
                {
                    if (wb.min.y < lowestLidY) lowestLidY = wb.min.y;
                    continue;
                }
                result.Add(new ShadowCasterEntry
                {
                    Mesh = filter.sharedMesh,
                    Matrix = l2w,
                    BaseMap = baseMap,
                    Cutoff = cutoff,
                    UvScale = uvScale,
                    Cutout = cutoff > 0.001f && baseMap != null,
                    WorldBounds = wb
                });
            }
            if (lowestLidY < float.PositiveInfinity)
                enclosureClipY = lowestLidY - 0.5f;
            return result;
        }

        Bounds FitShadowCoverageBounds(Bounds fullBounds)
        {
            if (fullBounds.extents.x <= MaxShadowHalfExtent && fullBounds.extents.z <= MaxShadowHalfExtent)
                return fullBounds;

            Vector3 anchor = fullBounds.center;
            Vector3 spawnSum = Vector3.zero;
            int spawnCount = 0;
            Vector3[] candidates = new Vector3[] { Spawn, WarmupSpawn, GameSpawn };
            for (int i = 0; i < candidates.Length; i++)
            {
                if (fullBounds.Contains(candidates[i])) { spawnSum += candidates[i]; spawnCount++; }
            }
            if (spawnCount > 0) anchor = Vector3.Lerp(fullBounds.center, spawnSum / spawnCount, 0.5f);

            float minX = Mathf.Max(fullBounds.min.x, anchor.x - MaxShadowHalfExtent);
            float maxX = Mathf.Min(fullBounds.max.x, anchor.x + MaxShadowHalfExtent);
            float minZ = Mathf.Max(fullBounds.min.z, anchor.z - MaxShadowHalfExtent);
            float maxZ = Mathf.Min(fullBounds.max.z, anchor.z + MaxShadowHalfExtent);
            Bounds clamped = new Bounds();
            clamped.SetMinMax(new Vector3(minX, fullBounds.min.y, minZ), new Vector3(maxX, fullBounds.max.y, maxZ));
            return clamped;
        }

        Vector3 ResolveBakedLightForward()
        {
            Vector3 localForward;
            if (MapId == R23MapCatalog.RangeId)
            {
                // Match Valley HDR panorama's sun direction from Maps/valley/environment.json.
                localForward = new Vector3(0.4851478f, -0.6156615f, 0.6209610f).normalized;
            }
            else if (archiveEnvironment != null)
            {
                localForward = archiveEnvironment.SunRotation * Vector3.forward;
            }
            else
            {
                localForward = (Quaternion.Euler(53f, 28f, 0f) * Vector3.forward).normalized;
            }
            Vector3 worldForward = transform.TransformDirection(localForward).normalized;
            if (worldForward.y > -0.18f)
            {
                worldForward.y = -0.18f;
                worldForward.Normalize();
            }
            return worldForward;
        }

        Vector4 ResolveBakedShadowStrength()
        {
            // (directShadowFloor, ambientShadowFloor, reserved, specOccMin)
            if (MapId == R23MapCatalog.RangeId)
                return new Vector4(0.72f, 0.90f, 0f, 0.90f);
            if (styleProfile != null && styleProfile.SunIntensity < 0.55f)
                return new Vector4(0.74f, 0.96f, 0f, 0.92f);
            return new Vector4(0.68f, 0.96f, 0f, 0.88f);
        }

        IEnumerator RenderDepthSlices(RenderTexture target, List<ShadowCasterEntry> casters, float clipY)
        {
            var cmd = new CommandBuffer();
            cmd.name = "R26 Prebaked Shadow Slice";
            var props = new MaterialPropertyBlock();

            int index = 0;
            bool firstSlice = true;
            try
            {
                while (index < casters.Count)
                {
                    if (!IsLoading || target == null || bakedDepthMaterial == null) yield break;
                    double deadline = Time.realtimeSinceStartupAsDouble + BakeSliceSeconds;
                    int draws = 0;
                    int tris = 0;

                    cmd.Clear();
                    cmd.SetRenderTarget(target, firstSlice ? RenderBufferLoadAction.DontCare : RenderBufferLoadAction.Load, RenderBufferStoreAction.Store);
                    cmd.SetViewport(new Rect(0, 0, target.width, target.height));
                    if (firstSlice) cmd.ClearRenderTarget(true, false, Color.clear);
                    firstSlice = false;
                    cmd.SetGlobalMatrix(PropBakedShadowMatrix, bakedShadowMatrix);
                    cmd.SetGlobalFloat(PropBakeClipY, clipY);

                    while (index < casters.Count)
                    {
                        ShadowCasterEntry entry = casters[index++];
                        if (entry.Mesh == null) continue;
                        if (entry.Cutout)
                        {
                            props.Clear();
                            props.SetTexture("_BaseMap", entry.BaseMap);
                            props.SetFloat("_Cutoff", entry.Cutoff);
                            props.SetFloat("_R26UvScale", entry.UvScale);
                            cmd.DrawMesh(entry.Mesh, entry.Matrix, bakedDepthMaterial, 0, 1, props);
                        }
                        else
                        {
                            cmd.DrawMesh(entry.Mesh, entry.Matrix, bakedDepthMaterial, 0, 0);
                        }
                        draws++;
                        tris += (int)(entry.Mesh.GetIndexCount(0) / 3);
                        if (draws >= MaxDrawsPerBakeSlice || tris >= MaxTrianglesPerBakeSlice || Time.realtimeSinceStartupAsDouble >= deadline)
                            break;
                    }

                    Graphics.ExecuteCommandBuffer(cmd);
                    if (index < casters.Count) yield return null;
                }
            }
            finally
            {
                cmd.Release();
            }
        }

        static Matrix4x4 BuildShadowSampleMatrix(Vector3 nearOrigin, Vector3 right, Vector3 up, Vector3 forward, float halfW, float halfH, float depthSpan)
        {
            float invW = 0.5f / halfW;
            float invH = 0.5f / halfH;
            float invD = 1f / depthSpan;
            Matrix4x4 m = Matrix4x4.identity;
            m.SetRow(0, new Vector4(right.x * invW, right.y * invW, right.z * invW, -Vector3.Dot(nearOrigin, right) * invW + 0.5f));
            m.SetRow(1, new Vector4(up.x * invH, up.y * invH, up.z * invH, -Vector3.Dot(nearOrigin, up) * invH + 0.5f));
            m.SetRow(2, new Vector4(forward.x * invD, forward.y * invD, forward.z * invD, -Vector3.Dot(nearOrigin, forward) * invD));
            m.SetRow(3, new Vector4(0f, 0f, 0f, 1f));
            return m;
        }

        static Bounds TransformMeshBounds(Matrix4x4 l2w, Bounds localBounds)
        {
            Vector3 c = l2w.MultiplyPoint3x4(localBounds.center);
            Vector3 e = localBounds.extents;
            Vector3 ax = new Vector3(Mathf.Abs(l2w.m00), Mathf.Abs(l2w.m10), Mathf.Abs(l2w.m20)) * e.x;
            Vector3 ay = new Vector3(Mathf.Abs(l2w.m01), Mathf.Abs(l2w.m11), Mathf.Abs(l2w.m21)) * e.y;
            Vector3 az = new Vector3(Mathf.Abs(l2w.m02), Mathf.Abs(l2w.m12), Mathf.Abs(l2w.m22)) * e.z;
            return new Bounds(c, (ax + ay + az) * 2f);
        }

        static void ProjectBounds(
            Bounds bounds, Vector3 right, Vector3 up, Vector3 forward,
            out float minX, out float maxX, out float minY, out float maxY, out float minZ, out float maxZ)
        {
            minX = minY = minZ = float.PositiveInfinity;
            maxX = maxY = maxZ = float.NegativeInfinity;
            Vector3 bmin = bounds.min;
            Vector3 bmax = bounds.max;
            for (int i = 0; i < 8; i++)
            {
                Vector3 corner = new Vector3(
                    (i & 1) == 0 ? bmin.x : bmax.x,
                    (i & 2) == 0 ? bmin.y : bmax.y,
                    (i & 4) == 0 ? bmin.z : bmax.z);
                float x = Vector3.Dot(corner, right);
                float y = Vector3.Dot(corner, up);
                float z = Vector3.Dot(corner, forward);
                if (x < minX) minX = x; if (x > maxX) maxX = x;
                if (y < minY) minY = y; if (y > maxY) maxY = y;
                if (z < minZ) minZ = z; if (z > maxZ) maxZ = z;
            }
        }

        void SetEnvironmentBakeVisible(bool visible)
        {
            if (visible == envBakeVisible && (!visible || envSettingsSaved)) return;
            envBakeVisible = visible;
            if (visible)
            {
                R26MapVisualSettings.Changed -= RefreshEnvironmentVisuals;
                R26MapVisualSettings.Changed += RefreshEnvironmentVisuals;
                if (!envSettingsSaved)
                {
                    savedReflectionMode = RenderSettings.defaultReflectionMode;
                    savedCustomReflection = RenderSettings.customReflectionTexture;
                    envSettingsSaved = true;
                }

                if (instantSkyCubemap == null) instantSkyCubemap = BuildInstantSkyCubemap();
                RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
                Texture activeCube = BakedReflectionReady && bakedEnvRT != null
                    ? (Texture)bakedEnvRT
                    : (Texture)instantSkyCubemap;
                RenderSettings.customReflectionTexture = activeCube;

                RefreshEnvironmentVisuals();

                if (!BakedReflectionReady && envBakeRoutine == null && isActiveAndEnabled)
                    envBakeRoutine = StartCoroutine(BakeReflectionCubemapOnce());
            }
            else
            {
                R26MapVisualSettings.Changed -= RefreshEnvironmentVisuals;
                if (envBakeRoutine != null) { StopCoroutine(envBakeRoutine); envBakeRoutine = null; }
                if (envSettingsSaved)
                {
                    RenderSettings.defaultReflectionMode = savedReflectionMode;
                    RenderSettings.customReflectionTexture = savedCustomReflection;
                    envSettingsSaved = false;
                }
                ApplyBakedShadowGlobals(false);
                SetDynamicPlayerShadowsActive(false);
                Shader.SetGlobalFloat(PropWorldEnvEnabled, 0f);
                Shader.SetGlobalFloat(PropWorldEnvIntensity, 0f);
                Shader.SetGlobalVector(PropReflTuning, Vector4.zero);
            }
        }

        void RefreshEnvironmentVisuals()
        {
            if (!envBakeVisible) return;
            float shadowAmount = R26MapVisualSettings.ShadowAmount;
            float reflAmount = R26MapVisualSettings.ReflectionAmount;
            bool shadowsOn = R26MapVisualSettings.ShadowsEnabled(shadowAmount);
            bool isV1 = manifest != null && manifest.version == 1;
            if (isV1)
            {
                if (bakedLightForward.sqrMagnitude < 0.01f || bakedLightForward == Vector3.down)
                    bakedLightForward = ResolveBakedLightForward();
                if (bakedShadowStrength == Vector4.zero)
                    bakedShadowStrength = ResolveBakedShadowStrength();
            }
            ApplyBakedShadowGlobals(BakedShadowsReady && shadowsOn);
            SetDynamicPlayerShadowsActive(isV1 && shadowsOn);
            Shader.SetGlobalFloat(PropWorldEnvEnabled, R26MapVisualSettings.ReflectionsEnabled(reflAmount) ? 1f : 0f);
            Shader.SetGlobalFloat(PropWorldEnvIntensity, R26MapVisualSettings.WorldEnvIntensity(reflAmount));
            Shader.SetGlobalVector(PropReflTuning, R26MapVisualSettings.ReflectionTuningVector(
                reflAmount,
                R26MapVisualSettings.SunGlintAmount,
                R26MapVisualSettings.AmbientReflectionAmount,
                R26MapVisualSettings.ReflectionFocus));
        }

        void ApplyBakedShadowGlobals(bool enable)
        {
            if (enable && bakedShadowRT != null)
            {
                Shader.SetGlobalFloat(PropBakedShadowEnabled, 1f);
                Shader.SetGlobalMatrix(PropBakedShadowMatrix, bakedShadowMatrix);
                Shader.SetGlobalVector(PropBakedShadowParams, bakedShadowParams);
                Shader.SetGlobalVector(PropBakedShadowStrength, R26MapVisualSettings.ScaleShadowStrength(bakedShadowStrength, R26MapVisualSettings.ShadowAmount));
                Shader.SetGlobalTexture(PropBakedShadowMap, bakedShadowRT);
            }
            else
            {
                Shader.SetGlobalFloat(PropBakedShadowEnabled, 0f);
                Shader.SetGlobalTexture(PropBakedShadowMap, null);
                if (manifest != null && manifest.version == 1 && R26MapVisualSettings.ShadowsEnabled(R26MapVisualSettings.ShadowAmount))
                    Shader.SetGlobalVector(PropBakedShadowStrength, R26MapVisualSettings.ScaleShadowStrength(bakedShadowStrength, R26MapVisualSettings.ShadowAmount));
            }
        }

        void SetDynamicPlayerShadowsActive(bool active)
        {
            if (active && !SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.Shadowmap))
                active = false;
            if (active == playerShadowSubscribed)
            {
                if (!active)
                {
                    Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                    Shader.SetGlobalTexture(PropPlayerShadowMap, null);
                }
                return;
            }
            playerShadowSubscribed = active;
            playerShadowLastFrame = -1;
            playerShadowLastCamera = null;
            if (active)
            {
                RenderPipelineManager.beginCameraRendering += RenderDynamicPlayerShadows;
            }
            else
            {
                RenderPipelineManager.beginCameraRendering -= RenderDynamicPlayerShadows;
                Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                Shader.SetGlobalTexture(PropPlayerShadowMap, null);
            }
        }

        void RenderDynamicPlayerShadows(ScriptableRenderContext context, Camera camera)
        {
            if (!envBakeVisible || camera == null) return;
            if (camera.cameraType != CameraType.Game && camera.cameraType != CameraType.VR) return;
            if ((camera.cullingMask & 1) == 0) return;
            if (camera.name.StartsWith("Planar reflection", StringComparison.Ordinal)) return;
            if (camera == playerShadowLastCamera && playerShadowLastFrame == Time.frameCount) return;

            var shadowMat = Appearance.R23PlayerAppearance.SharedPlayerShadowMaterial;
            if (shadowMat == null)
            {
                Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                return;
            }
            Appearance.R23PlayerAppearance.CollectActiveShadowCasters(playerShadowDraws);
            if (playerShadowDraws.Count == 0)
            {
                Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                return;
            }

            if (playerShadowRT == null)
            {
                var desc = new RenderTextureDescriptor(PlayerShadowResolution, PlayerShadowResolution, RenderTextureFormat.Shadowmap, 24);
                desc.shadowSamplingMode = ShadowSamplingMode.CompareDepths;
                playerShadowRT = new RenderTexture(desc);
                playerShadowRT.name = "R26 Dynamic Player Sun Depth " + MapId;
                playerShadowRT.wrapMode = TextureWrapMode.Clamp;
                playerShadowRT.filterMode = FilterMode.Bilinear;
                if (!playerShadowRT.Create())
                {
                    Destroy(playerShadowRT);
                    playerShadowRT = null;
                    Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                    return;
                }
            }
            if (playerShadowCmd == null)
                playerShadowCmd = new CommandBuffer { name = "R26 Dynamic Player Shadows" };

            if (bakedLightForward.sqrMagnitude < 1e-4f)
                bakedLightForward = ResolveBakedLightForward();
            Vector3 lightForward = bakedLightForward;
            Vector3 upHint = Mathf.Abs(Vector3.Dot(lightForward, Vector3.up)) > 0.95f ? Vector3.forward : Vector3.up;
            Quaternion lightRot = Quaternion.LookRotation(lightForward, upHint);
            Vector3 right = lightRot * Vector3.right;
            Vector3 up = lightRot * Vector3.up;

            Vector3 camPos = camera.transform.position;
            Vector3 camFwd = camera.transform.forward;
            camFwd.y = 0f;
            if (camFwd.sqrMagnitude > 1e-4f) camFwd.Normalize();
            else camFwd = Vector3.forward;
            Vector3 focus = camPos + camFwd * 10f;

            float texelWorld = (2f * PlayerShadowHalfExtent) / PlayerShadowResolution;
            float centerX = Mathf.Floor(Vector3.Dot(focus, right) / texelWorld) * texelWorld;
            float centerY = Mathf.Floor(Vector3.Dot(focus, up) / texelWorld) * texelWorld;
            float focusZ = Vector3.Dot(focus, lightForward);

            float minZ = float.PositiveInfinity;
            float maxZ = float.NegativeInfinity;
            int visibleCasters = 0;
            float cullExtent = PlayerShadowHalfExtent + 2.5f;
            for (int i = 0; i < playerShadowDraws.Count; i++)
            {
                Vector3 c = playerShadowDraws[i].WorldBounds.center;
                float dx = Mathf.Abs(Vector3.Dot(c, right) - centerX);
                float dy = Mathf.Abs(Vector3.Dot(c, up) - centerY);
                if (dx > cullExtent || dy > cullExtent) continue;
                float cz = Vector3.Dot(c, lightForward);
                if (cz - 2.5f < minZ) minZ = cz - 2.5f;
                if (cz + 2.5f > maxZ) maxZ = cz + 2.5f;
                visibleCasters++;
            }

            if (visibleCasters == 0)
            {
                Shader.SetGlobalFloat(PropPlayerShadowEnabled, 0f);
                return;
            }

            minZ -= 4f;
            maxZ = Mathf.Max(maxZ + 36f, focusZ + 28f);
            float depthSpan = Mathf.Clamp(maxZ - minZ, 16f, 140f);
            Vector3 nearOrigin = right * centerX + up * centerY + lightForward * minZ;
            Matrix4x4 shadowMatrix = BuildShadowSampleMatrix(nearOrigin, right, up, lightForward, PlayerShadowHalfExtent, PlayerShadowHalfExtent, depthSpan);

            playerShadowCmd.Clear();
            playerShadowCmd.SetRenderTarget(playerShadowRT, RenderBufferLoadAction.DontCare, RenderBufferStoreAction.Store);
            playerShadowCmd.SetViewport(new Rect(0, 0, PlayerShadowResolution, PlayerShadowResolution));
            playerShadowCmd.ClearRenderTarget(true, false, Color.clear);
            playerShadowCmd.SetGlobalMatrix(PropPlayerShadowMatrix, shadowMatrix);

            for (int i = 0; i < playerShadowDraws.Count; i++)
            {
                var draw = playerShadowDraws[i];
                if (draw.Mesh == null) continue;
                Vector3 c = draw.WorldBounds.center;
                if (Mathf.Abs(Vector3.Dot(c, right) - centerX) > cullExtent ||
                    Mathf.Abs(Vector3.Dot(c, up) - centerY) > cullExtent)
                    continue;
                playerShadowCmd.DrawMesh(draw.Mesh, draw.Matrix, shadowMat, 0, 1);
            }
            Graphics.ExecuteCommandBuffer(playerShadowCmd);

            Shader.SetGlobalFloat(PropPlayerShadowEnabled, 1f);
            Shader.SetGlobalMatrix(PropPlayerShadowMatrix, shadowMatrix);
            Shader.SetGlobalVector(PropPlayerShadowParams, new Vector4(1.5f * texelWorld, 0.015f / depthSpan + 2f / 65535f, 0f, 0f));
            Shader.SetGlobalTexture(PropPlayerShadowMap, playerShadowRT);
            playerShadowLastFrame = Time.frameCount;
            playerShadowLastCamera = camera;
        }

        IEnumerator BakeReflectionCubemapOnce()
        {
            // Wait one frame so active map environment, skybox, and geometry are settled.
            yield return null;
            if (!envBakeVisible || !IsLoaded || geometryRoot == null) { envBakeRoutine = null; yield break; }

            double start = Time.realtimeSinceStartupAsDouble;
            Vector3 probePos = ChooseReflectionProbePosition();

            RenderTextureFormat envFormat = SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBHalf)
                ? RenderTextureFormat.ARGBHalf
                : RenderTextureFormat.ARGB32;
            if (bakedEnvRT == null)
            {
                bakedEnvRT = new RenderTexture(BakedProbeResolution, BakedProbeResolution, 16, envFormat, RenderTextureReadWrite.Default);
                bakedEnvRT.name = "R26 Baked Environment Cubemap " + MapId;
                bakedEnvRT.dimension = TextureDimension.Cube;
                bakedEnvRT.useMipMap = true;
                bakedEnvRT.autoGenerateMips = false;
                bakedEnvRT.filterMode = FilterMode.Trilinear;
                bakedEnvRT.Create();
            }

            var camGo = new GameObject("R26 Cubemap Bake Camera");
            camGo.transform.position = probePos;
            var bakeCam = camGo.AddComponent<Camera>();
            bakeCam.enabled = false;
            bakeCam.cameraType = CameraType.Reflection;
            bakeCam.fieldOfView = 90f;
            bakeCam.aspect = 1f;
            bakeCam.nearClipPlane = 0.5f;
            bakeCam.farClipPlane = Mathf.Clamp(CameraFarDistance, 250f, 2000f);
            bakeCam.cullingMask = 1 << gameObject.layer;
            bakeCam.allowHDR = envFormat == RenderTextureFormat.ARGBHalf;
            bakeCam.allowMSAA = false;
            bakeCam.useOcclusionCulling = false;
            bakeCam.clearFlags = RenderSettings.skybox != null ? CameraClearFlags.Skybox : CameraClearFlags.SolidColor;
            bakeCam.backgroundColor = ResolveProbeBackgroundColor();

#if UNITY_6000_0_OR_NEWER
            var urpData = bakeCam.GetUniversalAdditionalCameraData();
            urpData.allowXRRendering = false;
            urpData.renderShadows = false;
            urpData.renderPostProcessing = false;
            urpData.requiresColorOption = CameraOverrideOption.Off;
            urpData.requiresDepthOption = CameraOverrideOption.Off;
#endif

            // Time-slice: render one 128x128 cubemap face per frame (6 frames total) to stay under Quest frame budget.
            // Temporarily suppress world env lookup during each face capture to avoid any recursive feedback.
            try
            {
                for (int face = 0; face < 6; face++)
                {
                    if (!envBakeVisible || !IsLoaded || bakedEnvRT == null) yield break;
                    Shader.SetGlobalFloat(PropWorldEnvEnabled, 0f);
                    bakeCam.RenderToCubemap(bakedEnvRT, 1 << face);
                    Shader.SetGlobalFloat(PropWorldEnvEnabled, R26MapVisualSettings.ReflectionsEnabled(R26MapVisualSettings.ReflectionAmount) ? 1f : 0f);
                    if (face < 5) yield return null;
                }
                if (envBakeVisible && bakedEnvRT != null)
                {
                    bakedEnvRT.GenerateMips();
                    RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
                    RenderSettings.customReflectionTexture = bakedEnvRT;
                    BakedReflectionReady = true;
                    ReflectionBakeMs = (float)((Time.realtimeSinceStartupAsDouble - start) * 1000.0);
                }
            }
            finally
            {
                if (envBakeVisible) RefreshEnvironmentVisuals();
                if (camGo != null) Destroy(camGo);
                envBakeRoutine = null;
            }
        }

        Vector3 ChooseReflectionProbePosition()
        {
            Vector3 forged;if(TryForgeReflectionProbe(out forged))return forged;
            if (MapId == R23MapCatalog.CyberBirdId)
            {
                // Place above street-level neon signage so the cubemap captures the full glowing
                // skyline and night horizon rather than sitting inches behind a single sign.
                Vector3 cyberBase = Spawn != Vector3.zero ? Spawn : WarmupSpawn;
                return cyberBase + Vector3.up * 18f;
            }
            if (MapId == R23MapCatalog.RangeId)
                return Spawn + Vector3.up * 5f;

            // Some community maps (e.g. Phantom) put WarmupSpawn in an isolated sky-pod hundreds
            // of metres above the arena; stay at Spawn whenever WarmupSpawn is far above it.
            Vector3 basePos = Spawn;
            if (WarmupSpawn != Vector3.zero && (basePos == Vector3.zero || Mathf.Abs(WarmupSpawn.y - basePos.y) <= 40f))
                basePos = WarmupSpawn;
            int mask = 1 << gameObject.layer;
            RaycastHit hit;
            if (Physics.Raycast(basePos + Vector3.up * 0.5f, Vector3.up, out hit, 12f, mask, QueryTriggerInteraction.Ignore))
                return basePos + Vector3.up * Mathf.Clamp(0.5f + hit.distance * 0.55f, 1.5f, 6f);
            return basePos + Vector3.up * 6f;
        }

        Color ResolveProbeBackgroundColor()
        {
            if (styleProfile != null && styleProfile.ClearColor != null && styleProfile.ClearColor.Length == 3)
                return new Color(styleProfile.ClearColor[0], styleProfile.ClearColor[1], styleProfile.ClearColor[2], 1f);
            if (MapId == R23MapCatalog.CyberBirdId)
                return new Color(0.028f, 0.063f, 0.122f, 1f);
            return new Color(0.616f, 0.714f, 0.776f, 1f);
        }

        Cubemap BuildInstantSkyCubemap()
        {
            Color zenith, horizon, nadir, sunColor;
            float sunGlow;
            if (styleProfile != null && styleProfile.SkyZenith != null && styleProfile.SkyHorizon != null && styleProfile.SkyNadir != null)
            {
                zenith = new Color(styleProfile.SkyZenith[0], styleProfile.SkyZenith[1], styleProfile.SkyZenith[2], 1f);
                horizon = new Color(styleProfile.SkyHorizon[0], styleProfile.SkyHorizon[1], styleProfile.SkyHorizon[2], 1f);
                nadir = new Color(styleProfile.SkyNadir[0], styleProfile.SkyNadir[1], styleProfile.SkyNadir[2], 1f);
                sunColor = new Color(styleProfile.SunColor[0], styleProfile.SunColor[1], styleProfile.SunColor[2], 1f);
                sunGlow = Mathf.Max(0.15f, styleProfile.SunGlow);
            }
            else if (archiveEnvironment != null)
            {
                zenith = R24ArchiveEnvironment.GlacierZenith;
                horizon = R24ArchiveEnvironment.GlacierHorizon;
                nadir = R24ArchiveEnvironment.GlacierNadir;
                sunColor = R24ArchiveEnvironment.GlacierSun;
                sunGlow = R24ArchiveEnvironment.GlacierGlow;
            }
            else if (MapId == R23MapCatalog.CyberBirdId)
            {
                zenith = new Color(0.05f, 0.10f, 0.19f, 1f);
                horizon = new Color(0.18f, 0.30f, 0.42f, 1f);
                nadir = new Color(0.06f, 0.10f, 0.16f, 1f);
                sunColor = new Color(0.60f, 0.78f, 0.93f, 1f);
                sunGlow = 0.25f;
            }
            else if (MapId == R23MapCatalog.RangeId || MapId == R23MapCatalog.ValleyId)
            {
                zenith = new Color(0.28f, 0.48f, 0.76f, 1f);
                horizon = new Color(0.72f, 0.78f, 0.84f, 1f);
                nadir = new Color(0.26f, 0.28f, 0.30f, 1f);
                sunColor = new Color(1.0f, 0.94f, 0.84f, 1f);
                sunGlow = 0.35f;
            }
            else
            {
                zenith = new Color(0.45f, 0.62f, 0.78f, 1f);
                horizon = new Color(0.64f, 0.74f, 0.81f, 1f);
                nadir = new Color(0.32f, 0.36f, 0.39f, 1f);
                sunColor = Color.white;
                sunGlow = 0.25f;
            }

            Vector3 toSun = RenderSettings.sun != null ? -RenderSettings.sun.transform.forward : -ResolveBakedLightForward();
            const int size = 16;
            var cube = new Cubemap(size, TextureFormat.RGBA32, true);
            cube.name = "R26 Instant Sky Reflection " + MapId;
            var pixels = new Color[size * size];

            CubemapFace[] faces = new CubemapFace[]
            {
                CubemapFace.PositiveX, CubemapFace.NegativeX,
                CubemapFace.PositiveY, CubemapFace.NegativeY,
                CubemapFace.PositiveZ, CubemapFace.NegativeZ
            };
            for (int f = 0; f < faces.Length; f++)
            {
                CubemapFace face = faces[f];
                for (int y = 0; y < size; y++)
                {
                    float v = 2f * ((y + 0.5f) / size) - 1f;
                    for (int x = 0; x < size; x++)
                    {
                        float u = 2f * ((x + 0.5f) / size) - 1f;
                        Vector3 d = CubemapDirection(face, u, -v).normalized;
                        Color c = d.y >= 0f
                            ? Color.Lerp(horizon, zenith, Mathf.SmoothStep(0f, 1f, Mathf.Pow(d.y, 0.65f)))
                            : Color.Lerp(horizon, nadir, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(-d.y * 2.2f)));
                        float sunDot = Mathf.Clamp01(Vector3.Dot(d, toSun));
                        float lobe = sunDot * sunDot; lobe *= lobe; lobe *= lobe;
                        c += sunColor * (lobe * sunGlow * 0.65f);
                        c.a = 1f;
                        pixels[y * size + x] = c;
                    }
                }
                cube.SetPixels(pixels, face);
            }
            cube.Apply(true, true);
            return cube;
        }

        static Vector3 CubemapDirection(CubemapFace face, float u, float v)
        {
            switch (face)
            {
                case CubemapFace.PositiveX: return new Vector3(1f, v, -u);
                case CubemapFace.NegativeX: return new Vector3(-1f, v, u);
                case CubemapFace.PositiveY: return new Vector3(u, 1f, -v);
                case CubemapFace.NegativeY: return new Vector3(u, -1f, v);
                case CubemapFace.PositiveZ: return new Vector3(u, v, 1f);
                default: return new Vector3(-u, v, -1f);
            }
        }

        void DisposeEnvironmentBake()
        {
            SetEnvironmentBakeVisible(false);
            SetDynamicPlayerShadowsActive(false);
            if (playerShadowCmd != null) { playerShadowCmd.Release(); playerShadowCmd = null; }
            if (playerShadowRT != null) { playerShadowRT.Release(); Destroy(playerShadowRT); playerShadowRT = null; }
            if (bakedDepthMaterial != null) { Destroy(bakedDepthMaterial); bakedDepthMaterial = null; }
            if (bakedShadowRT != null) { bakedShadowRT.Release(); Destroy(bakedShadowRT); bakedShadowRT = null; }
            if (bakedEnvRT != null) { bakedEnvRT.Release(); Destroy(bakedEnvRT); bakedEnvRT = null; }
            if (instantSkyCubemap != null) { Destroy(instantSkyCubemap); instantSkyCubemap = null; }
            BakedShadowsReady = false;
            BakedReflectionReady = false;
            ShadowBakeMs = 0f;
            ReflectionBakeMs = 0f;
            ShadowTexelMetres = 0f;
            ShadowCasterCount = 0;
        }
    }
}
