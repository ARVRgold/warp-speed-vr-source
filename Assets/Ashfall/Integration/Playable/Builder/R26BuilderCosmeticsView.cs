#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    public sealed class R26BuilderCosmeticsView : MonoBehaviour
    {
        // Preserve the four Builder UI levels exactly, with intermediate levels for saved values.
        static readonly float[] StrengthLevels = { .125f, .3f, .425f, .6f, .725f, .85f, .925f, 1f };
        R23PlayableLoop loop;
        public static R26BuilderCosmeticsView Instance { get; private set; }
        internal static byte PresenceOutfitTint { get; private set; }

        public static R26BuilderCosmeticsView Ensure(R23PlayableLoop loop)
        {
            if (Instance != null || loop == null) return Instance;
            Instance = loop.gameObject.AddComponent<R26BuilderCosmeticsView>();
            Instance.loop = loop;
            R26BuilderCosmetics.Changed += Instance.ApplyChoices;
            Instance.ApplyChoices();
            return Instance;
        }

        void ApplyChoices()
        {
            PresenceOutfitTint = PackOutfit(R26BuilderCosmetics.OutfitColor, R26BuilderCosmetics.OutfitStrength);
            R26WeaponSkins.RefreshBuilderWeaponTints();
        }

        internal static byte PackOutfit(int color, float strength)
        {
            if (color < 0 || color >= R26BuilderRules.PaletteCount || !(strength > .001f)) return 0;
            int level = 0;
            while (level < StrengthLevels.Length - 1 && strength >= (StrengthLevels[level] + StrengthLevels[level + 1]) * .5f) level++;
            return (byte)((level << 5) | (color + 1));
        }

        internal static Color OutfitMultiplier(byte packed)
        {
            if (packed == 0) return Color.white;
            return Color.Lerp(Color.white, R26BuilderRules.PaletteColor((packed & 31) - 1), StrengthLevels[packed >> 5]);
        }

        internal static byte ReadRemoteOutfit(R24LanRemoteAvatar avatar)
        {
            var lobby = Instance == null ? null : Instance.loop.LanSession?.Lobby;
            return avatar != null && lobby != null && lobby.TryReadPresence(avatar.Actor, out var snapshot) ? snapshot.OutfitTint : (byte)0;
        }

        internal static void RemoteOutfitChanged(R24LanLobby lobby, string actor, byte packed)
        {
            if (Instance == null || Instance.loop.LanSession?.Lobby != lobby) return;
            if (Instance.loop.LanSession.TryReadRemoteAvatar(actor, out var avatar) && avatar != null && avatar.Appearance != null)
                avatar.Appearance.SetBuilderOutfitTint(OutfitMultiplier(packed));
        }

        void OnDestroy()
        {
            R26BuilderCosmetics.Changed -= ApplyChoices;
            if (Instance != this) return;
            Instance = null;
            PresenceOutfitTint = 0;
        }

        internal static void MultiplyBaseColor(Material target, Material source, int property, Color tint)
        {
            var value = source.GetVector(property);
            if (QualitySettings.activeColorSpace == ColorSpace.Linear) tint = tint.linear;
            target.SetVector(property, new Vector4(value.x * tint.r, value.y * tint.g, value.z * tint.b, value.w));
        }
    }
}
#endif
