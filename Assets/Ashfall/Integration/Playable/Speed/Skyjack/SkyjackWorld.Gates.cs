#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // Tambourine & championship gate palette (Gate-prefixed to avoid collisions across partial SkyjackWorld files).
        const int GateWoodOuter = 0x8e4222, GateWoodInner = 0xdba45e, GateWoodSlot = 0x6b2f16,
            GateParchment = 0xf5e7ca, GateGlow = 0x16f8ff,
            GateBandTeal = 0x0a8fb2, GateRimDark = 0x142c44,
            GatePinSteel = 0x263140, GatePennantRed = 0xf22e48, GatePennantTeal = 0x10b8d8,
            GateGoldBright = 0xffd23f, GateGoldDeep = 0xc68616, GateGoldAmber = 0xff9a1f,
            GateSparkleWhite = 0xffffff, GateSparkleIce = 0xe4f5ff;

        static readonly Vector3 GateSun = new Vector3(.35f, .85f, -.4f).normalized;

        static float GateShade(Vector3 n)
        {
            if (n.sqrMagnitude < 1e-8f) return .8f;
            return .54f + .46f * Mathf.Clamp01(Vector3.Dot(n.normalized, GateSun) * .5f + .5f);
        }

        static Vector3 GateRadial(float deg)
        {
            float rad = deg * Mathf.Deg2Rad;
            return new Vector3(Mathf.Sin(rad), Mathf.Cos(rad), 0f);
        }

        static Vector3 GateTang(float deg)
        {
            float rad = deg * Mathf.Deg2Rad;
            return new Vector3(Mathf.Cos(rad), -Mathf.Sin(rad), 0f);
        }

        // Smooth mitered strip between (r0, z0) and (r1, z1) over [a0Deg, a1Deg].
        // Counter-clockwise (r, z) profiles (front +r, outer +z, back -r, inner -z) face outward automatically.
        void GateBand(float r0, float z0, float r1, float z1, float a0Deg, float a1Deg, int steps, int color, float fixedShade = -1f, int altColor = -1, int altPhase = 0)
        {
            float step = (a1Deg - a0Deg) / steps;
            for (int k = 0; k < steps; k++)
            {
                float a0 = a0Deg + k * step, a1 = a0 + step;
                Vector3 d0 = GateRadial(a0), d1 = GateRadial(a1);
                Vector3 p00 = d0 * r0 + Z * z0, p01 = d0 * r1 + Z * z1;
                Vector3 p11 = d1 * r1 + Z * z1, p10 = d1 * r0 + Z * z0;
                float sh = fixedShade >= 0f ? fixedShade : GateShade(Vector3.Cross(p01 - p00, p10 - p00));
                int col = altColor >= 0 && ((k + altPhase) & 1) == 1 ? altColor : color;
                B.Quad(p00, p01, p11, p10, col, sh);
            }
        }

        // End-cap wall closing an open jingle cutout slot at angle aDeg.
        void GateSlotWall(float aDeg, float rIn, float rOut, float z0, float z1, bool positiveSide, int color)
        {
            Vector3 d = GateRadial(aDeg);
            Vector3 t = GateTang(aDeg) * (positiveSide ? -1f : 1f);
            float sh = GateShade(t);
            B.Quad(d * rIn + Z * z0, d * rOut + Z * z0, d * rOut + Z * z1, d * rIn + Z * z1, color, sh);
        }

        // One tambourine jingle pair: two realistic thick-rimmed dished brass cymbals (zils) stacked cup-to-cup
        // on an axial steel pin. The outer cylindrical metallic rim edge ensures both cymbals read clearly
        // as gleaming twin brass plates from front, inside, and side-on views!
        // 4-sided pin (16 verts) + 2 cymbals of `sides` (bell 3 + bow 4 + rim 4 = 11*sides each) -> 192 verts for sides = 8.
        void GateJinglePair(float aDeg, float rCenter, float jR, float zPinHalf, float zGapHalf, float rimThick, float zBellBase, float zDome, int sides)
        {
            Vector3 c = GateRadial(aDeg) * rCenter;
            Vector3 rad = GateRadial(aDeg), tan = GateTang(aDeg);

            // Axial steel pin (uncapped 4-sided cylinder, 16 verts).
            const int PinSides = 4;
            float pinR = Mathf.Max(.10f, jR * .095f);
            for (int s = 0; s < PinSides; s++)
            {
                float t0 = 2f * Mathf.PI * s / PinSides + .4f, t1 = 2f * Mathf.PI * (s + 1) / PinSides + .4f;
                Vector3 u0 = rad * Mathf.Cos(t0) + tan * Mathf.Sin(t0);
                Vector3 u1 = rad * Mathf.Cos(t1) + tan * Mathf.Sin(t1);
                B.Quad(c + u0 * pinR - Z * zPinHalf, c + u1 * pinR - Z * zPinHalf,
                    c + u1 * pinR + Z * zPinHalf, c + u0 * pinR + Z * zPinHalf, GatePinSteel, GateShade(u0 + u1));
            }

            // Two solid thick-rimmed brass cymbals separated by a crisp air gap (2 * zGapHalf).
            float bellR = jR * .40f;
            float zRimOut = zGapHalf + rimThick;
            for (int side = -1; side <= 1; side += 2)
            {
                float sgn = side;
                Vector3 apex = c + Z * (sgn * zDome);
                for (int k = 0; k < sides; k++)
                {
                    float t0 = 2f * Mathf.PI * k / sides, t1 = 2f * Mathf.PI * (k + 1) / sides;
                    Vector3 u0 = rad * Mathf.Cos(t0) + tan * Mathf.Sin(t0);
                    Vector3 u1 = rad * Mathf.Cos(t1) + tan * Mathf.Sin(t1);
                    Vector3 b0 = c + u0 * bellR + Z * (sgn * zBellBase);
                    Vector3 b1 = c + u1 * bellR + Z * (sgn * zBellBase);
                    Vector3 o0 = c + u0 * jR + Z * (sgn * zRimOut);
                    Vector3 o1 = c + u1 * jR + Z * (sgn * zRimOut);
                    Vector3 i0 = c + u0 * jR + Z * (sgn * zGapHalf);
                    Vector3 i1 = c + u1 * jR + Z * (sgn * zGapHalf);

                    Vector3 domeN = Vector3.Cross(b1 - apex, b0 - apex) * sgn;
                    Vector3 bowN = Vector3.Cross(o1 - b0, o0 - b0) * sgn;
                    int bellCol = (k & 1) == 0 ? Ferrule : GateGoldBright;
                    int bowCol = (k & 1) == 0 ? GateGoldBright : Brass;
                    int rimCol = (k & 1) == 0 ? Ferrule : GateGoldBright;
                    // Raised center bell dome.
                    B.Tri(apex, b0, b1, bellCol, Mathf.Max(.84f, GateShade(domeN)));
                    // Gently dished cymbal bow face.
                    B.Quad(b0, o0, o1, b1, bowCol, Mathf.Max(.78f, GateShade(bowN)));
                    // Gleaming cylindrical brass rim edge (makes twin cymbals unmistakable from inside & side views!).
                    B.Quad(o0, i0, i1, o1, rimCol, Mathf.Max(.82f, GateShade(u0 + u1)));
                }
            }
        }

        // Raised faceted brass tack head pinned radially onto the outer collar (12 verts).
        void GateBrassTack(float aDeg, float rBase, float zCenter, float halfTang, float halfZ, float height, int color)
        {
            Vector3 d = GateRadial(aDeg), t = GateTang(aDeg);
            Vector3 baseC = d * rBase + Z * zCenter;
            Vector3 apex = baseC + d * height;
            Vector3 p0 = baseC - t * halfTang - Z * halfZ;
            Vector3 p1 = baseC + t * halfTang - Z * halfZ;
            Vector3 p2 = baseC + t * halfTang + Z * halfZ;
            Vector3 p3 = baseC - t * halfTang + Z * halfZ;
            B.Tri(apex, p0, p1, color, GateShade(d + (-Z) * .7f));
            B.Tri(apex, p1, p2, color, GateShade(d + t * .7f));
            B.Tri(apex, p2, p3, color, GateShade(d + Z * .7f));
            B.Tri(apex, p3, p0, color, GateShade(d - t * .7f));
        }

        // 4-point faceted crystal sparkle star (24 verts) plus optional dark diamond bezel (4 verts).
        void GateSparkleStar(Vector3 centre, Vector3 axisU, Vector3 axisV, Vector3 normal, float longR, float shortR, float height, bool bezel)
        {
            if (bezel)
            {
                float br = longR * 1.15f;
                Vector3 b = centre - normal * .02f;
                B.Quad(b + axisU * br, b + axisV * br, b - axisU * br, b - axisV * br, Ink, .72f);
            }
            Vector3 apex = centre + normal * height;
            Vector3[] pts =
            {
                centre + axisU * longR,
                centre + (axisU + axisV) * (shortR * .707f),
                centre + axisV * longR,
                centre + (-axisU + axisV) * (shortR * .707f),
                centre - axisU * longR,
                centre + (-axisU - axisV) * (shortR * .707f),
                centre - axisV * longR,
                centre + (axisU - axisV) * (shortR * .707f),
            };
            for (int k = 0; k < 8; k++)
            {
                Vector3 a = pts[k], b = pts[(k + 1) & 7];
                int col = (k == 0 || k == 1 || k == 6 || k == 7) ? GateSparkleWhite : GateSparkleIce;
                float sh = (k & 1) == 0 ? 1f : .92f;
                B.Tri(apex, a, b, col, sh);
            }
        }

        // Helper to sweep the front & back tambourine rails over a sub-arc [a0, a1] with exact vertex matching.
        void GateTambourineRails(float r, float zFront, float zSlotF, float zSlotB, float zBack,
            float rWoodOut, float rCollar, float rGlowOut, float rInkOut, float rParchOut,
            float a0, float a1, int steps)
        {
            // Front unbroken tambourine rail (6 bands): inner maple -> glowing cyan -> Ink -> parchment -> dark fog bevel -> teal collar.
            GateBand(r, zSlotF, r, zFront + .18f, a0, a1, steps, GateWoodInner);
            GateBand(r, zFront + .18f, rGlowOut, zFront, a0, a1, steps, GateGlow, 1f);
            GateBand(rGlowOut, zFront, rInkOut, zFront, a0, a1, steps, Ink, .78f);
            GateBand(rInkOut, zFront, rParchOut, zFront + .02f, a0, a1, steps, GateParchment, .95f);
            GateBand(rParchOut, zFront + .02f, rCollar, zFront + .22f, a0, a1, steps, GateRimDark, .86f);
            GateBand(rCollar, zFront + .22f, rCollar, zSlotF, a0, a1, steps, GateBandTeal, .92f);

            // Back unbroken tambourine rail (3 bands): teal outer collar -> mahogany back rim -> maple inner wall.
            GateBand(rWoodOut, zSlotB, rCollar, zBack - .18f, a0, a1, steps, GateBandTeal, .88f);
            GateBand(rCollar, zBack - .18f, r, zBack - .12f, a0, a1, steps, GateWoodOuter);
            GateBand(r, zBack - .12f, r, zSlotB, a0, a1, steps, GateWoodInner);
        }

        // Ring visuals, built at the gate's local origin: +Z is the flight direction, +Y up, the opening is the XY plane.
        // r is the pass radius: the hoop's inner edge must stay at r or outside it. i == 0 is the start/finish line.
        // The caller bakes the result into "Gate <n>" and places it on the line.
        void GateShape(int i, float r)
        {
            if (i == 0)
            {
                GateStartFinish(r);
                return;
            }

            bool tube = r < 11f;
            int slots = tube ? 6 : 8;
            int bridgeSegs = tube ? 3 : 2; // watertight 24-segment ring: normal = 2,848 <= 3,000; tube = 2,400 <= 3,000

            // Dimensions (all Z strictly within [-1.36, +1.36] <= 3.0 m; tube outer strictly < r + 2.5).
            float zFront = tube ? -1.06f : -1.36f;
            float zSlotF = tube ? -.50f : -.64f;
            float zSlotB = -zSlotF;
            float zBack = -zFront;

            float rWoodOut = r + (tube ? 1.62f : 2.12f);
            float rCollar = rWoodOut + (tube ? .08f : .10f);
            float rGlowOut = r + (tube ? .54f : .68f);
            float rInkOut = rGlowOut + (tube ? .15f : .18f);
            float rParchOut = rInkOut + (tube ? .46f : .68f);

            // Build front rail, back rail, solid wood bridges, and open jingle cutout slots on exact shared angular vertices
            // so chords match identically everywhere (zero slivers or cracks at any zoom!).
            float repeatDeg = 360f / slots;
            float jR = tube ? 1.08f : 1.38f;
            float jCenter = tube ? (r + 1.12f) : (r + 1.42f); // inner edge = r + 0.04; tube outer = r + 2.20 (< r + 2.5); normal = r + 2.80
            float slotHalf = Mathf.Min(repeatDeg * .26f, Mathf.Atan2(jR * 1.16f, jCenter) * Mathf.Rad2Deg);
            float zGapHalf = tube ? .06f : .085f;
            float rimThick = tube ? .10f : .135f;
            float zBellBase = zGapHalf + rimThick + (tube ? .07f : .095f);
            float zDome = zBellBase + (tube ? .12f : .15f);

            for (int j = 0; j < slots; j++)
            {
                float mid = (j + .5f) * repeatDeg;
                float s0 = mid - slotHalf, s1 = mid + slotHalf;
                float b0 = s1, b1 = mid + repeatDeg - slotHalf;

                // Rails over the slot arc (1 segment) and bridge arc (bridgeSegs segments) — 100% watertight vertices!
                GateTambourineRails(r, zFront, zSlotF, zSlotB, zBack, rWoodOut, rCollar, rGlowOut, rInkOut, rParchOut, s0, s1, 1);
                GateTambourineRails(r, zFront, zSlotF, zSlotB, zBack, rWoodOut, rCollar, rGlowOut, rInkOut, rParchOut, b0, b1, bridgeSegs);

                // Solid wooden bridge post matching bridgeSegs.
                GateBand(rWoodOut, zSlotF, rWoodOut, zSlotB, b0, b1, bridgeSegs, GateWoodOuter);
                GateBand(r, zSlotB, r, zSlotF, b0, b1, bridgeSegs, GateWoodInner);

                // Open jingle cutout window: warm carved-wood ceiling, floor, and side cut-walls.
                GateBand(rWoodOut, zSlotF, r, zSlotF, s0, s1, 1, GateWoodSlot);
                GateBand(r, zSlotB, rWoodOut, zSlotB, s0, s1, 1, GateWoodSlot);
                GateSlotWall(s0, r, rWoodOut, zSlotF, zSlotB, false, GateWoodSlot);
                GateSlotWall(s1, r, rWoodOut, zSlotF, zSlotB, true, GateWoodSlot);

                // Paired thick-rimmed brass cymbal jingles (zils) on axial steel pin.
                GateJinglePair(mid, jCenter, jR, zSlotB, zGapHalf, rimThick, zBellBase, zDome, 8);
            }

            // Brass upholstery tack heads circling the outer collar.
            int tacks = slots * 2;
            float tackZ = zFront + .42f;
            float tackW = tube ? .25f : .32f;
            float tackH = tube ? .19f : .23f;
            float tackOut = tube ? .16f : .22f;
            for (int k = 0; k < tacks; k++)
            {
                float a = k * (360f / tacks);
                GateBrassTack(a, rCollar, tackZ, tackW, tackH, tackOut, (k & 1) == 0 ? Ferrule : GateGoldBright);
            }
        }

        // Start/finish championship tambourine ring (i == 0, r == 15): smooth 32-segment 2-row checkered band,
        // gleaming gold bezels, 6 grand thick-rimmed side jingle pairs in gold U-brackets, brass rivets,
        // and a festive pennant & bunting crown on top. Total = 2,963 <= 3,000 verts.
        void GateStartFinish(float r)
        {
            const int Segs = 32;
            const float zF = -1.36f, zB = 1.36f;
            float rGoldIn = r + .90f;
            float rChkMid = r + 2.00f;
            float rChkOut = r + 3.10f;
            float rOuter = r + 3.45f;

            // 1. Smooth 32-segment hoop with gleaming gold inner lip, 2-row front checkerboard,
            //    gold outer bezel, 2-row outer side checkerboard, and clean back trim (1,280 verts).
            GateBand(r, zB - .18f, r, zF + .22f, 0f, 360f, Segs, GateWoodOuter);
            GateBand(r, zF + .22f, r + .14f, zF, 0f, 360f, Segs, Ferrule, .98f);
            GateBand(r + .14f, zF, rGoldIn, zF, 0f, 360f, Segs, GateGoldBright, .98f);
            GateBand(rGoldIn, zF, rChkMid, zF, 0f, 360f, Segs, White, .96f, Ink, 0);
            GateBand(rChkMid, zF, rChkOut, zF, 0f, 360f, Segs, White, .96f, Ink, 1);
            GateBand(rChkOut, zF, rOuter, zF + .26f, 0f, 360f, Segs, GateGoldBright, .95f);
            GateBand(rOuter, zF + .26f, rOuter, 0f, 0f, 360f, Segs, White, -1f, Ink, 0);
            GateBand(rOuter, 0f, rOuter, zB - .26f, 0f, 360f, Segs, White, -1f, Ink, 1);
            GateBand(rOuter, zB - .26f, rChkOut, zB, 0f, 360f, Segs, Gold);
            GateBand(rChkOut, zB, r, zB - .18f, 0f, 360f, Segs, Ink);

            // 2. Six grand thick-rimmed brass tambourine jingle pairs in solid gold U-bracket arms along sides & bottom.
            float[] jAngles = { 56f, 106f, 152f, 208f, 254f, 304f };
            for (int j = 0; j < jAngles.Length; j++)
            {
                float a = jAngles[j];
                Vector3 d = GateRadial(a), t = GateTang(a);
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 zOff = Z * (s * .68f);
                    Vector3 pIn = d * (rOuter - .12f) + zOff;
                    Vector3 pOut = d * (rOuter + .62f) + zOff;
                    B.Quad(pIn - t * .52f, pOut - t * .34f, pOut + t * .34f, pIn + t * .52f, GateGoldBright, GateShade(Z * s));
                    Vector3 zOuter = Z * (s * .90f);
                    B.Quad(pIn - t * .52f + Z * (s * .22f), pOut - t * .34f + Z * (s * .22f),
                        pOut + t * .34f + Z * (s * .22f), pIn + t * .52f + Z * (s * .22f), GateGoldDeep, GateShade(d));
                    B.Quad(pOut - t * .34f, pOut + t * .34f, d * (rOuter + .62f) + zOuter + t * .34f, d * (rOuter + .62f) + zOuter - t * .34f, Gold, GateShade(d));
                }
                GateJinglePair(a, rOuter + .28f, 1.26f, .68f, .08f, .13f, .29f, .44f, 8);
            }

            // 3. Gleaming brass stud rivets around the outer gold bezel.
            for (int k = 0; k < 18; k++)
            {
                float a = k * 20f + 10f;
                if (a < 30f || a > 330f) continue;
                GateBrassTack(a, rOuter, zF + .16f, .32f, .20f, .24f, Ferrule);
            }

            // 4. Festive golden top crown & 5 fluttering racing pennants + swagged bunting across the top arc.
            GateBand(rOuter - .10f, -.72f, rOuter + .78f, -.60f, -28f, 28f, 6, GateGoldBright, .98f);
            GateBand(rOuter + .78f, -.60f, rOuter + .78f, .60f, -28f, 28f, 6, Gold);
            GateBand(rOuter + .78f, .60f, rOuter - .10f, .72f, -28f, 28f, 6, GateGoldDeep);

            float[] mastAngles = { -22f, -11f, 0f, 11f, 22f };
            float[] mastHeights = { 2.5f, 3.3f, 4.1f, 3.3f, 2.5f };
            int[] flagColors = { GatePennantTeal, GatePennantRed, GateGoldBright, GatePennantRed, GatePennantTeal };
            int[] tipColors = { GateBandTeal, Ink, GatePennantRed, Ink, GateBandTeal };
            var mastTops = new Vector3[mastAngles.Length];

            for (int m = 0; m < mastAngles.Length; m++)
            {
                float a = mastAngles[m];
                Vector3 baseP = GateRadial(a) * (rOuter + .72f);
                Vector3 topP = baseP + Y * mastHeights[m];
                mastTops[m] = topP;

                const float pw = .14f;
                B.Quad(baseP + V(-pw, 0, -pw), baseP + V(pw, 0, -pw), topP + V(pw, 0, -pw), topP + V(-pw, 0, -pw), Chrome, .92f);
                B.Quad(baseP + V(pw, 0, -pw), baseP + V(pw, 0, pw), topP + V(pw, 0, pw), topP + V(pw, 0, -pw), Chrome, .84f);
                B.Quad(baseP + V(pw, 0, pw), baseP + V(-pw, 0, pw), topP + V(-pw, 0, pw), topP + V(pw, 0, pw), Chrome, .72f);
                B.Quad(baseP + V(-pw, 0, pw), baseP + V(-pw, 0, -pw), topP + V(-pw, 0, -pw), topP + V(-pw, 0, pw), Chrome, .80f);

                Vector3 fTip = topP + Y * .55f;
                B.Tri(fTip, topP + V(-.26f, 0, -.26f), topP + V(.26f, 0, -.26f), Ferrule, 1f);
                B.Tri(fTip, topP + V(.26f, 0, -.26f), topP + V(.26f, 0, .26f), GateGoldBright, .92f);
                B.Tri(fTip, topP + V(.26f, 0, .26f), topP + V(-.26f, 0, .26f), Gold, .82f);
                B.Tri(fTip, topP + V(-.26f, 0, .26f), topP + V(-.26f, 0, -.26f), GateGoldBright, .90f);

                float dirX = m < 2 ? -1f : 1f;
                float fLen = m == 2 ? 3.3f : 2.5f;
                float fDrop = m == 2 ? 1.50f : 1.15f;
                Vector3 f0 = topP - Y * .12f;
                Vector3 f1 = f0 - Y * fDrop;
                Vector3 fMidTop = f0 + X * (dirX * fLen * .54f) + Y * .12f + Z * .26f;
                Vector3 fMidBot = f1 + X * (dirX * fLen * .54f) + Y * .26f + Z * .26f;
                Vector3 fEnd = f0 + X * (dirX * fLen) - Y * (fDrop * .45f) - Z * .18f;
                B.Quad(f0, fMidTop, fMidBot, f1, flagColors[m], .98f);
                B.Tri(fMidTop, fEnd, fMidBot, tipColors[m], .92f);
            }

            // Bold high-contrast bunting triangles draped between the 5 masts.
            int[] buntCols = { GatePennantRed, GateGoldBright, GatePennantTeal, Ink };
            for (int m = 0; m < mastTops.Length - 1; m++)
            {
                Vector3 aP = mastTops[m] - Y * 1.15f;
                Vector3 bP = mastTops[m + 1] - Y * 1.15f;
                for (int s = 0; s < 3; s++)
                {
                    float t0 = s / 3f, t1 = (s + 1) / 3f, tm = (t0 + t1) * .5f;
                    float sag0 = Mathf.Sin(t0 * Mathf.PI) * .65f;
                    float sag1 = Mathf.Sin(t1 * Mathf.PI) * .65f;
                    float sagM = Mathf.Sin(tm * Mathf.PI) * .65f;
                    Vector3 p0 = Vector3.Lerp(aP, bP, t0) - Y * sag0;
                    Vector3 p1 = Vector3.Lerp(aP, bP, t1) - Y * sag1;
                    Vector3 pTip = Vector3.Lerp(aP, bP, tm) - Y * (sagM + 1.05f) + Z * .14f;
                    B.Tri(p0, p1, pTip, buntCols[(m * 3 + s) & 3], .96f);
                }
            }
        }

        // Gold boost ring (radius 7.2 pass zone), local +Z = flight direction. hiHat: the ring between the hi-hat plates.
        // Distinct 32-segment winged sunburst medallion with recessed dark jewel channel, flush-mounted white sparkle stars,
        // inner speed chevrons, outer radius <= 10.3 (and top/bottom valleys tucked cleanly at 8.40 for hi-hat clearance),
        // depth <= 3.0 m, <= 4,000 verts.
        void GoldShape(bool hiHat)
        {
            const int Segs = 32;
            const float rPass = 7.25f;
            const float rChIn = 7.62f;
            const float rChOut = 7.98f;
            const float rMain = 8.40f;
            const float zF = -1.16f, zB = 1.16f;

            // 1. Sculpted 32-segment tiered gold medallion hoop with recessed dark-ink jewel channel.
            GateBand(rPass, zB - .22f, rPass, zF + .22f, 0f, 360f, Segs, Gold);
            GateBand(rPass, zF + .22f, rPass + .16f, zF, 0f, 360f, Segs, Ferrule, 1f);
            GateBand(rPass + .16f, zF, rChIn, zF, 0f, 360f, Segs, GateGoldBright, .98f);
            GateBand(rChIn, zF, rChIn + .06f, zF + .10f, 0f, 360f, Segs, GateGoldDeep, .80f);
            GateBand(rChIn + .06f, zF + .10f, rChOut - .06f, zF + .10f, 0f, 360f, Segs, Ink, .76f);
            GateBand(rChOut - .06f, zF + .10f, rChOut, zF, 0f, 360f, Segs, Ferrule, .96f);
            GateBand(rChOut, zF, rMain, zF + .04f, 0f, 360f, Segs, GateGoldBright, .98f);
            GateBand(rMain, zF + .04f, rMain + .20f, 0f, 0f, 360f, Segs, GateGoldBright);
            GateBand(rMain + .20f, 0f, rMain, zB - .04f, 0f, 360f, Segs, GateGoldDeep);
            GateBand(rMain, zB - .04f, rChIn, zB, 0f, 360f, Segs, Gold);
            GateBand(rChIn, zB, rPass, zB - .22f, 0f, 360f, Segs, BrassDark);

            // 2. 12-point faceted golden sunburst rays (peaks at 15, 45, 75, ... -> valleys at 0 & 180 for hi-hat bell clearance).
            for (int k = 0; k < 12; k++)
            {
                float a = k * 30f + 15f;
                float cosTop = Mathf.Abs(Mathf.Cos(a * Mathf.Deg2Rad));
                float tipR;
                if (cosTop > .9f) tipR = hiHat ? 8.95f : 9.45f;
                else if (cosTop > .6f) tipR = 9.65f;
                else tipR = 9.85f;

                Vector3 d = GateRadial(a), t = GateTang(a);
                Vector3 d0 = GateRadial(a - 11f), d1 = GateRadial(a + 11f);
                Vector3 tip = d * tipR;
                Vector3 fMid = d * (rMain + .14f) + Z * (zF + .22f);
                Vector3 bMid = d * (rMain + .14f) + Z * (zB - .22f);
                Vector3 lF = d0 * (rMain - .04f) + Z * (zF + .22f);
                Vector3 rF = d1 * (rMain - .04f) + Z * (zF + .22f);
                Vector3 lB = d0 * (rMain - .04f) + Z * (zB - .22f);
                Vector3 rB = d1 * (rMain - .04f) + Z * (zB - .22f);

                B.Tri(tip, lF, fMid, Ferrule, Mathf.Max(.78f, GateShade(d - t * .5f - Z * .6f)));
                B.Tri(tip, fMid, rF, GateGoldBright, Mathf.Max(.72f, GateShade(d + t * .5f - Z * .6f)));
                B.Tri(tip, rB, bMid, Gold, GateShade(d + t * .5f + Z * .6f));
                B.Tri(tip, bMid, lB, GateGoldDeep, GateShade(d - t * .5f + Z * .6f));
                B.Tri(tip, rF, rB, GateGoldAmber, GateShade(d + t));
                B.Tri(tip, lB, lF, GateGoldAmber, GateShade(d - t));

                if (cosTop < .85f)
                {
                    Vector3 ridgePos = Vector3.Lerp(fMid, tip, .42f);
                    Vector3 ridgeDir = (tip - fMid).normalized;
                    Vector3 starN = Vector3.Cross(ridgeDir, t).normalized;
                    if (Vector3.Dot(starN, -Z) < 0f) starN = -starN;
                    GateSparkleStar(ridgePos + starN * .02f, ridgeDir, t, starN, .38f, .15f, .18f, false);
                }
            }

            // 3. Signature Art-Deco horizontal golden speed-wing crests at left (-X) and right (+X), reaching r = 10.20 (<= 10.3).
            for (int side = -1; side <= 1; side += 2)
            {
                Vector3 dir = X * side;
                float[] yOff = { 0f, 1.42f, -1.42f };
                float[] tipX = { 10.20f, 9.72f, 9.72f };
                float[] halfH = { .76f, .54f, .54f };
                int[] colTop = { Ferrule, GateGoldBright, GateGoldBright };
                int[] colBot = { GateGoldBright, GateGoldAmber, GateGoldAmber };
                Vector3 centerRidgeF = O;

                for (int f = 0; f < 3; f++)
                {
                    float rBase = Mathf.Sqrt(Mathf.Max(64f, rMain * rMain - yOff[f] * yOff[f])) - .18f;
                    Vector3 bU = dir * rBase + Y * (yOff[f] + halfH[f]);
                    Vector3 bD = dir * rBase + Y * (yOff[f] - halfH[f]);
                    Vector3 tip = dir * tipX[f] + Y * (yOff[f] * 1.10f);
                    Vector3 ridgeF = dir * ((rBase + tipX[f]) * .48f) + Y * (yOff[f] * 1.03f) + Z * -.66f;
                    Vector3 ridgeB = dir * ((rBase + tipX[f]) * .48f) + Y * (yOff[f] * 1.03f) + Z * .66f;
                    if (f == 0) centerRidgeF = ridgeF;

                    B.Tri(tip, bU + Z * -.52f, ridgeF, colTop[f], .98f);
                    B.Tri(tip, ridgeF, bD + Z * -.52f, colBot[f], .86f);
                    B.Tri(tip, bD + Z * .52f, ridgeB, Gold, .74f);
                    B.Tri(tip, ridgeB, bU + Z * .52f, GateGoldDeep, .68f);
                    B.Tri(bU + Z * -.52f, tip, bU + Z * .52f, Ferrule, GateShade(Y));
                    B.Tri(bD + Z * .52f, tip, bD + Z * -.52f, GateGoldDeep, GateShade(-Y));
                }

                GateSparkleStar(centerRidgeF + Z * -.02f, dir, Y, -Z, .52f, .20f, .24f, true);
            }

            // 4. 16 gleaming 3D white 4-point sparkle stars seated snugly inside the recessed dark jewel channel!
            for (int k = 0; k < 16; k++)
            {
                float a = k * 22.5f + 11.25f;
                Vector3 d = GateRadial(a), t = GateTang(a);
                Vector3 pos = d * ((rChIn + rChOut) * .5f) + Z * (zF + .06f);
                GateSparkleStar(pos, d, t, -Z, .46f, .19f, .30f, false);
            }

            // 5. 8 white sparkle stars around the back face.
            for (int k = 0; k < 8; k++)
            {
                float a = k * 45f + 22.5f;
                Vector3 d = GateRadial(a), t = GateTang(a);
                Vector3 pos = d * ((rChIn + rChOut) * .5f) + Z * (zB + .02f);
                GateSparkleStar(pos, d, t, Z, .44f, .18f, .24f, true);
            }

            // 6. 12 inner-wall golden speed-chevrons pointing in +Z (flight direction) inside the pass opening (all at r >= 7.20).
            for (int k = 0; k < 12; k++)
            {
                float a = k * 30f;
                Vector3 d = GateRadial(a), t = GateTang(a);
                Vector3 pFront = d * 7.21f + Z * .48f;
                Vector3 pL = d * 7.21f - t * .60f - Z * .40f;
                Vector3 pR = d * 7.21f + t * .60f - Z * .40f;
                Vector3 pMid = d * 7.21f - Z * .04f;
                float sh = Mathf.Max(.84f, GateShade(-d));
                B.Tri(pFront, pL, pMid, GateSparkleWhite, sh);
                B.Tri(pFront, pMid, pR, Ferrule, sh);
            }
        }
    }
}
#endif
