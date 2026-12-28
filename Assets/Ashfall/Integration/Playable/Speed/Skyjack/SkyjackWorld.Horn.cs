#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- French horn: mouthpiece, brass coil tunnel, rotary valves, tuning slides, water key, engraved bell
        internal float HornIn, HornOut;

        static readonly Vector3 HornSun = new Vector3(.35f, .85f, -.4f).normalized;

        // Polished brass palette: rich musical gold highlights, warm midtones, burnished amber underside, glowing interior, nickel-silver trim.
        const int HornBrassSpec = 0xffe68a, HornBrassBright = 0xf2c64c, HornBrassWarm = 0xc58c24, HornBrassShadow = 0x946214,
            HornBrassInner = 0xc08624, HornBrassInnerGlow = 0xf0be4e, HornBrassInnerDeep = 0x8a5718,
            HornNickelSilver = 0xe4e9f2, HornNickelBright = 0xf5f8ff, HornNickelDark = 0x949fb0, HornCork = 0xa87446;

        static void HornPolishedBrass(Vector3 normal, out int col, out float shade)
        {
            float d = Vector3.Dot(normal.normalized, HornSun);
            if (d > .76f) { col = HornBrassSpec; shade = .96f + .04f * ((d - .76f) / .24f); }
            else if (d > .32f) { col = HornBrassBright; shade = .86f + .12f * ((d - .32f) / .44f); }
            else if (d > -.15f) { col = Brass; shade = .78f + .10f * ((d + .15f) / .47f); }
            else if (d > -.55f) { col = HornBrassWarm; shade = .70f + .10f * ((d + .55f) / .40f); }
            else { col = HornBrassShadow; shade = .74f + .08f * Mathf.Clamp01((-d - .55f) / .45f); }
        }

        static void HornPolishedNickel(Vector3 normal, out int col, out float shade)
        {
            float d = Vector3.Dot(normal.normalized, HornSun);
            if (d > .72f) { col = HornNickelBright; shade = .98f; }
            else if (d > .15f) { col = HornNickelSilver; shade = .84f + .12f * ((d - .15f) / .57f); }
            else { col = HornNickelDark; shade = .72f + .12f * Mathf.Clamp01((d + 1f) / 1.15f); }
        }

        // Warm glowing inner tunnel shading: darker inner tone with bright golden lacquer sheen bands along upper flanks.
        // The way through is the throat of a brass serpent: scales that go from violet to pink to red to gold, so you can tell how far you have come.
        static readonly int[] Throat = { 0x5a2ac8, 0x8f2fd0, 0xe0288c, 0xff3f5c, 0xff6a24, 0xffa51e };
        static void HornThroat(float u, int segIdx, int segCount, out int col, out float shade)
        {
            float t = Mathf.Clamp01(u) * (Throat.Length - 1); int i = Mathf.Min((int)t, Throat.Length - 2); col = Mix(Throat[i], Throat[i + 1], t - i);
            shade = .80f + .17f * Mathf.Cos((segIdx + .5f) * 2 * Mathf.PI / segCount);
        }
        // The mouthpiece is the serpent's mouth: rays of gum and tongue that run together into the violet of the first scales.
        static void HornGullet(float u, int segIdx, int segCount, out int col, out float shade)
        {
            col = Mix(segIdx % 2 == 0 ? 0xff3f7e : 0xb0145c, Throat[0], Mathf.SmoothStep(0f, 1f, (u - .45f) / .55f));
            shade = .84f + .14f * Mathf.Cos((segIdx + .5f) * 2 * Mathf.PI / segCount);
        }
        static int Mix(int a, int b, float t) => (int)Mathf.Lerp(a >> 16, b >> 16, t) << 16 | (int)Mathf.Lerp(a >> 8 & 255, b >> 8 & 255, t) << 8 | (int)Mathf.Lerp(a & 255, b & 255, t);

        static void HornInnerTunnelBrass(int segIdx, int segCount, float bandFactor, out int col, out float shade)
        {
            float ang = segIdx * 2f * Mathf.PI / segCount; // 0 = top (+Y), pi = bottom (-Y)
            float up = Mathf.Cos(ang);
            float side = Mathf.Abs(Mathf.Sin(ang));
            float highlight = Mathf.Clamp01(1f - Mathf.Abs(ang - .78f) * 2.4f) + Mathf.Clamp01(1f - Mathf.Abs(ang - (2f * Mathf.PI - .78f)) * 2.4f);
            if (highlight > .45f) { col = HornBrassInnerGlow; shade = (.90f + .10f * highlight) * bandFactor; }
            else if (up > .35f) { col = Brass; shade = (.82f + .10f * up) * bandFactor; }
            else if (up > -.45f) { col = HornBrassInner; shade = (.78f + .10f * side) * bandFactor; }
            else { col = HornBrassInnerDeep; shade = (.78f + .10f * (1f + up)) * bandFactor; }
        }

        static Vector3 HornRingDir(Quaternion q, int k, int seg) => q * (Quaternion.AngleAxis(k * 360f / seg, Z) * Y);

        // Sweeps a thin-walled faceted tube along a list of world points (used for tuning slides and secondary wraps).
        void HornTubePath(Vector3[] pts, float r, int sides, bool nickel = false)
        {
            if (pts == null || pts.Length < 2) return;
            Vector3[] prev = null;
            Vector3 prevUp = Y;
            for (int i = 0; i < pts.Length; i++)
            {
                Vector3 fwd = i == 0 ? (pts[1] - pts[0])
                    : i == pts.Length - 1 ? (pts[i] - pts[i - 1])
                    : (pts[i + 1] - pts[i - 1]);
                if (fwd.sqrMagnitude < 1e-6f) continue;
                fwd.Normalize();
                Vector3 up = prevUp - fwd * Vector3.Dot(prevUp, fwd);
                if (up.sqrMagnitude < 1e-4f) up = Mathf.Abs(Vector3.Dot(fwd, Y)) > .9f ? X : Y;
                up.Normalize();
                prevUp = up;
                Quaternion q = Quaternion.LookRotation(fwd, up);
                var ring = new Vector3[sides + 1];
                for (int k = 0; k <= sides; k++) ring[k] = pts[i] + HornRingDir(q, k, sides) * r;
                if (prev != null)
                {
                    if (B.Carve > 0 && T.Intrudes((pts[i - 1] + pts[i]) * .5f, q, V(r, r, (pts[i] - pts[i - 1]).magnitude * .5f), B.Carve))
                    {
                        B.Carved++;
                        prev = ring;
                        continue;
                    }
                    for (int k = 0; k < sides; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, sides) + HornRingDir(q, k + 1, sides)).normalized;
                        int col; float sh;
                        if (nickel) HornPolishedNickel(n, out col, out sh);
                        else HornPolishedBrass(n, out col, out sh);
                        B.Quad(prev[k], prev[k + 1], ring[k + 1], ring[k], col, sh);
                    }
                }
                prev = ring;
            }
        }

        // Builds a smooth U-bend tuning slide with stepped nickel-silver ferrules and a pull-ring (or giant water key) at the apex.
        void HornTuningSlide(Vector3 baseA, Vector3 baseB, Vector3 dir, float straightLen, float r, int sides, bool withWaterKey = false)
        {
            dir.Normalize();
            Vector3 span = baseB - baseA;
            float halfGap = span.magnitude * .5f;
            Vector3 across = span.normalized;
            Vector3 bendCentre = (baseA + baseB) * .5f + dir * straightLen;

            var pts = new List<Vector3>(16);
            pts.Add(baseA);
            pts.Add(baseA + dir * (straightLen * .45f));
            pts.Add(baseA + dir * straightLen);
            const int ArcSteps = 8;
            for (int i = 1; i < ArcSteps; i++)
            {
                float a = Mathf.PI * i / ArcSteps;
                pts.Add(bendCentre - across * (Mathf.Cos(a) * halfGap) + dir * (Mathf.Sin(a) * halfGap));
            }
            pts.Add(baseB + dir * straightLen);
            pts.Add(baseB + dir * (straightLen * .45f));
            pts.Add(baseB);
            HornTubePath(pts.ToArray(), r, sides, false);

            // Stepped nickel-silver telescoping outer sleeves + brass trim rings on each straight leg.
            float sleeveA = straightLen * .22f, sleeveB = straightLen * .68f;
            foreach (var bPt in new[] { baseA, baseB })
            {
                Vector3 s0 = bPt + dir * sleeveA, s1 = bPt + dir * sleeveB;
                B.Prism(s0, s1, r + .65f, sides, HornNickelSilver, true);
                B.Prism(s0 - dir * .8f, s0 + dir * .9f, r + 1.05f, sides, Ferrule, true);
                B.Prism(s1 - dir * .9f, s1 + dir * .8f, r + 1.05f, sides, Ferrule, true);
            }

            // Cross brace uniting the two legs just before the U-bend.
            Vector3 brA = baseA + dir * (straightLen * .82f), brB = baseB + dir * (straightLen * .82f);
            HornBrace(brA, brB, r * .40f);

            // Pull-ring / finger hook at the U-bend apex (or a prominent top-mounted giant water key on the main slide!).
            Vector3 apex = bendCentre + dir * (halfGap + r * .6f);
            Vector3 normal = Vector3.Cross(dir, across).normalized;
            if (normal.y < 0) normal = -normal;
            if (withWaterKey)
            {
                // Place water key prominently on the upper-outer crest of the U-bend so it gleams from above and orbit shots!
                Vector3 keyPos = bendCentre + dir * halfGap + normal * (r * .95f);
                HornWaterKey(keyPos, dir, across, normal, r);
            }
            else
            {
                Quaternion rq = Quaternion.LookRotation(normal, dir);
                B.Prism(apex - dir * r * .2f, apex + dir * 2.5f, 1.1f, 8, Ferrule, true);
                Vector3 ringC = apex + dir * 5.5f;
                int segs = 10;
                for (int i = 0; i < segs; i++)
                {
                    Vector3 p0 = ringC + rq * (Quaternion.AngleAxis(360f * i / segs, Z) * Y * 3.4f);
                    Vector3 p1 = ringC + rq * (Quaternion.AngleAxis(360f * (i + 1) / segs, Z) * Y * 3.4f);
                    B.Prism(p0, p1, .75f, 6, HornBrassBright, false);
                }
            }
        }

        // Giant French-horn water key (spit valve): chimney, cork pad in brass cup, hinge saddle, spring, curved nickel lever & paddle.
        void HornWaterKey(Vector3 at, Vector3 outDir, Vector3 alongDir, Vector3 upDir, float tubeR)
        {
            Vector3 n = (upDir * .85f + outDir * .35f).normalized;
            Vector3 t = Vector3.Cross(n, alongDir).normalized;
            if (Vector3.Dot(t, outDir) < 0) t = -t;

            // Brass mounting saddle + drain chimney nipple.
            B.Prism(at - n * (tubeR * .45f), at + n * 3.8f, 2.7f, 10, HornBrassWarm, true, 2.1f);
            B.Prism(at + n * 3.4f, at + n * 4.4f, 2.4f, 10, Ferrule, true);

            // Warm cork sealing pad seated directly atop the chimney inside a turned brass cup.
            B.Prism(at + n * 4.4f, at + n * 6.0f, 2.3f, 10, HornCork, true);
            B.Prism(at + n * 5.8f, at + n * 7.2f, 2.7f, 10, HornBrassBright, true);

            // Hinge post saddle offset along the bend + coiled spring collar.
            Vector3 hingeBase = at + alongDir * 7.2f - n * 1.4f;
            Vector3 hingeTop = hingeBase + n * 7.8f;
            B.Prism(hingeBase, hingeTop, 1.6f, 8, HornBrassWarm, true, 1.15f);
            B.Prism(hingeTop - t * 2.4f, hingeTop + t * 2.4f, 1.5f, 8, Ferrule, true); // hinge barrel + spring

            // Curved nickel-silver lever arm from cup over hinge to ergonomic thumb paddle.
            Vector3 cupTop = at + n * 7.2f;
            Vector3 elbow = hingeTop + alongDir * 6.2f + n * 1.6f;
            Vector3 paddleTip = elbow + alongDir * 9.0f - n * 2.4f;
            B.Prism(cupTop, hingeTop + n * .4f, 1.0f, 8, HornNickelSilver, true);
            B.Prism(hingeTop + n * .4f, elbow, 1.0f, 8, HornNickelSilver, true);
            B.Prism(elbow, paddleTip, 1.0f, 8, HornNickelSilver, true);

            // Flattened thumb-key paddle at the tip.
            Quaternion pq = Quaternion.LookRotation((paddleTip - elbow).normalized, n);
            B.Box(paddleTip, V(5.2f, 1.1f, 5.8f), HornNickelBright, pq);
            B.Box(paddleTip - n * .48f, V(4.8f, .5f, 5.4f), HornNickelDark, pq);
        }

        // Sculpted hourglass French-horn brace with flared brass footplates and central nickel collar.
        void HornBrace(Vector3 a, Vector3 b, float r = 2.0f)
        {
            Vector3 d = b - a;
            float len = d.magnitude;
            if (len < 1f) return;
            Vector3 u = d / len;
            float foot = Mathf.Min(len * .22f, r * 2.0f);
            B.Prism(a, a + u * foot, r * 1.75f, 8, Ferrule, true, r * .72f);
            B.Prism(b - u * foot, b, r * .72f, 8, Ferrule, true, r * 1.75f);
            B.Prism(a + u * foot, b - u * foot, r * .72f, 8, HornBrassWarm, false);
            Vector3 mid = (a + b) * .5f;
            B.Prism(mid - u * (r * .7f), mid + u * (r * .7f), r * 1.25f, 8, HornNickelSilver, true);
        }

        // Sculpted beveled circumferential collar (3 quad strips: front slope, crest, back slope) — far cheaper than B.Ring!
        void HornCollar(float sCenter, float halfWidth, float rBase, float rPeak, int seg, bool inner, bool nickel)
        {
            float s0 = sCenter - halfWidth, s1 = sCenter - halfWidth * .45f, s2 = sCenter + halfWidth * .45f, s3 = sCenter + halfWidth;
            float[] ss = { s0, s1, s2, s3 };
            float[] rr = { rBase, rPeak, rPeak, rBase };
            var rings = new Vector3[4][];
            var frames = new Quaternion[4];
            for (int m = 0; m < 4; m++)
            {
                frames[m] = T.Frame(ss[m]);
                Vector3 c = T.At(ss[m]);
                rings[m] = new Vector3[seg + 1];
                for (int k = 0; k <= seg; k++) rings[m][k] = c + HornRingDir(frames[m], k, seg) * rr[m];
            }
            for (int m = 0; m < 3; m++)
            {
                float bevelShade = m == 1 ? 1.0f : (m == 0 ? .88f : .82f);
                for (int k = 0; k < seg; k++)
                {
                    Vector3 n = (HornRingDir(frames[m], k, seg) + HornRingDir(frames[m], k + 1, seg)).normalized;
                    int col; float sh;
                    if (nickel) HornPolishedNickel(inner ? -n : n, out col, out sh);
                    else if (inner) { col = m == 1 ? Ferrule : HornBrassInnerGlow; sh = bevelShade * (.86f + .14f * Mathf.Clamp01(Vector3.Dot(-n, HornSun) * .5f + .5f)); }
                    else HornPolishedBrass(n, out col, out sh);
                    B.Quad(rings[m][k], rings[m][k + 1], rings[m + 1][k + 1], rings[m + 1][k], col, sh * bevelShade);
                }
            }
        }

        // Raised 4-faced pyramid rivet stud on the inside of the brass tunnel (12 verts vs 24 for a box).
        void HornRivet(Vector3 pos, Vector3 inward, Vector3 tangent, Vector3 bitan, float halfBase, float height, int col)
        {
            Vector3 p0 = pos + tangent * halfBase + bitan * halfBase;
            Vector3 p1 = pos - tangent * halfBase + bitan * halfBase;
            Vector3 p2 = pos - tangent * halfBase - bitan * halfBase;
            Vector3 p3 = pos + tangent * halfBase - bitan * halfBase;
            Vector3 tip = pos + inward * height;
            B.Tri(p0, p1, tip, col, 1.0f);
            B.Tri(p1, p2, tip, col, .86f);
            B.Tri(p2, p3, tip, col, .74f);
            B.Tri(p3, p0, tip, col, .92f);
        }

        const float HornCupStart = 62f;
        void Horn()
        {
            HornIn = T.ControlS[T.HornIn] - 10;
            HornOut = T.ControlS[T.HornOut];
            B.Carve = 0;

            // ================================================================ 1. SILVER MOUTHPIECE & LEADPIPE RECEIVER
            const int MpSeg = 24;
            const float MpStart = HornCupStart; // starts at HornIn - 62
            const float MpCupEnd = 22f; // silver cup transitions to brass receiver at HornIn - 22

            // Swept double-walled mouthpiece cup (silver exterior + cooler shaded silver interior).
            Vector3[] prevOut = null, prevIn = null;
            for (int step = 0; step <= 10; step++)
            {
                float u = step / 10f;
                float s = HornIn - Mathf.Lerp(MpStart, MpCupEnd, u);
                float smooth = u * u * (3f - 2f * u);
                float rIn = Mathf.Lerp(26.0f, 16.4f, smooth);
                float wall = Mathf.Lerp(3.2f, 1.5f, u) + (step == 0 ? 1.8f : 0f);
                float rOut = rIn + wall;
                Quaternion q = T.Frame(s);
                Vector3 c = T.At(s);
                var ringOut = new Vector3[MpSeg + 1];
                var ringIn = new Vector3[MpSeg + 1];
                for (int k = 0; k <= MpSeg; k++)
                {
                    Vector3 dir = HornRingDir(q, k, MpSeg);
                    ringOut[k] = c + dir * rOut;
                    ringIn[k] = c + dir * rIn;
                }
                if (prevOut != null)
                {
                    for (int k = 0; k < MpSeg; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, MpSeg) + HornRingDir(q, k + 1, MpSeg)).normalized;
                        HornPolishedNickel(n, out int co, out float so);
                        if (step == 3 || step == 7) { co = HornNickelBright; so = Mathf.Min(1f, so * 1.05f); }
                        B.Quad(prevOut[k], prevOut[k + 1], ringOut[k + 1], ringOut[k], co, so);
                        HornGullet(u, k, MpSeg, out int ci, out float si);
                        B.Quad(prevIn[k], ringIn[k], ringIn[k + 1], prevIn[k + 1], ci, si);
                    }
                }
                prevOut = ringOut; prevIn = ringIn;
            }

            // Teeth lie along the wall behind the rim, all the way round, long and short in turn.
            for (int k = 0; k < MpSeg; k++)
            {
                float a = 360f / MpSeg, len = k % 2 == 0 ? 15f : 9f, back = HornIn - MpStart + .6f; float ur = len / (MpStart - MpCupEnd), rTip = Mathf.Lerp(26f, 16.4f, ur * ur * (3f - 2f * ur)) - .5f;
                Quaternion q0 = T.Frame(back), q1 = T.Frame(back + len); Vector3 c0 = T.At(back);
                Vector3 l = c0 + q0 * (Quaternion.AngleAxis((k + .04f) * a, Z) * Y) * 25.6f, r = c0 + q0 * (Quaternion.AngleAxis((k + .96f) * a, Z) * Y) * 25.6f, mid = c0 + q0 * (Quaternion.AngleAxis((k + .5f) * a, Z) * Y) * 24.4f;
                Vector3 tip = T.At(back + len) + q1 * (Quaternion.AngleAxis((k + .5f) * a, Z) * Y) * rTip;
                B.Tri(l, tip, mid, 0xfff2d8, .98f); B.Tri(mid, tip, r, 0xe8cfae, .90f);
            }

            // Rounded rolled mouthpiece rim (smooth 24-seg torus profile at s = HornIn - MpStart).
            {
                float sRim = HornIn - MpStart;
                Quaternion qr = T.Frame(sRim);
                Vector3 cr = T.At(sRim), fwd = qr * Z;
                float rMid = 28.4f, tubeR = 2.6f;
                const int RimProf = 6;
                var torus = new Vector3[MpSeg + 1][];
                for (int k = 0; k <= MpSeg; k++)
                {
                    Vector3 rad = HornRingDir(qr, k, MpSeg);
                    torus[k] = new Vector3[RimProf + 1];
                    for (int m = 0; m <= RimProf; m++)
                    {
                        float a = m * 2f * Mathf.PI / RimProf;
                        torus[k][m] = cr + rad * (rMid + Mathf.Cos(a) * tubeR) + fwd * (Mathf.Sin(a) * tubeR);
                    }
                }
                for (int k = 0; k < MpSeg; k++)
                {
                    Vector3 rad = (HornRingDir(qr, k, MpSeg) + HornRingDir(qr, k + 1, MpSeg)).normalized;
                    for (int m = 0; m < RimProf; m++)
                    {
                        float a = (m + .5f) * 2f * Mathf.PI / RimProf;
                        Vector3 n = (rad * Mathf.Cos(a) + fwd * Mathf.Sin(a)).normalized;
                        HornPolishedNickel(n, out int col, out float sh);
                        B.Quad(torus[k][m], torus[k + 1][m], torus[k + 1][m + 1], torus[k][m + 1], col, sh);
                    }
                }
            }

            // Decorative lathe-turned silver beads on mouthpiece exterior + brass leadpipe receiver ferrule (HornIn - 22 to HornIn).
            HornCollar(HornIn - 48f, 1.8f, 26.8f, 28.6f, MpSeg, false, true);
            HornCollar(HornIn - 32f, 1.6f, 21.4f, 23.0f, MpSeg, false, true);

            prevOut = null; prevIn = null;
            for (int step = 0; step <= 4; step++)
            {
                float u = step / 4f;
                float s = HornIn - Mathf.Lerp(MpCupEnd, 0f, u);
                float rIn = Mathf.Lerp(16.4f, 15.6f, u);
                float rOut = (step <= 2 ? 19.2f : 16.6f);
                Quaternion q = T.Frame(s);
                Vector3 c = T.At(s);
                var ringOut = new Vector3[MpSeg + 1];
                var ringIn = new Vector3[MpSeg + 1];
                for (int k = 0; k <= MpSeg; k++)
                {
                    Vector3 dir = HornRingDir(q, k, MpSeg);
                    ringOut[k] = c + dir * rOut;
                    ringIn[k] = c + dir * rIn;
                }
                if (prevOut != null)
                {
                    for (int k = 0; k < MpSeg; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, MpSeg) + HornRingDir(q, k + 1, MpSeg)).normalized;
                        int co; float so;
                        if (step == 1) HornPolishedNickel(n, out co, out so);
                        else HornPolishedBrass(n, out co, out so);
                        B.Quad(prevOut[k], prevOut[k + 1], ringOut[k + 1], ringOut[k], co, so);
                        HornThroat(-.05f, k, MpSeg, out int ci, out float si);
                        B.Scaled(prevIn[k + 1], prevIn[k], ringIn[k], ringIn[k + 1], ci, si, new Vector2((k + 1) * 14f / MpSeg, (step - 5) * .55f), new Vector2(k * 14f / MpSeg, (step - 4) * .55f));
                    }
                }
                prevOut = ringOut; prevIn = ringIn;
            }
            HornCollar(HornIn - MpCupEnd, 1.4f, 17.6f, 20.2f, MpSeg, false, false);
            HornCollar(HornIn - 11f, 1.5f, 16.5f, 19.6f, MpSeg, false, true);

            B.Bake("Horn mouthpiece", O);

            // ================================================================ 2. MAIN BRASS COIL TUNNEL (double-walled, banded, riveted)
            const int TubeSeg = 18;
            const float RIn = 15.6f, ROut = 16.5f;
            float coilLen = HornOut - HornIn;
            int coilSteps = Mathf.Max(44, Mathf.RoundToInt(coilLen / 11.0f)); // ~58 smooth segments around the 640 m coil

            prevOut = null; prevIn = null;
            for (int step = 0; step <= coilSteps; step++)
            {
                float s = Mathf.Lerp(HornIn, HornOut, step / (float)coilSteps);
                Quaternion q = T.Frame(s);
                Vector3 c = T.At(s);
                var ringOut = new Vector3[TubeSeg + 1];
                var ringIn = new Vector3[TubeSeg + 1];
                for (int k = 0; k <= TubeSeg; k++)
                {
                    Vector3 dir = HornRingDir(q, k, TubeSeg);
                    ringOut[k] = c + dir * ROut;
                    ringIn[k] = c + dir * RIn;
                }
                if (prevOut != null)
                {
                    float bandTone = (step % 4 == 0) ? 1.04f : (step % 2 == 0 ? .97f : .92f);
                    for (int k = 0; k < TubeSeg; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, TubeSeg) + HornRingDir(q, k + 1, TubeSeg)).normalized;
                        HornPolishedBrass(n, out int co, out float so);
                        if (step % 6 == 0) { so = Mathf.Min(1f, so * 1.05f); }
                        B.Quad(prevOut[k], prevOut[k + 1], ringOut[k + 1], ringOut[k], co, so);

                        HornThroat((step - 1) / (float)coilSteps, k, TubeSeg, out int ci, out float si);
                        B.Scaled(prevIn[k + 1], prevIn[k], ringIn[k], ringIn[k + 1], ci, si, new Vector2((k + 1) * 14f / TubeSeg, (step - 1) * 1.6f), new Vector2(k * 14f / TubeSeg, step * 1.6f));
                    }
                }
                prevOut = ringOut; prevIn = ringIn;
            }

            // Sculpted outer ferrule collars and glowing inner bands + rivet rows!
            int bandCount = Mathf.RoundToInt(coilLen / 24f);
            for (int b = 0; b <= bandCount; b++)
            {
                float s = Mathf.Lerp(HornIn + 6f, HornOut - 6f, b / (float)bandCount);
                bool major = b % 3 == 0;
                HornCollar(s, major ? 2.4f : 1.5f, ROut - .10f, ROut + (major ? 1.25f : .65f), TubeSeg, false, major);
                // Seat inner band base slightly inside the outer wall (RIn + 0.15) for zero hairline gaps on curves.
                HornCollar(s, major ? 1.9f : 1.2f, RIn + .15f, RIn - (major ? .50f : .34f), TubeSeg, true, false);

                Quaternion qb = T.Frame(s);
                Vector3 cb = T.At(s);
                Vector3 fwd = qb * Z;
                int rivetCount = major ? 12 : 9;
                float rivetOffset = major ? 2.5f : 1.8f;
                int rivetCol = major ? HornNickelBright : HornBrassSpec;
                for (int r = 0; r < rivetCount; r++)
                {
                    float ang = (r + (b % 2) * .5f) * 360f / rivetCount;
                    Vector3 radial = qb * (Quaternion.AngleAxis(ang, Z) * Y);
                    Vector3 tang = Vector3.Cross(fwd, radial).normalized;
                    Vector3 basePt = cb + radial * (RIn - .02f);
                    HornRivet(basePt + fwd * rivetOffset, -radial, fwd, tang, .46f, .40f, rivetCol);
                    if (major) HornRivet(basePt - fwd * rivetOffset, -radial, fwd, tang, .46f, .40f, rivetCol);
                }
            }

            // 4 continuous smooth inner longitudinal brass speed-ribs (every step so they hug the curve cleanly!).
            for (int r = 0; r < 4; r++)
            {
                float ang = 45f + 90f * r;
                Vector3 pA = O, pB = O, pC = O;
                bool has = false;
                for (int step = 0; step <= coilSteps; step++)
                {
                    float s = Mathf.Lerp(HornIn, HornOut, step / (float)coilSteps);
                    Quaternion q = T.Frame(s);
                    Vector3 c = T.At(s);
                    Vector3 rad = q * (Quaternion.AngleAxis(ang, Z) * Y);
                    Vector3 tan = Vector3.Cross(q * Z, rad).normalized;
                    Vector3 cA = c + rad * (RIn + .08f) - tan * .52f;
                    Vector3 cB = c + rad * (RIn - .38f);
                    Vector3 cC = c + rad * (RIn + .08f) + tan * .52f;
                    if (has)
                    {
                        B.Quad(pA, pB, cB, cA, HornBrassSpec, .94f);
                        B.Quad(pB, pC, cC, cB, HornBrassInnerGlow, .84f);
                    }
                    pA = cA; pB = cB; pC = cC; has = true;
                }
            }

            B.Bake("Horn tubing", O);

            // ================================================================ 3. ROTARY VALVES, TUNING SLIDES, BRACES & WATER KEY
            Vector3 hub = V(490, -27, 700);
            B.Carve = 13.5f; // safely outside the 10.5 m gate rings while letting slide bends connect cleanly

            // Three primary rotary valve casings + 4th Bb/F trigger rotor casing.
            Vector3 rowAxis = V(.96f, 0, -.28f).normalized;
            Vector3 rowPerp = Vector3.Cross(Y, rowAxis).normalized; // points roughly South-West (-Z, -X)
            var valvePos = new Vector3[4];
            for (int v = 0; v < 3; v++) valvePos[v] = hub + rowAxis * ((v - 1) * 24f);
            valvePos[3] = hub - rowAxis * 34f - rowPerp * 19f - Y * 1.5f;

            // Connecting bridge tubes uniting the 4 valve casings into one rigid mechanical block.
            for (int v = 0; v < 2; v++)
            {
                B.Prism(valvePos[v] + Y * 5f, valvePos[v + 1] + Y * 5f, 3.6f, 8, HornBrassWarm, false);
                B.Prism(valvePos[v] - Y * 5f, valvePos[v + 1] - Y * 5f, 3.6f, 8, HornBrassWarm, false);
            }
            B.Prism(valvePos[0], valvePos[3], 3.8f, 8, HornBrassWarm, false);

            // Shared horizontal nickel-silver lever hinge rod & mounting saddles in front of the 3 main valves.
            Vector3 rodStart = valvePos[0] + rowPerp * 26f + Y * 13f - rowAxis * 12f;
            Vector3 rodEnd = valvePos[2] + rowPerp * 26f + Y * 13f + rowAxis * 12f;
            B.Prism(rodStart, rodEnd, 1.45f, 10, HornNickelSilver, true);
            B.Prism(rodStart - rowAxis * 1.2f, rodStart + rowAxis * .5f, 2.2f, 10, Ferrule, true);
            B.Prism(rodEnd - rowAxis * .5f, rodEnd + rowAxis * 1.2f, 2.2f, 10, Ferrule, true);

            for (int v = 0; v < 4; v++)
            {
                Vector3 p = valvePos[v];
                bool thumb = v == 3;
                float vr = thumb ? 8.2f : 9.6f;
                float vh = thumb ? 13.5f : 15.5f;

                // Main cylindrical brass rotor casing + top/bottom beveled brass rims.
                B.Prism(p - Y * vh, p + Y * vh, vr, 14, Brass, true);
                B.Prism(p + Y * (vh - 1.6f), p + Y * (vh + .4f), vr + 1.0f, 14, HornBrassBright, true);
                B.Prism(p - Y * (vh + .4f), p - Y * (vh - 1.6f), vr + 1.0f, 14, HornBrassWarm, true);
                B.Prism(p - Y * 1.4f, p + Y * 1.4f, vr + .45f, 14, Ferrule, false);

                // Stepped nickel-silver valve cap (top & bottom) with recessed bearing hub & central brass rotor screw.
                B.Prism(p + Y * (vh + .4f), p + Y * (vh + 2.2f), vr + .4f, 14, HornNickelSilver, true, vr - .6f);
                B.Prism(p + Y * (vh + 2.2f), p + Y * (vh + 3.4f), vr * .56f, 12, HornNickelBright, true, vr * .48f);
                B.Prism(p + Y * (vh + 3.4f), p + Y * (vh + 4.4f), vr * .22f, 8, HornBrassSpec, true);
                B.Prism(p - Y * (vh + 2.0f), p - Y * (vh + .4f), vr - .4f, 12, HornNickelDark, true, vr + .3f);
                B.Prism(p - Y * (vh + 2.8f), p - Y * (vh + 2.0f), vr * .45f, 10, HornBrassWarm, true);

                // Stop-arm plate + twin cork bumper posts atop the rotor spindle.
                Vector3 armDir = thumb ? (-rowAxis * .6f + rowPerp * .8f).normalized : rowPerp;
                Vector3 armSide = Vector3.Cross(Y, armDir).normalized;
                Quaternion armQ = Quaternion.LookRotation(armDir, Y);
                B.Box(p + Y * (vh + 4.1f) + armDir * 3.0f, V(3.2f, 1.1f, 7.2f), HornNickelBright, armQ);
                B.Prism(p + Y * (vh + 2.2f) + armDir * 5.2f + armSide * 3.4f, p + Y * (vh + 4.6f) + armDir * 5.2f + armSide * 3.4f, 1.0f, 6, HornCork, true);
                B.Prism(p + Y * (vh + 2.2f) + armDir * 5.2f - armSide * 3.4f, p + Y * (vh + 4.6f) + armDir * 5.2f - armSide * 3.4f, 1.0f, 6, HornCork, true);

                if (!thumb)
                {
                    Vector3 pivot = p + rowPerp * 26f + Y * 13f;
                    B.Prism(p + rowPerp * vr + Y * 8f, pivot - Y * 1.4f, 1.6f, 8, HornBrassWarm, true);
                    B.Prism(pivot - rowAxis * 2.4f, pivot + rowAxis * 2.4f, 2.3f, 10, Ferrule, true);

                    // Curved chrome mechanical linkage rod from rotor stop-arm to lever hinge.
                    Vector3 linkStart = p + Y * (vh + 4.4f) + armDir * 5.6f;
                    Vector3 linkMid = Vector3.Lerp(linkStart, pivot + Y * 2.4f, .5f) + Y * 2.2f;
                    B.Prism(linkStart, linkMid, .95f, 8, HornNickelBright, true);
                    B.Prism(linkMid, pivot + Y * 1.6f, .95f, 8, HornNickelBright, true);
                    B.Box(linkStart, V(2.4f, 2.2f, 2.4f), Ferrule, armQ);

                    // Sculpted tapered teardrop finger paddle (spatula) fanning gracefully outward from the hinge rod!
                    float fanDeg = (v - 1) * 7f;
                    Quaternion paddleQ = Quaternion.AngleAxis(fanDeg, Y) * Quaternion.LookRotation(rowPerp, Y) * Quaternion.Euler(14f, 0, 0);
                    Vector3 pFwd = paddleQ * Z, pUp = paddleQ * Y;
                    // Continuous lever shank cleanly joining hinge barrel to tapered spatula blade.
                    B.Prism(pivot + Y * .8f, pivot + Y * .8f + pFwd * 15.5f, 1.3f, 8, HornNickelSilver, true);
                    // Tapered waist transitioning into wider rounded spatula plate.
                    Vector3 waistC = pivot + Y * .8f + pFwd * 14.5f;
                    B.Box(waistC, V(4.6f, 1.25f, 7.5f), HornNickelSilver, paddleQ);
                    Vector3 bladeC = pivot + Y * .8f + pFwd * 23.0f;
                    B.Box(bladeC, V(7.6f, 1.25f, 14.0f), HornNickelBright, paddleQ);
                    B.Box(bladeC + pUp * .68f, V(6.2f, .45f, 11.8f), HornNickelSilver, paddleQ);
                    B.Box(bladeC - pUp * .68f, V(6.8f, .55f, 12.6f), HornNickelDark, paddleQ);
                    B.Prism(bladeC + pFwd * 6.8f - pUp * .65f, bladeC + pFwd * 6.8f + pUp * .65f, 3.8f, 12, HornNickelBright, true); // smooth rounded spatulate tip!
                }
                else
                {
                    Vector3 tPivot = p + armDir * 16f + Y * 11f;
                    B.Prism(p + armDir * vr + Y * 6f, tPivot - Y * 1.2f, 1.5f, 8, HornBrassWarm, true);
                    B.Prism(p + Y * (vh + 4.2f) + armDir * 5.2f, tPivot + Y * 1.2f, .95f, 8, HornNickelBright, true);
                    Quaternion tq = Quaternion.LookRotation(armDir, Y) * Quaternion.Euler(18f, 0, 0);
                    Vector3 tBlade = tPivot + tq * Z * 12f + Y * 1.2f;
                    B.Prism(tPivot + Y * .8f, tBlade - tq * Z * 3f, 1.2f, 8, HornNickelSilver, true);
                    B.Box(tBlade, V(6.2f, 1.2f, 10.5f), HornNickelBright, tq);
                    B.Box(tBlade - tq * Y * .65f, V(5.6f, .5f, 9.5f), HornNickelDark, tq);
                    B.Prism(tBlade + tq * Z * 5.0f - tq * Y * .6f, tBlade + tq * Z * 5.0f + tq * Y * .6f, 3.1f, 10, HornNickelBright, true);
                }
            }

            // Four staggered tuning slide U-bends radiating from the valve cluster (authentic double-horn silhouette!).
            // 1. Main tuning slide (West-SW) with the giant top-mounted Water Key!
            Vector3 mainDir = V(-.92f, .04f, -.39f).normalized;
            Vector3 mainPerp = Vector3.Cross(Y, mainDir).normalized;
            HornTuningSlide(valvePos[0] - Y * 4f + mainPerp * 7.5f, valvePos[0] - Y * 4f - mainPerp * 7.5f, mainDir, 44f, 4.4f, 10, true);

            // 2. 1st valve slide (North-West, medium length).
            Vector3 s1Dir = V(-.34f, -.08f, .94f).normalized;
            Vector3 s1Perp = Vector3.Cross(Y, s1Dir).normalized;
            HornTuningSlide(valvePos[0] + Y * 3f + s1Perp * 6.2f, valvePos[0] + Y * 3f - s1Perp * 6.2f, s1Dir, 42f, 3.6f, 8, false);

            // 3. 2nd valve slide (short iconic center crook extending South).
            Vector3 s2Dir = V(.16f, .06f, -.98f).normalized;
            Vector3 s2Perp = Vector3.Cross(Y, s2Dir).normalized;
            HornTuningSlide(valvePos[1] - Y * 6f + s2Perp * 5.4f, valvePos[1] - Y * 6f - s2Perp * 5.4f, s2Dir, 24f, 3.4f, 8, false);

            // 4. 3rd valve slide (North-East, long sweeping crook).
            Vector3 s3Dir = V(.56f, -.12f, .82f).normalized;
            Vector3 s3Perp = Vector3.Cross(Y, s3Dir).normalized;
            HornTuningSlide(valvePos[2] + Y * 2f + s3Perp * 6.6f, valvePos[2] + Y * 2f - s3Perp * 6.6f, s3Dir, 48f, 3.6f, 8, false);

            // 5. Secondary F-branch curved brass wrap sweeping behind the valve cluster toward the East coil.
            {
                var wrapPts = new List<Vector3>();
                for (int i = 0; i <= 10; i++)
                {
                    float a = Mathf.Lerp(-.85f, 1.35f, i / 10f);
                    float rr = Mathf.Lerp(54f, 64f, Mathf.Sin(i / 10f * Mathf.PI));
                    wrapPts.Add(hub + V(Mathf.Cos(a) * rr, Mathf.Lerp(-8f, -18f, i / 10f), Mathf.Sin(a) * rr));
                }
                HornTubePath(wrapPts.ToArray(), 3.8f, 8, false);
                HornTubePath(new[] { valvePos[2] - Y * 4f, wrapPts[0] }, 3.8f, 8, false);
                HornTubePath(new[] { valvePos[3] - Y * 4f, wrapPts[wrapPts.Count - 1] }, 3.8f, 8, false);
            }

            // Structural flanged hourglass braces tying the LOWER half of the valve casings cleanly onto the outer coil wall!
            // Projecting step-back onto the tube's perpendicular plane ensures footplates seat on ROut without poking inside RIn!
            B.Carve = 11.0f;
            float[] braceFracs = { .08f, .24f, .42f, .58f, .76f, .92f };
            for (int i = 0; i < braceFracs.Length; i++)
            {
                float s = Mathf.Lerp(HornIn + 20f, HornOut - 20f, braceFracs[i]);
                Vector3 coilC = T.At(s), fwd = T.Forward(s);
                Vector3 anchor = valvePos[i % 3] - Y * 7.5f;
                Vector3 toCoil = coilC - anchor;
                float dist = toCoil.magnitude;
                if (dist > 30f)
                {
                    Vector3 u = toCoil / dist;
                    float sinA = Mathf.Max(.45f, (u - fwd * Vector3.Dot(u, fwd)).magnitude);
                    Vector3 endAtWall = coilC - u * ((ROut + .25f) / sinA);
                    Vector3 startAtValve = anchor + u * 9.2f;
                    HornBrace(startAtValve, endAtWall, 2.1f);
                }
            }

            // Inter-coil vertical braces uniting the upper leadpipe branch to the lower bell branch where they overlap!
            for (int i = 0; i < 3; i++)
            {
                float sTop = HornIn + 2f + i * 24f;
                float sBot = HornOut + 2f + i * 24f;
                Vector3 pTop = T.At(sTop), pBot = T.At(sBot);
                Vector3 span = pTop - pBot;
                float d = span.magnitude;
                if (d > ROut * 2.25f)
                {
                    Vector3 u = span / d;
                    Vector3 fTop = T.Forward(sTop), fBot = T.Forward(sBot);
                    float sinTop = Mathf.Max(.55f, (u - fTop * Vector3.Dot(u, fTop)).magnitude);
                    float sinBot = Mathf.Max(.55f, (u - fBot * Vector3.Dot(u, fBot)).magnitude);
                    HornBrace(pBot + u * ((ROut + .45f) / sinBot), pTop - u * ((ROut + .45f) / sinTop), 2.0f);
                }
            }

            B.Carve = 0;
            B.Bake("Horn valves", O);

            // ================================================================ 4. MONUMENTAL ENGRAVED BELL WITH ROLLED RIM & GARLAND
            // Bessel-like flare (t^4.2) + authentic outward Eastward sweep (-T.Right(s)) clears the upper coil 100% cleanly!
            // Both outer shell and inner B.Cone shell share exact BellCentre(t) and BellFrame(t) so they stay 100% concentric!
            const float BellLen = 96f;
            const int BellSeg = 32;
            const int BellSteps = 18;

            static float BellOuterR(float t) => 16.5f + 44.0f * Mathf.Pow(t, 4.2f); // 121 m diameter mouth!
            Vector3 BellCentre(float t)
            {
                float s = HornOut + t * BellLen;
                return T.At(s) - T.Right(s) * (14f * t * t * t);
            }
            Quaternion BellFrame(float t)
            {
                float t0 = Mathf.Max(0f, t - .015f), t1 = Mathf.Min(1f, t + .015f);
                Vector3 fwd = (BellCentre(t1) - BellCentre(t0)).normalized;
                return Quaternion.LookRotation(fwd, T.Up(HornOut + t * BellLen));
            }

            // 4a. Outer polished brass shell + contrasting nickel-silver garland band + geometric engraved-look filigree bands (no text!).
            Vector3[] prevBell = null;
            for (int step = 0; step <= BellSteps; step++)
            {
                float t = step / (float)BellSteps;
                float r = BellOuterR(t);
                Quaternion q = BellFrame(t);
                Vector3 c = BellCentre(t);
                var ring = new Vector3[BellSeg + 1];
                for (int k = 0; k <= BellSeg; k++) ring[k] = c + HornRingDir(q, k, BellSeg) * r;
                if (prevBell != null)
                {
                    float tMid = (step - .5f) / BellSteps;
                    bool isGarland = tMid >= .83f;
                    bool isEngravedRim = step == BellSteps - 1;
                    bool isEngravedMid = step == 12;
                    bool isLacquerStripe = step == 6 || step == 14;

                    for (int k = 0; k < BellSeg; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, BellSeg) + HornRingDir(q, k + 1, BellSeg)).normalized;
                        int col; float sh;
                        if (isGarland)
                        {
                            HornPolishedNickel(n, out col, out sh);
                            if (isEngravedRim)
                            {
                                col = (k % 2 == 0) ? HornNickelBright : Ferrule;
                                sh *= (k % 2 == 0) ? 1.0f : .84f;
                            }
                        }
                        else
                        {
                            HornPolishedBrass(n, out col, out sh);
                            if (isEngravedMid)
                            {
                                col = (k % 2 == 0) ? HornBrassSpec : HornBrassShadow;
                                sh *= (k % 2 == 0) ? 1.0f : .82f;
                            }
                            else if (isLacquerStripe)
                            {
                                col = HornBrassSpec;
                                sh = Mathf.Min(1f, sh * 1.06f);
                            }
                        }
                        B.Quad(prevBell[k], prevBell[k + 1], ring[k + 1], ring[k], col, sh);
                    }
                }
                prevBell = ring;
            }

            // Engraved-look raised diamond filigree accents around the bell garland (geometric chevrons, zero text!).
            {
                float t0 = .865f, t1 = .915f, t2 = .965f;
                Quaternion q0 = BellFrame(t0), q1 = BellFrame(t1), q2 = BellFrame(t2);
                Vector3 c0 = BellCentre(t0), c1 = BellCentre(t1), c2 = BellCentre(t2);
                float r0 = BellOuterR(t0) + .35f, r1 = BellOuterR(t1) + .45f, r2 = BellOuterR(t2) + .35f;
                for (int k = 0; k < BellSeg; k++)
                {
                    float aL = k * 360f / BellSeg, aM = (k + .5f) * 360f / BellSeg, aR = (k + 1) * 360f / BellSeg;
                    Vector3 dL = q1 * (Quaternion.AngleAxis(aL, Z) * Y);
                    Vector3 dM0 = q0 * (Quaternion.AngleAxis(aM, Z) * Y);
                    Vector3 dM2 = q2 * (Quaternion.AngleAxis(aM, Z) * Y);
                    Vector3 dR = q1 * (Quaternion.AngleAxis(aR, Z) * Y);
                    B.Quad(c0 + dM0 * r0, c1 + dR * r1, c2 + dM2 * r2, c1 + dL * r1, k % 2 == 0 ? HornBrassWarm : HornBrassBright, .94f);
                }
            }

            // Raised garland border bead at t = 0.83 and decorative throat collar at t = 0.35 (following bell flare & sweep!).
            void BellBand(float tc, float dt, float bump, int seg, bool nickel)
            {
                float[] tt = { tc - dt, tc - dt * .4f, tc + dt * .4f, tc + dt };
                float[] off = { -.1f, bump, bump, -.1f };
                var rings = new Vector3[4][];
                var frames = new Quaternion[4];
                for (int m = 0; m < 4; m++)
                {
                    frames[m] = BellFrame(tt[m]);
                    Vector3 cm = BellCentre(tt[m]);
                    float rm = BellOuterR(tt[m]) + off[m];
                    rings[m] = new Vector3[seg + 1];
                    for (int k = 0; k <= seg; k++) rings[m][k] = cm + HornRingDir(frames[m], k, seg) * rm;
                }
                for (int m = 0; m < 3; m++)
                {
                    float bs = m == 1 ? 1.0f : (m == 0 ? .90f : .82f);
                    for (int k = 0; k < seg; k++)
                    {
                        Vector3 n = (HornRingDir(frames[m], k, seg) + HornRingDir(frames[m], k + 1, seg)).normalized;
                        int col; float sh;
                        if (nickel) HornPolishedNickel(n, out col, out sh);
                        else HornPolishedBrass(n, out col, out sh);
                        B.Quad(rings[m][k], rings[m][k + 1], rings[m + 1][k + 1], rings[m + 1][k], col, sh * bs);
                    }
                }
            }
            BellBand(.83f, .016f, 1.45f, BellSeg, false);
            BellBand(.35f, .018f, 1.05f, 24, true);

            // 4b. Darker inside bell gradient using B.Cone(..., colour2) from rich burnished throat to glowing golden mouth!
            // Concentric offset of 1.35 m inside BellOuterR guarantees zero outer-garland bleed-through from every angle!
            // Rays from the throat out to the fangs.
            int[] innerGradA = { 0xffa51e, 0xffa51e, 0xffae22, 0xffb526, 0xffbd2a, 0xffc52e, 0xffcc34, 0xffd23a };
            int[] innerGradB = { 0xff7a20, 0xff7420, 0xff6a24, 0xff5c2c, 0xff4e34, 0xfa3d42, 0xf0304e, 0xe8265a };
            const float WallGap = 1.35f;
            const int ThroatSteps = 6;
            Vector3[] prevInBell = null;
            for (int step = 0; step <= ThroatSteps; step++)
            {
                float t = step / (float)BellSteps;
                Quaternion q = BellFrame(t);
                Vector3 c = BellCentre(t);
                float rIn = BellOuterR(t) - Mathf.Lerp(.9f, WallGap, step / (float)ThroatSteps);
                var ring = new Vector3[BellSeg + 1];
                for (int k = 0; k <= BellSeg; k++) ring[k] = c + HornRingDir(q, k, BellSeg) * rIn;
                if (prevInBell != null)
                {
                    int gi = Mathf.Clamp(Mathf.FloorToInt((step - 1) / (float)BellSteps * innerGradA.Length), 0, innerGradA.Length - 1);
                    for (int k = 0; k < BellSeg; k++)
                    {
                        Vector3 n = (HornRingDir(q, k, BellSeg) + HornRingDir(q, k + 1, BellSeg)).normalized;
                        float sh = .60f + .40f * Mathf.Clamp01(Vector3.Dot(n, HornSun) * .5f + .5f);
                        B.Quad(prevInBell[k], ring[k], ring[k + 1], prevInBell[k + 1], k % 2 == 1 ? innerGradB[gi] : innerGradA[gi], sh);
                    }
                }
                prevInBell = ring;
            }
            for (int step = ThroatSteps; step < BellSteps; step++)
            {
                float t0 = step / (float)BellSteps, t1 = (step + 1) / (float)BellSteps;
                Vector3 p0 = BellCentre(t0), p1 = BellCentre(t1);
                Vector3 segVec = p1 - p0;
                float dist = segVec.magnitude;
                Vector3 dir = segVec / dist;
                Quaternion qSeg = Quaternion.LookRotation(dir, T.Up(HornOut + (t0 + t1) * .5f * BellLen));
                float rIn0 = BellOuterR(t0) - WallGap;
                float rIn1 = BellOuterR(t1) - WallGap;
                float slope = (rIn1 - rIn0) / dist;
                float pad = .25f;
                int gi = Mathf.Clamp(Mathf.FloorToInt(t0 * innerGradA.Length), 0, innerGradA.Length - 1);
                B.Cone(p0 - dir * pad, qSeg, Mathf.Max(14f, rIn0 - slope * pad), rIn1 + slope * pad, dist + pad * 2f, innerGradA[gi], BellSeg, innerGradB[gi]);
            }

            // 4c. Smooth rolled rim bead (torus swept all 32 segments around the giant bell mouth, aligned with BellFrame(1)!).
            {
                Quaternion qr = BellFrame(1f);
                Vector3 cr = BellCentre(1f), fwd = qr * Z;
                float rMid = BellOuterR(1f) - .65f, beadR = 2.4f;
                const int BeadProf = 6;
                var torus = new Vector3[BellSeg + 1][];
                for (int k = 0; k <= BellSeg; k++)
                {
                    Vector3 rad = HornRingDir(qr, k, BellSeg);
                    torus[k] = new Vector3[BeadProf + 1];
                    for (int m = 0; m <= BeadProf; m++)
                    {
                        float a = m * 2f * Mathf.PI / BeadProf;
                        torus[k][m] = cr + rad * (rMid + Mathf.Cos(a) * beadR) + fwd * (Mathf.Sin(a) * beadR);
                    }
                }
                for (int k = 0; k < BellSeg; k++)
                {
                    Vector3 rad = (HornRingDir(qr, k, BellSeg) + HornRingDir(qr, k + 1, BellSeg)).normalized;
                    for (int m = 0; m < BeadProf; m++)
                    {
                        float a = (m + .5f) * 2f * Mathf.PI / BeadProf;
                        Vector3 n = (rad * Mathf.Cos(a) + fwd * Mathf.Sin(a)).normalized;
                        int col = (m == 0 || m == 1 || m == 5) ? HornBrassSpec : Ferrule;
                        float sh = .76f + .24f * Mathf.Clamp01(Vector3.Dot(n, HornSun) * .5f + .5f);
                        B.Quad(torus[k][m], torus[k + 1][m], torus[k + 1][m + 1], torus[k][m + 1], col, sh);
                    }
                }
            }

            HornFangs(BellCentre(1f), BellFrame(1f), BellOuterR(1f));
            B.Bake("Horn bell", O);
            HornPrints();
        }
    }
}
#endif
