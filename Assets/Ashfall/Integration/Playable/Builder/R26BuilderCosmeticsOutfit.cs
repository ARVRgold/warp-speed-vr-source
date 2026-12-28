#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Builder;
using UnityEngine;

namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        static readonly int BuilderOutfitBaseColor = Shader.PropertyToID("_BaseColor");
        readonly Dictionary<Material, Material> builderOutfitMaterials = new Dictionary<Material, Material>();
        Color builderOutfitTint = Color.white;

        void BindLocalBuilderOutfit()
        {
            R26BuilderCosmetics.Changed += RefreshLocalBuilderOutfit;
            RefreshLocalBuilderOutfit();
        }

        void RefreshLocalBuilderOutfit() { SetBuilderOutfitTint(R26BuilderCosmetics.OutfitTint); }

        internal void SetBuilderOutfitTint(Color tint)
        {
            if (builderOutfitTint == tint) return;
            builderOutfitTint = tint;
            if (current == null) return;
            ApplyBuilderOutfit();
            PublishGlove(CurrentGloveMaterial);
        }

        Material BuilderOutfitMaterial(Material source)
        {
            if (builderOutfitTint == Color.white || source == null || !source.HasProperty(BuilderOutfitBaseColor)) return source;
            if (!builderOutfitMaterials.TryGetValue(source, out var tinted))
            {
                tinted = new Material(source) { name = source.name + " / Builder outfit", hideFlags = HideFlags.DontSave };
                R26BuilderCosmeticsView.MultiplyBaseColor(tinted, source, BuilderOutfitBaseColor, builderOutfitTint);
                builderOutfitMaterials.Add(source, tinted);
            }
            return tinted;
        }

        Material BuilderArmFallback(Material source)
        {
            return source != null && builderOutfitMaterials.TryGetValue(source, out var tinted) ? tinted : source;
        }

        void ApplyBuilderOutfit()
        {
            if (builderOutfitTint == Color.white && builderOutfitMaterials.Count == 0) return;
            ReleaseBuilderOutfitMaterials();
            // Read source materials from the kit, since an active ghost may own the live slots.
            var bodyMaterials = new Dictionary<Mesh, Material>();
            foreach (var part in current.Kit.Parts)
                if (part.Label != "AvatarHead" && part.Mesh != null) bodyMaterials[part.Mesh] = part.Material;
            foreach (var filter in current.Root.GetComponentsInChildren<MeshFilter>(true))
                if (filter.sharedMesh != null && bodyMaterials.TryGetValue(filter.sharedMesh, out var source) &&
                    source != null && source.HasProperty(BuilderOutfitBaseColor))
                {
                    var renderer=WornRenderer(filter);
                    if(renderer!=null)renderer.sharedMaterial=BuilderOutfitMaterial(source);
                }

            bool baked = armBands != null && armBands.Ready && armBands.Material != null;
            for (int i = 0; i < armRenderers.Length; i++)
                if (armRenderers[i] != null)
                {
                    armBandMaterial = baked ? armBands.Material : armSleeveMaterial[i];
                    armRenderers[i].sharedMaterials = new[] { BuilderOutfitMaterial(armBandMaterial), CurrentGloveMaterial };
                }
            for (int i = 0; i < packWristRenderers.Length; i++)
                if (packWristRenderers[i] != null) packWristRenderers[i].sharedMaterial = CurrentGloveMaterial;
        }

        void ReleaseBuilderOutfitMaterials()
        {
            foreach (var material in builderOutfitMaterials.Values) if (material != null) Destroy(material);
            builderOutfitMaterials.Clear();
        }

        void TintBuilderRagdoll(R26DeathRagdoll corpse, Transform corpseHead)
        {
            if (builderOutfitTint == Color.white) return;
            var kit = current.Kit;
            kit.References++;
            corpse.ReleaseBuilderOutfitKit = () => ReleaseKit(kit);
            var copies = new Dictionary<Material, Material>();
            foreach (var renderer in corpse.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (renderer.transform.IsChildOf(corpseHead)) continue;
                var slots = renderer.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < slots.Length; i++)
                {
                    var source = slots[i];
                    if (source == null || !source.HasProperty(BuilderOutfitBaseColor)) continue;
                    if (!copies.TryGetValue(source, out var tinted))
                    {
                        tinted = new Material(source) { name = source.name + " / Builder corpse", hideFlags = HideFlags.DontSave };
                        R26BuilderCosmeticsView.MultiplyBaseColor(tinted, source, BuilderOutfitBaseColor, builderOutfitTint);
                        copies.Add(source, tinted);
                        corpse.OwnBuilderOutfitMaterial(tinted);
                    }
                    slots[i] = tinted;
                    changed = true;
                }
                if (changed) renderer.sharedMaterials = slots;
            }
        }

        internal void InspectBuilderOutfit(out int bodySlots, out int gloveSlots, out int headSlots, out bool originals)
        {
            bodySlots = gloveSlots = headSlots = 0;
            originals = false;
            if (current == null) return;
            var headRoot = current.Parts["AvatarHead"];
            var sourceMaterials = new Dictionary<Mesh, Material>();
            foreach (var part in current.Kit.Parts) sourceMaterials[part.Mesh] = part.Material;
            bool originalBody = true;
            foreach (var renderer in current.Root.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (renderer.TryGetComponent<MeshFilter>(out var filter) && filter.sharedMesh != null &&
                    sourceMaterials.TryGetValue(filter.sharedMesh, out var source) && renderer.sharedMaterial != source)
                    originalBody = false;
                foreach (var material in renderer.sharedMaterials)
                    if (material != null && material.name.EndsWith(" / Builder outfit", System.StringComparison.Ordinal))
                    {
                        if (renderer.transform.IsChildOf(headRoot)) headSlots++;
                        else bodySlots++;
                    }
            }
            var gloveMaterial = CurrentGloveMaterial;
            // The local art lives under the gameplay's articulated-glove roots; preview and remote art
            // use the appearance's own hand roots.
            var loop = GetComponentInParent<R23PlayableLoop>();
            var leftArt = !RemoteMode && !PreviewMode && loop != null ? loop.Gameplay.SourceLeftGloveRoot : left;
            var rightArt = !RemoteMode && !PreviewMode && loop != null ? loop.Gameplay.SourceRightGloveRoot : right;
            int originalGloves = 0;
            bool originalHands = true;
            foreach (var hand in new[] { leftArt, rightArt })
                if (hand != null)
                    foreach (var renderer in hand.GetComponentsInChildren<MeshRenderer>(true))
                    {
                        if (!renderer.enabled) continue;
                        if (renderer.sharedMaterial == current.GloveMaterial) originalGloves++;
                        else
                        {
                            originalHands = false;
                            if (renderer.sharedMaterial == gloveMaterial) gloveSlots++;
                        }
                    }
            originals = originalBody && originalHands && originalGloves > 0 && bodySlots == 0 && headSlots == 0;
        }
    }
}
#endif
