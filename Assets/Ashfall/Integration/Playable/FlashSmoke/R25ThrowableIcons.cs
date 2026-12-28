#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.FlashSmoke
{
    internal static class R25ThrowableIcons
    {
        static byte[] flash, smoke;

        internal static byte[] Read(string kind)
        {
            if (kind == "flash") return flash ??= Load(kind);
            if (kind == "smoke") return smoke ??= Load(kind);
            return null;
        }

        static byte[] Load(string kind)
        {
            var asset = Resources.Load<TextAsset>("R242Inventory/" + kind);
            if (asset == null) return null;
            var png = asset.bytes;
            Resources.UnloadAsset(asset);
            return png;
        }
    }
}
#endif
