#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>Pedals (0.3.0 spec 4.2): stomp boxes that hang over the track. Fly through one, hold it in your free hand, squeeze.</summary>
    public enum SkyjackPedal : byte { None, Fuzz, Flanger, Reverb, Delay, Mute, Screamer }

    internal static class SkyjackPedals
    {
        internal const int Kinds = 7;
        static readonly string[] names = { "", "FUZZ", "FLANGER", "REVERB", "DELAY", "MUTE", "SCREAMER" };
        static readonly string[] hints =
        {
            "", "Five notes that home in.", "A jet whoosh. Four seconds.", "Shoves everyone near you and pops their shots.",
            "Three echoes of you. They shoot the wrong one.", "Whoever is ahead loses jet and boost.", "A wave that runs the line to the leader.",
        };
        // One word for the hand: what it does.
        static readonly string[] words = { "", "SHOOT", "SPEED", "SHOVE", "DECOYS", "JAM", "HUNT" };
        // 0.4.1 ("the powerups, hard to tell which is which"): six colors that stay apart from each other and from the sky.
        static readonly int[] colours = { 0xff4fa0, 0xff7a1e, 0x2fd6ff, 0xa66bff, 0xff4fa0, 0xf4f0e6, 0xc8ff2e };
        static readonly string[] sounds = { "", "pedal_fuzz", "pedal_flanger", "pedal_reverb", "pedal_delay", "pedal_mute", "pedal_screamer" };

        internal static string Name(SkyjackPedal p) => names[(int)p];
        internal static string Hint(SkyjackPedal p) => hints[(int)p];
        internal static string Word(SkyjackPedal p) => words[(int)p];
        internal static int Colour(SkyjackPedal p) => colours[(int)p];
        internal static string Sound(SkyjackPedal p) => sounds[(int)p];
        internal static Color Ink(SkyjackPedal p) { int c = colours[(int)p]; return new Color32((byte)(c >> 16), (byte)(c >> 8), (byte)c, 255); }

        // What a pedal turns out to be depends on where you are in the race: help for the back, cover for the front.
        // Order: FUZZ, FLANGER, REVERB, DELAY, MUTE, SCREAMER.
        static readonly int[] front = { 22, 8, 35, 35, 0, 0 }, middle = { 30, 20, 18, 10, 22, 0 }, back = { 22, 34, 8, 0, 16, 20 };
        // `not`: kinds that hang there already, one bit each, so a row never shows the same thing twice.
        internal static SkyjackPedal Draw(float rank01, bool screamer, float roll01, int not = 0)
        {
            var w = rank01 < .15f ? front : rank01 < .68f ? middle : back;
            int total = 0;
            for (int i = 0; i < w.Length; i++) total += i == 5 && !screamer || (not >> i + 1 & 1) != 0 ? 0 : w[i];
            if (total == 0) return not == 0 ? SkyjackPedal.Flanger : Draw(rank01, screamer, roll01);
            float roll = Mathf.Clamp(roll01, 0, .9999f) * total;
            for (int i = 0; i < w.Length; i++)
            {
                if (i == 5 && !screamer || (not >> i + 1 & 1) != 0) continue;
                if (roll < w[i]) return (SkyjackPedal)(i + 1);
                roll -= w[i];
            }
            return SkyjackPedal.Flanger;
        }

        // Each kind is a thing of its own, about 2.3 m tall, its face toward -Z (toward whoever flies at it): you know it by its outline
        // before you can see a color. The same shape hangs over the track and sits in your hand.
        internal static void Shape(SkyjackMesh B, int colour, SkyjackPedal kind)
        {
            const int ink = 0x16161c, cream = 0xfff3dc, red = 0xff2244;
            Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
            B.Carve = 0;
            switch (kind)
            {
                case SkyjackPedal.Fuzz: // three darts, spread like a hand
                    for (int k = -1; k <= 1; k++)
                    {
                        Quaternion q = Quaternion.AngleAxis(-k * 30, Vector3.forward); Vector3 foot = V(0, -1.05f, 0), z = V(0, 0, k * .02f);
                        B.Prism(foot + z + q * V(0, .30f, 0), foot + z + q * V(0, 1.50f, 0), .15f, 6, cream);
                        B.Prism(foot + z + q * V(0, 1.42f, 0), foot + z + q * V(0, 2.35f, 0), .42f, 4, colour, true, .02f);
                        for (int s = -1; s <= 1; s += 2) B.Box(foot + z + q * V(s * .22f, .72f, 0), V(.34f, .16f, .10f), colour, q * Quaternion.Euler(0, 0, s * 38));
                    }
                    B.Prism(V(0, -1.05f, -.30f), V(0, -1.05f, .30f), .42f, 10, ink);
                    break;
                case SkyjackPedal.Flanger: // three fat arrows on top of each other: up and away
                    for (int k = 0; k < 3; k++) for (int s = -1; s <= 1; s += 2)
                        B.Box(V(s * .43f, -.86f + k * .72f, k * -.03f), V(.40f, 1.28f, .46f), k == 1 ? cream : colour, s * 50);
                    break;
                case SkyjackPedal.Reverb: // rings around a hard middle
                    B.Ring(Vector3.zero, Quaternion.Euler(0, 14, 0), 1.08f, .24f, .34f, colour, 18);
                    B.Ring(Vector3.zero, Quaternion.Euler(0, -14, 0), .68f, .17f, .28f, cream, 16);
                    B.Prism(V(0, 0, -.30f), V(0, 0, .30f), .32f, 8, colour);
                    break;
                case SkyjackPedal.Delay: // one wing and its echoes, each smaller
                    for (int k = 0; k < 3; k++)
                    {
                        float size = 1 - k * .22f; Vector3 at = V(-.55f + k * .62f, .62f - k * .66f, k * .20f); int c = k == 0 ? colour : k == 1 ? 0xc93a7e : 0x8c2a5a;
                        Vector3 nose = at + V(0, .72f, 0) * size, notch = at + V(0, -.18f, 0) * size, deep = V(0, 0, .13f);
                        for (int s = -1; s <= 1; s += 2)
                        {
                            Vector3 tip = at + V(s * .92f, -.62f, 0) * size;
                            B.Tri(nose - deep, tip - deep, notch - deep, c); B.Tri(nose + deep, tip + deep, notch + deep, c, .7f);
                            B.Quad(nose - deep, tip - deep, tip + deep, nose + deep, ink); B.Quad(tip - deep, notch - deep, notch + deep, tip + deep, ink);
                        }
                    }
                    break;
                case SkyjackPedal.Mute: // a loudspeaker, crossed out
                    B.Prism(V(-.95f, 0, 0), V(-.45f, 0, 0), .34f, 8, ink);
                    B.Prism(V(-.45f, 0, 0), V(.55f, 0, 0), .34f, 10, colour, true, .92f);
                    for (int s = -1; s <= 1; s += 2) B.Box(V(0, 0, -.98f), V(.32f, 2.75f, .20f), red, s * 45);
                    break;
                case SkyjackPedal.Screamer: // a face that is all mouth, spikes all around
                    for (int k = 0; k < 11; k++) { Vector3 d = Quaternion.AngleAxis(k * 360f / 11, Vector3.forward) * Vector3.up; B.Prism(d * .80f, d * (k % 2 == 0 ? 1.42f : 1.20f), .24f, 4, colour, true, .02f); }
                    B.Prism(V(0, 0, -.22f), V(0, 0, .30f), .92f, 14, colour);
                    B.Prism(V(0, -.16f, -.27f), V(0, -.16f, -.20f), .60f, 14, ink);
                    for (int k = 0; k < 8; k++) { Vector3 d = Quaternion.AngleAxis(k * 45 + 22, Vector3.forward) * Vector3.up; B.Prism(V(0, -.16f, -.29f) + d * .60f, V(0, -.16f, -.29f) + d * .24f, .15f, 4, cream, true, .01f); }
                    for (int s = -1; s <= 1; s += 2) B.Box(V(s * .36f, .60f, -.26f), V(.42f, .15f, .10f), red, s * 24);
                    break;
                default: // not dealt yet: a bolt
                    B.Box(V(.22f, .55f, 0), V(.42f, 1.25f, .30f), colour, -28); B.Box(V(0, 0, 0), V(1.20f, .36f, .30f), colour, 14); B.Box(V(-.22f, -.55f, 0), V(.42f, 1.25f, .30f), colour, -28);
                    break;
            }
        }
    }
}
#endif
