#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Input
{
    /// <summary>0.4.1: the wheel shows every gun as it looks now, in the skin it wears: its real model, drawn once per gun and skin and kept.</summary>
    public sealed partial class R23WeaponWheel
    {
        /// <summary>Who else has a real picture for an id: the things of THE PIT (PitPictures). null: nobody.</summary>
        public static Func<string, Texture> Things;
        /// <summary>How many slots show a real picture now, and how many a drawn icon (for tests).</summary>
        public int RealPictures { get; private set; } public int DrawnIcons { get; private set; }
        bool watching, stale; static Shader pictureShader;

        static Texture RealPicture(string id)
        {
            var thing = Things == null ? null : Things(id); if (thing != null) return thing;
            return R26WeaponSkins.IsSkinnable(id) ? R26WeaponSkinThumbnails.Cut(id, R26WeaponSkins.Effective(id)) : null;
        }
        void Watch() { if (watching) return; watching = true; R26WeaponSkins.Changed += Stale; R26WeaponSkinThumbnails.Changed += Stale; }
        void Unwatch() { if (!watching) return; watching = false; R26WeaponSkins.Changed -= Stale; R26WeaponSkinThumbnails.Changed -= Stale; }
        void Stale() { stale = true; }
        void Refresh() { if (!stale || !Ready) return; stale = false; UpdateSlots(); UpdateHighlight(); }

        bool PutPicture(Transform card, string id, int stars)
        {
            var picture = RealPicture(id); if (picture == null) return false;
            if (pictureShader == null) pictureShader = Resources.Load<Shader>("R41WheelPicture"); if (pictureShader == null) return false;
            var mat = new Material(pictureShader) { renderQueue = 4124 }; owned.Add(mat); mat.SetTexture("_IconTex", picture); mat.SetColor("_Rim", stars > 1 && R23InventoryPresentation.Tiered(id) ? Hex(R23InventoryPresentation.RarityColor(stars)) : ZineTheme.Toner);
            // The quad reaches 4 % over the picture on every side, so the line round the gun is never cut.
            const float over = .04f; float wide = Things != null && Things(id) == picture ? .222f : .186f; float high = wide * picture.height / picture.width; var mesh = Quad(wide * (1 + over * 2), high * (1 + over * 2)); mesh.uv = new[] { new Vector2(-over, -over), new Vector2(1 + over, -over), new Vector2(1 + over, 1 + over), new Vector2(-over, 1 + over) };
            Shape("Real picture " + id, mesh, mat, card).localPosition = new Vector3(0, 0, -.022f); return true;
        }
    }
}
#endif
