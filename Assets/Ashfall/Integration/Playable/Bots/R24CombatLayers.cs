#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Bots
{
    /// <summary>The physics layer of everybody who can be shot, and what it touches: the world and each other, never the player's own body.</summary>
    public static class R24CombatLayers
    {
        public const int Combat = 24;
        public static void Apply() { for (int layer = 0; layer < 32; layer++) Physics.IgnoreLayerCollision(Combat, layer, layer != 0 && layer != 8 && layer != Combat); }
    }

    /// <summary>The layer of loose bodies on the floor, and the mask for every question about the world that must not hit one.</summary>
    public static class R24RagdollRules
    {
        public const int ColliderLayer = 26, GameplayQueryMask = ~(1 << ColliderLayer), WorldMask = (1 << 0) | (1 << 8);
    }
}
#endif
