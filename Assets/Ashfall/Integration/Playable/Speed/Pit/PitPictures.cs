#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Input;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>0.4.1: what you carry in THE PIT, as the wheel shows it: the thing's own model, drawn once and kept (205 KB each).</summary>
    internal static class PitPictures
    {
        static readonly Dictionary<string, RenderTexture> made = new Dictionary<string, RenderTexture>(StringComparer.Ordinal); static Camera eye;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Hook() { R23WeaponWheel.Things = Of; }

        internal static Texture Of(string id)
        {
            if (id == null || Array.IndexOf(PitTool.Kinds, id) < 0) return null; var stage = UnityEngine.Object.FindAnyObjectByType<PitStage>(); if (stage == null || stage.Run == null) return null;
            RenderTexture had; if (made.TryGetValue(id, out had) && had != null && had.IsCreated()) return had; var model = stage.Run.Prop(id); return model == null ? null : Draw(id, model);
        }
        internal static Texture Draw(string id, PitModel model)
        {
            const int layer = R26WeaponSkinThumbnails.PictureLayer, w = R26WeaponSkinThumbnails.CutWidth, h = R26WeaponSkinThumbnails.CutHeight; PitRig rig = null; RenderTexture work = null;
            try
            {
                if (eye == null)
                {
                    var go = new GameObject("Pit picture camera") { hideFlags = HideFlags.HideAndDontSave }; UnityEngine.Object.DontDestroyOnLoad(go); eye = go.AddComponent<Camera>(); eye.enabled = false; eye.cullingMask = 1 << layer; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = Color.clear; eye.stereoTargetEye = StereoTargetEyeMask.None; eye.allowHDR = false; eye.allowMSAA = true; eye.orthographic = true;
                    var data = eye.GetUniversalAdditionalCameraData(); data.allowXRRendering = false; data.renderPostProcessing = false; data.renderShadows = false; data.requiresDepthTexture = false; data.requiresColorTexture = false;
                }
                rig = new PitRig(model, null, "Picture " + id) { Light = Color.white }; rig.Root.gameObject.layer = layer; rig.Root.position = new Vector3(0, 4200, 0); rig.Step(.02f);
                // Along the longest side of the thing: that lies across the card, tilted a little, with its broad side to the eye. The umbrella is modeled open and carried shut.
                var box = id == "brolly" ? new Bounds(new Vector3(0, .384f, .01f), new Vector3(.17f, 1.07f, .17f)) : model.Mesh.bounds; var size = box.size; var turn = size.y > size.x && size.y > size.z ? new Vector3(-75, size.z > size.x * 1.5f ? 72 : 18, 0) : size.z > size.x ? new Vector3(0, 90, 8) : new Vector3(0, 0, 8);
                rig.Root.rotation = Quaternion.Euler(0, 0, turn.x) * Quaternion.Euler(turn.z, turn.y, 0); var bounds = new Bounds(); bool first = true;
                for (int i = 0; i < 8; i++) { var q = rig.Root.TransformPoint(box.center + Vector3.Scale(box.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1))); if (first) { bounds = new Bounds(q, Vector3.zero); first = false; } else bounds.Encapsulate(q); }
                eye.aspect = (float)w / h; eye.orthographicSize = Mathf.Max(.01f, Mathf.Max(bounds.extents.x / eye.aspect, bounds.extents.y) * 1.08f); eye.transform.SetPositionAndRotation(bounds.center - Vector3.forward * (bounds.extents.z + 1), Quaternion.identity); eye.nearClipPlane = .1f; eye.farClipPlane = bounds.size.z + 3;
                var target = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32) { name = "Pit picture " + id, hideFlags = HideFlags.DontSave }; if (!target.Create()) return null; work = RenderTexture.GetTemporary(new RenderTextureDescriptor(w, h, RenderTextureFormat.ARGB32, 24) { msaaSamples = 4, sRGB = target.sRGB });
                eye.targetTexture = work; eye.Render(); Graphics.Blit(work, target); made[id] = target; return target;
            }
            catch (Exception e) { Debug.LogWarning("PIT picture " + id + ": " + e.Message); return null; }
            finally { if (eye != null) eye.targetTexture = null; if (work != null) RenderTexture.ReleaseTemporary(work); if (rig != null) { rig.Root.gameObject.SetActive(false); rig.Dispose(); } /* it is gone only at the end of the frame: the next picture must not show it */ }
        }
    }
}
#endif
