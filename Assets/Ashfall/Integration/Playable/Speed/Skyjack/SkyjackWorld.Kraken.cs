#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- SOUNDHOLE's drummer: a kraken
        // Its head stands in the sea beside the guitar neck and its eyes follow you; the arms come up all around the course with sticks, a
        // microphone and records in them, and sway with the song. Nothing of it comes closer than 45 m to the line.
        struct Arm { internal Transform T; internal float Phase, Swing; internal Quaternion Rest; }
        readonly List<Arm> arms = new List<Arm>();
        readonly Transform[] pupils = new Transform[2]; readonly Vector3[] pupilRest = new Vector3[2]; readonly Quaternion[] pupilTurn = new Quaternion[2];
        const int Skin = 0x6a2ad6, SkinDark = 0x4a17a6, Cup = 0xffd9c2, Wood = 0xf0b45a;

        void Kraken()
        {
            KrakenHead(V(-185, Sea, 440), 118f, 1.25f);
            // x, z, height, yaw it leans to, thickness, what it holds (0 nothing, 1 stick, 2 microphone, 3 record, 4 pick)
            float[,] at = {
                { -92, 318, 118, 28, 9.5f, 1 }, { 112, 356, 128, -58, 10, 2 }, { -118, 585, 112, 40, 9, 1 }, { 150, 640, 120, -150, 9.5f, 3 },
                { -150, 1010, 126, 70, 10, 3 }, { 330, 1190, 132, 190, 10, 1 }, { 640, 1110, 118, 210, 9, 0 }, { 860, 860, 130, 250, 10, 2 },
                { 890, 470, 120, 265, 9.5f, 1 }, { 850, 60, 126, 300, 10, 4 }, { 560, -330, 124, 350, 10, 3 }, { 190, -350, 118, 20, 9, 1 }, { -190, -170, 128, 45, 10, 2 },
            };
            for (int i = 0; i < at.GetLength(0); i++) KrakenArm(V(at[i, 0], Sea - 4, at[i, 1]), at[i, 2], at[i, 3], at[i, 4], (int)at[i, 5], i);
        }

        void KrakenArm(Vector3 foot, float height, float yaw, float thick, int holds, int index)
        {
            const int n = 20; const float curl = 262f;
            Quaternion turn = Quaternion.Euler(0, yaw, 0); Vector3 f = turn * Z, side = turn * X, p = Vector3.zero;
            var c = new Vector3[n + 1]; var t = new Vector3[n + 1]; float step = height * 1.62f / n;
            for (int i = 0; i <= n; i++)
            {
                float a = curl * Mathf.Pow(i / (float)n, 2.3f) * Mathf.Deg2Rad; t[i] = f * Mathf.Sin(a) + Y * Mathf.Cos(a);
                c[i] = p; p += t[i] * step * Mathf.Lerp(1.15f, .55f, i / (float)n);
            }
            foreach (var q in c) if (ArenaMinTrackDistSq(foot + q) < 45 * 45) return;
            for (int i = 0; i < n; i++)
            {
                float u = i / (float)n, r = thick * Mathf.Pow(1 - u * .93f, .8f), r2 = thick * Mathf.Pow(1 - (i + 1f) / n * .93f, .8f);
                B.Prism(c[i], c[i + 1] + t[i + 1] * (r2 * .12f), r, 9, i % 3 == 2 ? SkinDark : Skin, i == n - 1, r2);
                // Two rows of suction cups along the inside of the curl.
                Vector3 inside = Vector3.Cross(side, t[i]).normalized; Quaternion facing = Quaternion.LookRotation(inside, t[i]); Vector3 mid = (c[i] + c[i + 1]) * .5f;
                for (int s = -1; s <= 1; s += 2)
                {
                    Quaternion lean = Quaternion.AngleAxis(26f * s, t[i]) * facing; Vector3 cup = mid + lean * Z * (r * 1.02f);
                    B.Disc(cup, lean, 0, r * .36f, Cup, 10); B.Disc(cup + lean * Z * .12f, lean, 0, r * .19f, Hot, 8);
                }
            }
            // What it plays with, gripped where the curl closes.
            Vector3 grip = (c[n - 5] + c[n]) * .5f; Vector3 up = (Y + f * .35f).normalized;
            if (holds == 1)
            {
                Vector3 a = grip - f * 16 - Y * 7, b = grip + f * 34 + Y * 15; B.Prism(a, b, 2.5f, 8, Wood, true, 1.5f); Vector3 d = (b - a).normalized; B.Prism(b - d, b + d * 2.4f, 1.6f, 8, Paper, false, 3f); B.Prism(b + d * 2.4f, b + d * 6f, 3f, 8, Paper, true, 1.2f); B.Prism(a + d * 9, a + d * 15, 2.62f, 8, Hot, false, 2.52f);
            }
            else if (holds == 2)
            {
                Vector3 a = grip - up * 13, b = grip + up * 17; B.Prism(a, b, 2f, 8, Toner, true, 3.4f); B.Prism(b, b + up * 1.6f, 4.6f, 10, Moon, true); B.Prism(b + up * 1.6f, b + up * 6f, 5f, 10, 0xb9c0cc, false, 6.2f); B.Prism(b + up * 6f, b + up * 11f, 6.2f, 10, 0xb9c0cc, true, 3.2f);
            }
            else if (holds == 3)
            {
                Quaternion face = Quaternion.LookRotation(f, Y); Vector3 m = grip + Y * 9 + f * 2;
                B.Prism(m - f * .4f, m + f * .4f, 19, 28, Toner); for (int s = -1; s <= 1; s += 2) { Vector3 o = f * (.5f * s); B.Disc(m + o, face, 12.6f, 13.1f, 0x4a4650, 28); B.Disc(m + o, face, 15.8f, 16.2f, 0x4a4650, 28); B.Disc(m + o, face, 9.3f, 9.7f, 0x4a4650, 28); B.Disc(m + o * 1.2f, face, 1.2f, 6.6f, index % 2 == 0 ? Hot : Moon, 24); }
            }
            else if (holds == 4)
            {
                Vector3 m = grip + Y * 8, r = side * 13; Vector3 tip = m - Y * 17, top = m + Y * 11; for (int s = -1; s <= 1; s += 2) { Vector3 o = f * (.9f * s); B.Quad(tip + o, m - r + o, m + o, m + r + o, Hot); B.Quad(m - r + o, top - r * .55f + o, top + r * .55f + o, m + r + o, Hot); }
            }
            var arm = B.Bake("Kraken arm " + (index + 1), foot); arms.Add(new Arm { T = arm, Phase = index * 1.7f, Swing = holds == 1 ? 4.2f : 2.4f, Rest = turn });
        }

        void KrakenHead(Vector3 at, float yaw, float k)
        {
            Quaternion q = Quaternion.Euler(0, yaw, 0);
            float[] h = { -6, 20, 44, 68, 89, 104, 112 }, r = { 47, 54, 55, 49, 36, 20, 4 };
            for (int i = 0; i < h.Length - 1; i++) B.Prism(at + Y * (h[i] * k), at + Y * (h[i + 1] * k), r[i] * k, 18, i % 2 == 0 ? Skin : 0x5f22c6, i == h.Length - 2, r[i + 1] * k);
            Vector3 On(float a, float height, float radius, float lift) => at + Y * (height * k) + q * Quaternion.Euler(0, a, 0) * Z * (radius * k + lift);
            Quaternion Out(float a, float tilt) => q * Quaternion.Euler(-tilt, a, 0);
            for (int s = -1; s <= 1; s += 2)
            {
                float a = 23f * s; Vector3 e = On(a, 58, 52.5f, 5.5f); Quaternion face = Out(a, 10); Vector3 z = face * Z;
                B.Disc(e - z * .6f, face, 0, 23, Toner, 30); B.Disc(e, face, 0, 20.5f, Paper, 30); B.Disc(e + z * .3f, face, 0, 17.5f, Moon, 30);
                B.Box(e + face * V(0, 17.5f, 2.2f), V(47, 9, 3), Hot, face * Quaternion.Euler(0, 0, 15f * s));
                // The pupil is its own piece: it looks at you.
                int side = s < 0 ? 0 : 1; pupilRest[side] = e + z * .9f; pupilTurn[side] = face;
            }
            // A grin around the front of the head: ink, then teeth from both lips.
            const int bites = 17; float low(float x) => 9 + 7f * (x / 57) * (x / 57); float high(float x) => 30 - 2f * (x / 57) * (x / 57);
            for (int i = 0; i < bites; i++)
            {
                float a = -57 + 114f * i / bites, b = -57 + 114f * (i + 1) / bites, m = (a + b) * .5f;
                B.Quad(On(a, low(a), 53.5f, 2.6f), On(b, low(b), 53.5f, 2.6f), On(b, high(b), 55.5f, 2.6f), On(a, high(a), 55.5f, 2.6f), Toner);
                B.Tri(On(a, high(a), 55.5f, 3.4f), On(b, high(b), 55.5f, 3.4f), On(m, high(m) - 11.5f, 54.5f, 3.6f), Paper); B.Tri(On(a, low(a), 53.5f, 3.4f), On(b, low(b), 53.5f, 3.4f), On(m, low(m) + 8.5f, 54.5f, 3.6f), Paper, .9f);
            }
            // Spots over the crown, and a crown of sticks nobody asked for.
            float[,] spot = { { -8, 84, 5 }, { 14, 90, 4 }, { -30, 88, 6 }, { 38, 82, 5 }, { 70, 70, 7 }, { -74, 66, 7 }, { 96, 40, 8 }, { -100, 42, 8 }, { 150, 60, 8 }, { -160, 56, 9 } };
            for (int i = 0; i < spot.GetLength(0); i++) { float hh = spot[i, 1], rr = 0; for (int j = 0; j < h.Length - 1; j++) if (hh >= h[j] && hh <= h[j + 1]) rr = Mathf.Lerp(r[j], r[j + 1], (hh - h[j]) / (h[j + 1] - h[j])); var face = Out(spot[i, 0], hh > 80 ? 42 : hh > 65 ? 25 : 4); B.Disc(On(spot[i, 0], hh, rr, 1.6f), face, 0, spot[i, 2] * k, Hot, 14); }
            B.Bake("Kraken", O);
            for (int s = 0; s < 2; s++)
            {
                B.Disc(O, pupilTurn[s], 0, 8.2f, Hot, 22); Vector3 z = pupilTurn[s] * Z; B.Disc(z * .3f, pupilTurn[s], 0, 5.2f, Toner, 20); B.Disc(z * .6f + pupilTurn[s] * V(-2.2f, 2.6f, 0), pupilTurn[s], 0, 1.7f, Paper, 12);
                pupils[s] = B.Bake("Kraken pupil", pupilRest[s]);
            }
        }

        void KrakenStep(Vector3 eye)
        {
            float beat = clock * Course.Bpm / 60f * Mathf.PI * .5f; // one sway every four beats
            for (int i = 0; i < arms.Count; i++) { var a = arms[i]; a.T.localRotation = Quaternion.Euler(Mathf.Sin(beat + a.Phase) * a.Swing, 0, Mathf.Cos(beat * .5f + a.Phase) * a.Swing * .7f); }
            for (int s = 0; s < 2; s++) if (pupils[s] != null) { Vector3 look = Quaternion.Inverse(pupilTurn[s]) * (eye - pupilRest[s]).normalized; look.z = 0; pupils[s].localPosition = pupilRest[s] + pupilTurn[s] * Vector3.ClampMagnitude(look * 11f, 8.4f); }
        }
    }
}
#endif
