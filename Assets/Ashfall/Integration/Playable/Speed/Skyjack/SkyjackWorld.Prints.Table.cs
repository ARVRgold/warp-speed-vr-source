#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // Written by tools/speed-tracks/soundhole_art.py --install: where each picture lies on Resources/SoundholePrints.png (pixels, from below).
    internal sealed partial class SkyjackWorld
    {
        const float PrintSheet = 4096;
        static readonly Dictionary<string, Rect> PrintAt = new Dictionary<string, Rect>
        {
            { "cone_a", new Rect(2312, 2120, 496, 496) },
            { "cone_b", new Rect(2824, 2120, 496, 496) },
            { "cone_c", new Rect(3336, 2120, 496, 496) },
            { "drum", new Rect(3080, 3080, 1008, 1008) },
            { "eye_a", new Rect(3336, 1608, 496, 496) },
            { "eye_b", new Rect(2824, 1608, 496, 496) },
            { "flames", new Rect(1544, 840, 1008, 240) },
            { "floor", new Rect(8, 2632, 1008, 1456) },
            { "grin", new Rect(3080, 2632, 1008, 432) },
            { "inlay_bat", new Rect(3848, 2376, 240, 240) },
            { "inlay_bolt", new Rect(3848, 2120, 240, 240) },
            { "inlay_eye", new Rect(3848, 1864, 240, 240) },
            { "inlay_ghost", new Rect(3848, 1608, 240, 240) },
            { "inlay_heart", new Rect(1544, 1608, 240, 240) },
            { "inlay_moon", new Rect(1800, 1608, 240, 240) },
            { "inlay_skull", new Rect(2056, 1608, 240, 240) },
            { "inlay_star", new Rect(2568, 840, 240, 240) },
            { "lid", new Rect(1032, 2696, 2032, 1392) },
            { "lips", new Rect(1544, 1864, 752, 752) },
            { "singer_0", new Rect(2312, 1608, 496, 496) },
            { "singer_1", new Rect(8, 1096, 496, 496) },
            { "singer_2", new Rect(520, 1096, 496, 496) },
            { "singer_3", new Rect(1032, 1096, 496, 496) },
            { "singer_4", new Rect(1544, 1096, 496, 496) },
            { "singer_5", new Rect(2056, 1096, 496, 496) },
            { "singer_6", new Rect(2568, 1096, 496, 496) },
            { "singer_7", new Rect(3080, 1096, 496, 496) },
            { "siren", new Rect(1032, 1608, 496, 1008) },
            { "soundmouth", new Rect(8, 1608, 1008, 1008) },
            { "swallowed_boot", new Rect(3592, 1096, 496, 496) },
            { "swallowed_fish", new Rect(8, 584, 496, 496) },
            { "swallowed_guitar", new Rect(520, 584, 496, 496) },
            { "swallowed_pilot", new Rect(1032, 584, 496, 496) },
        };
    }
}
#endif
