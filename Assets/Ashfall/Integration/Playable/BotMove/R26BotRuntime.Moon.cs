#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    // THE GREEN ROOM's moon takes bots along (Speed/Moon/SpeedMoon.cs calls this right after it moved).
    public sealed partial class R26BotRuntime
    {
        internal int RideMoon(SpeedMoon moon)
        {
            int riders = 0; Vector3 step = moon.Moved; if (step == Vector3.zero) return 0;
            for (int i = 0; i < bots.Count; i++)
            {
                var b = bots[i].Body; if (b == null || !b.Grounded || !moon.Under(R26BotWorldUnity.U(b.Feet) + step, .30f)) continue;
                b.Feet += R26BotWorldUnity.V(step); riders++;
            }
            return riders;
        }
    }
}
#endif
