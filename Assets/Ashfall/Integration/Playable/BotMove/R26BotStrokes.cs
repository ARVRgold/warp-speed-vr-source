using System;

namespace Ashfall.Integration.Playable.BotMove
{
    // The fling strokes recorded from real play (R26BotStrokeData), as things a bot can choose and replay.
    // A stroke is a hand path: the bot holds a surface and moves its hand along it, and the game's own climb
    // code turns that into a launch, exactly as it did for the player who made it.
    public static class R26BotStrokes
    {
        public static int Count { get { return R26BotStrokeData.Count; } }
        static int First(int stroke) { return (int)R26BotStrokeData.Strokes[stroke * 5]; }
        public static int SampleCount(int stroke) { return (int)R26BotStrokeData.Strokes[stroke * 5 + 1]; }
        public static float Duration(int stroke) { return (SampleCount(stroke) - 1) * R26BotStrokeData.Step; }
        // The launch the player got, in the body's frame (+Z where the head faced). mirror: for the right hand.
        public static R26Vec Launch(int stroke, bool mirror)
        { int at = stroke * 5; return new R26Vec(mirror ? -R26BotStrokeData.Strokes[at + 2] : R26BotStrokeData.Strokes[at + 2], R26BotStrokeData.Strokes[at + 3], R26BotStrokeData.Strokes[at + 4]); }
        public static float Speed(int stroke) { return Launch(stroke, false).Length; }
        public static float Elevation(int stroke) { R26Vec l = Launch(stroke, false); return (float)Math.Atan2(l.Y, l.FlatLength); }
        public static float Azimuth(int stroke, bool mirror) { return Launch(stroke, mirror).Yaw; }
        // Hand position `time` seconds after the grab, relative to where the eyes were at the grab.
        public static R26Vec Hand(int stroke, float time, bool mirror)
        {
            int count = SampleCount(stroke), first = First(stroke); float at = R26BotMath.Clamp(time / R26BotStrokeData.Step, 0, count - 1); int i = Math.Min(count - 2, (int)at); float f = at - i;
            if (count < 2) { i = 0; f = 0; }
            int a = (first + i) * 3, b = (first + Math.Min(count - 1, i + 1)) * 3; float[] s = R26BotStrokeData.Samples;
            var p = new R26Vec(s[a] + (s[b] - s[a]) * f, s[a + 1] + (s[b + 1] - s[a + 1]) * f, s[a + 2] + (s[b + 2] - s[a + 2]) * f);
            if (mirror) p.X = -p.X; return p;
        }
        // The stroke nearest a wanted launch (elevation in radians, speed in m/s), choosing at random among the
        // closest few so a bot does not repeat itself. Returns -1 when there are no strokes.
        public static int Pick(float elevation, float speed, R26BotRandom random)
        {
            int count = Count; if (count == 0) return -1; int a = -1, b = -1, c = -1; float sa = float.MaxValue, sb = float.MaxValue, sc = float.MaxValue;
            for (int i = 0; i < count; i++)
            {
                float score = Math.Abs(Elevation(i) - elevation) / (12 * R26BotMath.Deg) + Math.Abs(Speed(i) - speed) / 3f;
                if (score < sa) { c = b; sc = sb; b = a; sb = sa; a = i; sa = score; } else if (score < sb) { c = b; sc = sb; b = i; sb = score; } else if (score < sc) { c = i; sc = score; }
            }
            int pick = random == null ? 0 : random.Int(3); return pick == 2 && c >= 0 && sc < sa + 1.2f ? c : pick >= 1 && b >= 0 && sb < sa + 1.2f ? b : a;
        }
    }
}
