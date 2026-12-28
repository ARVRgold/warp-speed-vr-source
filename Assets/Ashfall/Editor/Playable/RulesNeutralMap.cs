#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable;

namespace Ashfall.Editor.Playable
{
    // Rules agent (0.2.0): the one neutral fixture map for editor smokes. Range was the old neutral map; it no longer
    // ships (only forge maps do, and only they are map choices). QUARRY LIGHT is the plainest shipped forge map: compact,
    // low, 69 boxes, spawns within ~4 m of one height, 2 pads and 2 stations. Change the choice here and nowhere else.
    public static class RulesNeutralMap
    {
        public const string Id = "forge:demo-arena";
        public const string Title = "QUARRY LIGHT";
        // Direct (non-menu) load, the old loop.SelectMap("range", play).
        public static void Select(R23PlayableLoop loop, bool play) { loop.SelectMap(Id, play); }
    }
}
#endif
