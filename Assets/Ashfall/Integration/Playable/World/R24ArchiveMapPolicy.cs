using System;
namespace Ashfall.Integration.Playable.World
{
    // Frozen R6 archive_map1003.gd:238. These are the only source Magnum maps.
    public static class R24ArchiveMapPolicy
    {
        public static bool MagnumOnly(string mapId)
        {return String.Equals(mapId,"archive:legacy-map-066",StringComparison.Ordinal)||String.Equals(mapId,"archive:legacy-map-065",StringComparison.Ordinal);}
    }
}
