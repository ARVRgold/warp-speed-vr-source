#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        static void AppendCatalogVehicles(List<CatalogCard> cards)
        {
            cards.Add(new CatalogCard{Kind="vehicle",Value="tank",Label="SPAWN TANK"});
            cards.Add(new CatalogCard{Kind="vehicle",Value="helicopter",Label="SPAWN HELICOPTER"});
            cards.Add(new CatalogCard{Kind="vehicle",Value="hoverbike",Label="SPAWN BIKE"});
        }
    }
}
#endif
