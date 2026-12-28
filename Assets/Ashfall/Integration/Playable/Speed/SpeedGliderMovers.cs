#if UNITY_6000_0_OR_NEWER
// Written by tools/speed-gliders/build_pit_gliders.py --install from the gliders' own files: change them there, not here.
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>The gliders of the characters of THE PIT (0.4.0): which part hangs on which, how it unfolds and what it does in flight.</summary>
    static class SpeedGliderMovers
    {
        internal static readonly SpeedGliderModels.Kind[] Kinds =
        {
            new SpeedGliderModels.Kind
            {
                Id = "flight_case", Parts = new[] { "Hub", "RWing", "LWing", "RLid", "LLid", "RWheels", "LWheels", "RNeedle", "LNeedle" },
                Primary = new Color(122 / 255f, 61 / 255f, 240 / 255f, 1f), Accent = new Color(255 / 255f, 138 / 255f, 28 / 255f, 1f), Pump = new Vector3(0f, 0f, 1f),
                Movers = new[]
                {
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.215f, .03f, .38f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Slam, FoldAxis = new Vector3(0f, 0f, 1f), Fold = 94f, Axis = new Vector3(0f, 0f, 1f), Bank = .09f, Wag = .35f, Rate = 1.7f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.215f, .03f, .38f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Slam, FoldAxis = new Vector3(0f, 0f, -1f), Fold = 94f, Axis = new Vector3(0f, 0f, -1f), Bank = -.09f, Wag = .35f, Rate = 1.7f, Phase = 4.39823f },
                    new SpeedGliderModels.Mover { Parent = 1, At = new Vector3(0f, .5f, .3f), From = 0f, To = .45f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, Slide = new Vector3(0f, -.36f, 0f), Axis = new Vector3(1f, 0f, 0f), Rush = -5f, Warp = -4f, Wag = .5f, Rate = 1.1f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 2, At = new Vector3(0f, .5f, .3f), From = 0f, To = .45f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, Slide = new Vector3(0f, -.36f, 0f), Axis = new Vector3(1f, 0f, 0f), Rush = -5f, Warp = -4f, Wag = .5f, Rate = 1.1f, Phase = 4.39823f },
                    new SpeedGliderModels.Mover { Parent = 3, At = new Vector3(.77f, .628f, .31f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Glide, Axis = new Vector3(0f, 0f, 1f), SpinAxis = new Vector3(1f, 0f, 0f), Spin = 1f },
                    new SpeedGliderModels.Mover { Parent = 4, At = new Vector3(-.77f, .628f, .31f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Glide, Axis = new Vector3(0f, 0f, -1f), SpinAxis = new Vector3(1f, 0f, 0f), Spin = 1f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.08288f, -.08956f, .83903f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Glide, Axis = new Vector3(0f, -.57092f, -.82101f), Gauge = 92f, Rush = -14f, Warp = -12f, Wag = 5f, Rate = 2.3f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.08288f, -.08956f, .83903f), From = 0f, To = 1f, Ease = SpeedGliderModels.Ease.Glide, Axis = new Vector3(0f, .57092f, .82101f), Gauge = 92f, Rush = -14f, Warp = -12f, Wag = 5f, Rate = 2.3f, Phase = 4.39823f },
                }
            },
            new SpeedGliderModels.Kind
            {
                Id = "silver_service", Parts = new[] { "Hub", "RWing", "LWing", "RFork", "LFork", "RShell", "LShell", "RClaw", "LClaw" },
                Primary = new Color(18 / 255f, 184 / 255f, 196 / 255f, 1f), Accent = new Color(255 / 255f, 74 / 255f, 38 / 255f, 1f), Pump = new Vector3(0f, 0f, 1f),
                Movers = new[]
                {
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.32f, .05f, .16f), From = 0f, To = .8f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 1f, 0f), Fold = 98f, Axis = new Vector3(0f, 0f, 1f), Bank = .11f, Rush = 2f, Wag = .9f, Rate = 1.6f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.32f, .05f, .16f), From = 0f, To = .8f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, -1f, 0f), Fold = 98f, Axis = new Vector3(0f, 0f, -1f), Bank = -.11f, Rush = 2f, Wag = .9f, Rate = 1.6f, Phase = 4.39823f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.26f, .09f, .06f), From = .15f, To = 1f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 0f, 1f), Fold = 52f, Axis = new Vector3(0f, 0f, 1f), Bank = .08f, Rush = 7f, Warp = 9f, Wag = 1.4f, Rate = 2.1f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.26f, .09f, .06f), From = .15f, To = 1f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 0f, -1f), Fold = 52f, Axis = new Vector3(0f, 0f, -1f), Bank = -.08f, Rush = 7f, Warp = 9f, Wag = 1.4f, Rate = 2.1f, Phase = 4.39823f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.13f, .1f, -.1f), From = 0f, To = .5f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.15f, .55f, 1f), Fold = 62f, Axis = new Vector3(.15f, .55f, 1f), Bank = .05f, Rush = 11f, Warp = 14f, Wag = 2.2f, Rate = 1.9f, Phase = 2.19911f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.13f, .1f, -.1f), From = 0f, To = .5f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.15f, -.55f, -1f), Fold = 62f, Axis = new Vector3(.15f, -.55f, -1f), Bank = -.05f, Rush = 11f, Warp = 14f, Wag = 2.2f, Rate = 1.9f, Phase = 6.59734f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.2f, .035f, .88f), From = .3f, To = .8f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 1f, 0f), Fold = -20f, Axis = new Vector3(.2f, 1f, .1f), Rush = -16f, Warp = 10f, Wag = 9f, Rate = .62f, Phase = .62832f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.2f, .035f, .88f), From = .3f, To = .8f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, -1f, 0f), Fold = -20f, Axis = new Vector3(.2f, -1f, -.1f), Rush = -16f, Warp = 10f, Wag = 9f, Rate = .62f, Phase = 5.02655f },
                }
            },
            new SpeedGliderModels.Kind
            {
                Id = "umbrella_riot", Parts = new[] { "Hub", "RWing", "LWing", "RMid", "LMid", "Nose", "Top" },
                Primary = new Color(255 / 255f, 79 / 255f, 154 / 255f, 1f), Accent = new Color(47 / 255f, 125 / 255f, 255 / 255f, 1f), Pump = new Vector3(0f, 0f, 1f),
                Movers = new[]
                {
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.74f, .09f, .16f), From = 0f, To = .9f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.89838f, -.43921f, 0f), Fold = -38f, Framed = true, Frame = new Quaternion(.00972f, -.00225f, -.22539f, .97422f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(.89838f, -.43921f, 0f), Bank = .1f, Rush = -7f, Warp = -9f, Wag = 1.5f, Rate = 1.3f, Phase = 1.06814f, Breathe = .035f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.76f, .09f, .16f), From = 0f, To = .9f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.91707f, .39873f, 0f), Fold = -38f, Framed = true, Frame = new Quaternion(-.01463f, -.00304f, .20361f, .97894f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(.91707f, .39873f, 0f), Bank = -.1f, Rush = -7f, Warp = -9f, Wag = 1.5f, Rate = 1.45f, Phase = 2.13628f, Breathe = .035f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.34f, .09f, .16f), From = .1f, To = .38f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.99809f, -.06174f, 0f), Fold = -38f, Framed = true, Frame = new Quaternion(.10126f, -.00313f, -.03072f, .99438f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(.99809f, -.06174f, 0f), Bank = .06f, Rush = -7f, Warp = -9f, Wag = 2.4f, Rate = 1.9f, Phase = 3.20442f, Breathe = .035f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.36f, .09f, .16f), From = .28f, To = .56f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.99953f, .0306f, 0f), Fold = -38f, Framed = true, Frame = new Quaternion(.08078f, .00124f, .01525f, .99661f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(.99953f, .0306f, 0f), Bank = -.06f, Rush = -7f, Warp = -9f, Wag = 2.4f, Rate = 1.7f, Phase = 4.27257f, Breathe = .035f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(0f, -.03f, .87f), From = .46f, To = .74f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, Framed = true, Frame = new Quaternion(.38725f, 0f, 0f, .92197f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(1f, 0f, 0f), Bank = .06f, Rush = 5f, Warp = 6f, Wag = 2.4f, Rate = 1.1f, Phase = 5.34071f, Breathe = .035f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(0f, .24f, -.06f), From = .66f, To = 1f, Slow = true, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(.99955f, -.02999f, 0f), Fold = -38f, Framed = true, Frame = new Quaternion(-.08888f, .00133f, -.01494f, .99593f), Squash = new Vector3(.13f, 1.12f, .13f), Axis = new Vector3(.99955f, -.02999f, 0f), Bank = .06f, Rush = -7f, Warp = -9f, Wag = 2.4f, Rate = 2.6f, Phase = 6.40885f, Breathe = .035f },
                }
            },
            new SpeedGliderModels.Kind
            {
                Id = "loud_web", Parts = new[] { "Hub", "RWing", "LWing", "RHind", "LHind", "Front", "Baby" },
                Primary = new Color(122 / 255f, 47 / 255f, 240 / 255f, 1f), Accent = new Color(255 / 255f, 47 / 255f, 146 / 255f, 1f), Pump = new Vector3(0f, -.8f, -.6f),
                Movers = new[]
                {
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.15f, .17f, .25f), From = 0f, To = .85f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 1f, 0f), Fold = 62f, Axis = new Vector3(0f, 0f, 1f), Bank = .1f, Rush = 3f, Warp = 5f, Wag = 1.6f, Rate = 1.2f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.15f, .17f, .25f), From = 0f, To = .85f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, -1f, 0f), Fold = 62f, Axis = new Vector3(0f, 0f, -1f), Bank = -.1f, Rush = 3f, Warp = 5f, Wag = 1.6f, Rate = 1.2f, Phase = 4.39823f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(.12f, .17f, .06f), From = .1f, To = 1f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, 1f, 0f), Fold = 38f, Axis = new Vector3(0f, .5f, 1f), Bank = .06f, Rush = 5f, Warp = 8f, Wag = 2.2f, Rate = 1.5f, Phase = 1.88496f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(-.12f, .17f, .06f), From = .1f, To = 1f, Ease = SpeedGliderModels.Ease.Snap, FoldAxis = new Vector3(0f, -1f, 0f), Fold = 38f, Axis = new Vector3(0f, -.5f, -1f), Bank = -.06f, Rush = 5f, Warp = 8f, Wag = 2.2f, Rate = 1.5f, Phase = 6.28319f },
                    new SpeedGliderModels.Mover { Parent = 0, At = new Vector3(0f, .16f, .42f), From = .15f, To = .75f, Slow = true, Ease = SpeedGliderModels.Ease.Slam, FoldAxis = new Vector3(1f, 0f, 0f), Fold = -118f, Axis = new Vector3(1f, 0f, 0f), Rush = -4f, Warp = -6f, Wag = 1.1f, Rate = .9f, Phase = 0f },
                    new SpeedGliderModels.Mover { Parent = 5, At = new Vector3(0f, .2f, 1.2f), From = .5f, To = 1f, Slow = true, Ease = SpeedGliderModels.Ease.Slam, Slide = new Vector3(0f, .16f, 0f), Axis = new Vector3(1f, 0f, 0f), Rush = 26f, Warp = 18f, Wag = 7f, Rate = .7f, Phase = 1.25664f },
                }
            },
        };
    }
}
#endif
