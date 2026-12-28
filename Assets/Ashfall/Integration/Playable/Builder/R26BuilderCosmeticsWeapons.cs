#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Builder;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public static partial class R26WeaponSkins
    {
        sealed class BuilderWeaponPaint
        {
            public Material Surface;
            public int ColorProperty;
        }

        static readonly string[] BuilderBladeProfiles = { "knife", "katana", "excalibur", "cyberblade" };
        static readonly Dictionary<string, (int Index, Color Tint)> builderWeaponTints = new Dictionary<string, (int, Color)>(StringComparer.Ordinal);
        static readonly List<string> changedBuilderWeaponProfiles = new List<string>();
        static readonly Dictionary<(string Profile, Material Source), BuilderWeaponPaint> builderWeaponPaints = new Dictionary<(string, Material), BuilderWeaponPaint>();
        static readonly Dictionary<Material, Material> builderWeaponSources = new Dictionary<Material, Material>();
        static readonly HashSet<Material> builderLegacyGrappleMaterials = new HashSet<Material>();
        static readonly List<(string Profile, Material Source)> deadBuilderWeaponPaints = new List<(string, Material)>();
        static readonly int BuilderWeaponBaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int BuilderWeaponColor = Shader.PropertyToID("_Color");

        static bool TryBuilderArtProfile(string art, out string profile)
        {
            if (ArtProfile.TryGetValue(art, out profile)) return true;
            if (Array.IndexOf(BuilderBladeProfiles, art) < 0) return false;
            profile = art;
            return true;
        }

        internal static void RefreshBuilderWeaponTints()
        {
            changedBuilderWeaponProfiles.Clear();
            foreach (var profile in Profiles) ReadBuilderWeaponTint(profile);
            foreach (var profile in BuilderBladeProfiles) ReadBuilderWeaponTint(profile);
            if (changedBuilderWeaponProfiles.Count == 0) return;

            foreach (var pair in builderWeaponPaints)
            {
                if (pair.Key.Source == null || !changedBuilderWeaponProfiles.Contains(pair.Key.Profile)) continue;
                var tint = builderWeaponTints.TryGetValue(pair.Key.Profile, out var choice) ? choice.Tint : Color.white;
                SetBuilderWeaponPaint(pair.Value, pair.Key.Source, tint);
            }

            // The skin registry already owns copy discovery. Include inactive copies and magazine art on a choice change.
            Discover(true);
            foreach (var profile in changedBuilderWeaponProfiles)
                if (byProfile.TryGetValue(profile, out var parts))
                    foreach (var entry in parts)
                        if (Loaded) Apply(entry); else ApplyBuilderOriginal(entry);
        }

        static void ReadBuilderWeaponTint(string profile)
        {
            int index = R26BuilderCosmetics.WeaponColor(profile);
            bool tinted = builderWeaponTints.TryGetValue(profile, out var old);
            if (index == (tinted ? old.Index : -1)) return;
            if (index < 0) builderWeaponTints.Remove(profile);
            else builderWeaponTints[profile] = (index, R26BuilderCosmetics.WeaponTint(profile));
            changedBuilderWeaponProfiles.Add(profile);
        }

        static Material BuilderWeaponSource(Material material)
        {
            var source = R26PickupDimming.SourceOf(material);
            return source != null && builderWeaponSources.TryGetValue(source, out var untinted) ? untinted : source;
        }

        static Material BuilderWeaponSurface(string profile, Material source, bool dimmed)
        {
            if (source == null) return null;
            if (builderWeaponTints.TryGetValue(profile, out var choice) && choice.Tint != Color.white)
            {
                if (!builderWeaponPaints.TryGetValue((profile, source), out var paint))
                {
                    int color = source.HasProperty(BuilderWeaponBaseColor) ? BuilderWeaponBaseColor : BuilderWeaponColor;
                    if (!source.HasProperty(color)) return dimmed ? R26PickupDimming.DimmedOf(source) : source;
                    var material = new Material(source) { name = source.name + " / Builder " + profile, hideFlags = HideFlags.DontSave };
                    paint = new BuilderWeaponPaint { Surface = material, ColorProperty = color };
                    builderWeaponPaints.Add((profile, source), paint);
                    builderWeaponSources.Add(material, source);
                    SetBuilderWeaponPaint(paint, source, choice.Tint);
                }
                source = paint.Surface;
            }
            return dimmed ? R26PickupDimming.DimmedOf(source) : source;
        }

        static void SetBuilderWeaponPaint(BuilderWeaponPaint paint, Material source, Color tint)
        {
            R26BuilderCosmeticsView.MultiplyBaseColor(paint.Surface, source, paint.ColorProperty, tint);
            R26PickupDimming.RefreshBuilderColor(paint.Surface);
        }

        static void ApplyBuilderOriginal(Entry entry)
        {
            if (entry.Renderer == null || entry.OriginalMaterial == null) return;
            var current = entry.Renderer.sharedMaterial;
            var source = BuilderWeaponSource(current);
            if (source != entry.OriginalMaterial) return;
            var next = BuilderWeaponSurface(entry.Profile, source, R26PickupDimming.SourceOf(current) != current);
            if (current != next) entry.Renderer.sharedMaterial = next;
        }

        static void BindBuilderWeaponTextures(string profile, Material source, Texture albedo, Texture surface)
        {
            if (!builderWeaponPaints.TryGetValue((profile, source), out var paint)) return;
            paint.Surface.SetTexture(AlbedoId, albedo);
            paint.Surface.SetTexture(SurfaceId, surface);
            var dimmed = R26PickupDimming.DimmedOf(paint.Surface);
            dimmed.SetTexture(AlbedoId, albedo);
            dimmed.SetTexture(SurfaceId, surface);
        }

        static void PruneBuilderWeaponPaints()
        {
            foreach (var key in builderWeaponPaints.Keys)
                if (key.Source == null) deadBuilderWeaponPaints.Add(key);
            foreach (var key in deadBuilderWeaponPaints)
            {
                var paint = builderWeaponPaints[key];
                builderWeaponPaints.Remove(key);
                builderWeaponSources.Remove(paint.Surface);
                R26PickupDimming.ReleaseSource(paint.Surface);
                Destroy(paint.Surface);
            }
            deadBuilderWeaponPaints.Clear();
            builderLegacyGrappleMaterials.RemoveWhere(material => material == null);
        }

        internal static void RegisterBuilderWeaponCopies(Transform root)
        {
            if (builderWeaponTints.Count == 0 && builderLegacyGrappleMaterials.Count == 0) return;
            foreach (var filter in root.GetComponentsInChildren<MeshFilter>(true))
            {
                Consider(filter);
                // The legacy grapple shares Unity primitive meshes with unrelated objects. Its
                // launcher-owned materials identify those parts inside a known weapon copy.
                if (builderLegacyGrappleMaterials.Count == 0 || byFilter.ContainsKey(filter) ||
                    !filter.TryGetComponent<MeshRenderer>(out var renderer)) continue;
                var source = BuilderWeaponSource(renderer.sharedMaterial);
                if (!builderLegacyGrappleMaterials.Contains(source)) continue;
                var entry = new Entry { Filter = filter, Renderer = renderer, Key = "grapple#legacy-pickup", Profile = "grapple",
                    Original = filter.sharedMesh, OriginalMaterial = source, Copy = true };
                Add(entry);
                ApplyBuilderOriginal(entry);
            }
        }

        internal static void RegisterBuilderWeaponCopy(MeshRenderer source, MeshRenderer copy, bool useDefault = false)
        {
            var filter = copy.GetComponent<MeshFilter>();
            if (!byFilter.TryGetValue(source.GetComponent<MeshFilter>(), out var part)) return;
            var entry = new Entry {
                Filter = filter, Renderer = copy, Key = part.Key, Profile = part.Profile,
                Original = part.Original, OriginalMaterial = part.OriginalMaterial, Copy = true, UseDefault = useDefault
            };
            Add(entry);
            if (Loaded) Apply(entry); else ApplyBuilderOriginal(entry);
        }

        internal static void RegisterBuilderGrapple(Transform root)
        {
            foreach (Transform child in root)
            {
                var filter = child.GetComponent<MeshFilter>();
                var renderer = child.GetComponent<MeshRenderer>();
                if (filter == null || renderer == null || filter.sharedMesh == null) continue;
                if (MatchCode(child, out var art, out var index))
                {
                    var source = BuilderWeaponSource(renderer.sharedMaterial);
                    if (source != null) builderLegacyGrappleMaterials.Add(source);
                    RegisterCode(art, index, filter, renderer);
                }
                else Register("grapple", 100 + child.GetSiblingIndex(), filter, renderer);
            }
        }
    }
}
#endif
