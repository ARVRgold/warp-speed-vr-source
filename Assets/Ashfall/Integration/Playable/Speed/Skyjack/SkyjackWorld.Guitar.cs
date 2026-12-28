#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- guitar: neck under the opening straight, dive through the soundhole
        internal const float Nut = 120, Bridge = 880, ScaleLength = 760, GuitarTop = -22f, GuitarBack = -62f, HoleZ = 750, HoleR = 30;
        internal static readonly int[] OpenStrings = { 52, 57, 62, 67, 71, 76 };
        internal static float FretZ(int k) => Nut + ScaleLength * (1 - Mathf.Pow(2, -k / 12f));
        internal static float StringX(int i) => -20 + 8 * i;
        static float StringY(float z) => Mathf.Lerp(-9.5f, -14.5f, (z - Nut) / (Bridge - Nut));
        static float GuitarFretTopY(float z) => StringY(z) - 1.55f;
        static float GuitarNeckHalfW(float z) => Mathf.Lerp(24.0f, 27.0f, Mathf.Clamp01((z - Nut) / 520f));

        // Smooth hourglass acoustic body SDF (upper bout (0,715) r=88, lower bout (0,855) r=112, smooth waist fillet).
        static float GuitarBodySdf(float x, float z)
        {
            float d1 = Mathf.Sqrt(x * x + (z - 715f) * (z - 715f)) - 88f;
            float d2 = Mathf.Sqrt(x * x + (z - 855f) * (z - 855f)) - 112f;
            const float k = 20f;
            float h = Mathf.Max(k - Mathf.Abs(d1 - d2), 0f) / k;
            return Mathf.Min(d1, d2) - h * h * k * .25f;
        }
        static bool InBody(float x, float z) => GuitarBodySdf(x, z) <= 0f;

        static float GuitarBodyEdgeRadius(Vector3 d)
        {
            float lo = HoleR, hi = 260f;
            for (int it = 0; it < 18; it++)
            {
                float mid = (lo + hi) * .5f;
                if (InBody(d.x * mid, HoleZ + d.z * mid)) lo = mid; else hi = mid;
            }
            return lo;
        }

        static float GuitarBodyHalfWidthAtZ(float z)
        {
            if (!InBody(0f, z)) return 0f;
            float lo = 0f, hi = 130f;
            for (int it = 0; it < 16; it++)
            {
                float mid = (lo + hi) * .5f;
                if (InBody(mid, z)) lo = mid; else hi = mid;
            }
            return lo;
        }

        static int GuitarTint(int hex, float mul)
        {
            int r = Mathf.Clamp(Mathf.RoundToInt(((hex >> 16) & 255) * mul), 0, 255);
            int g = Mathf.Clamp(Mathf.RoundToInt(((hex >> 8) & 255) * mul), 0, 255);
            int b = Mathf.Clamp(Mathf.RoundToInt((hex & 255) * mul), 0, 255);
            return (r << 16) | (g << 8) | b;
        }

        void Guitar()
        {
            // Precompute smooth body perimeter and true 2D inward normals for uniform binding/purfling.
            const int Rays = 96;
            var dirs = new Vector3[Rays + 1];
            var edge = new float[Rays + 1];
            var perim = new Vector2[Rays + 1];
            var inward = new Vector2[Rays + 1];
            for (int a = 0; a <= Rays; a++)
            {
                dirs[a] = Dir(a * 360f / Rays);
                edge[a] = GuitarBodyEdgeRadius(dirs[a]);
                perim[a] = V2(dirs[a].x * edge[a], HoleZ + dirs[a].z * edge[a]);
            }
            for (int a = 0; a < Rays; a++)
            {
                Vector2 prev = perim[(a + Rays - 1) % Rays], next = perim[(a + 1) % Rays];
                Vector2 tang = (next - prev).normalized;
                Vector2 n = V2(-tang.y, tang.x);
                if (Vector2.Dot(n, V2(0, HoleZ) - perim[a]) < 0) n = -n;
                inward[a] = n;
            }
            inward[Rays] = inward[0];

            var wallCarved = new bool[Rays];
            GuitarNeck();
            GuitarTopMesh(Rays, dirs, edge, perim, inward);
            GuitarSidesAndBack(Rays, dirs, edge, perim, inward, wallCarved);
            GuitarInterior(Rays, dirs, edge, perim, inward, wallCarved);
        }

        // ---------------------------------------------------------------- 1. Headstock, tuners, sloped neck, bound fretboard, frets, inlays, lofted heel, strings
        void GuitarNeck()
        {
            B.Carve = 0;

            float zStart = Nut, zEnd = 654f;
            const int BoardSegs = 22;
            const int GrainStrips = 5;
            int[] rosewoodGrain = { 0x45251c, 0x522d22, 0x3d2018, 0x4e2a20, 0x42231a };
            const float BindW = 1.6f, PurfW = 0.55f, BoardThick = 2.6f;

            // Fretboard: grained rosewood planks, inner dark purfling, cream binding, sloped parallel to StringY(z)
            for (int s = 0; s < BoardSegs; s++)
            {
                float t0 = (float)s / BoardSegs, t1 = (float)(s + 1) / BoardSegs;
                float z0 = Mathf.Lerp(zStart, zEnd, t0), z1 = Mathf.Lerp(zStart, zEnd, t1);
                float y0 = GuitarFretTopY(z0), y1 = GuitarFretTopY(z1);
                float hw0 = GuitarNeckHalfW(z0), hw1 = GuitarNeckHalfW(z1);
                float iw0 = hw0 - BindW - PurfW, iw1 = hw1 - BindW - PurfW;

                for (int g = 0; g < GrainStrips; g++)
                {
                    float u0 = -1f + 2f * g / GrainStrips, u1 = -1f + 2f * (g + 1) / GrainStrips;
                    B.Quad(V(u0 * iw0, y0, z0), V(u1 * iw0, y0, z0), V(u1 * iw1, y1, z1), V(u0 * iw1, y1, z1), rosewoodGrain[g], 0.96f);
                }

                for (int side = -1; side <= 1; side += 2)
                {
                    float pIn0 = side * iw0, pOut0 = side * (hw0 - BindW), bOut0 = side * hw0;
                    float pIn1 = side * iw1, pOut1 = side * (hw1 - BindW), bOut1 = side * hw1;
                    B.Quad(V(pIn0, y0, z0), V(pOut0, y0, z0), V(pOut1, y1, z1), V(pIn1, y1, z1), 0x1b1210, 0.94f);
                    B.Quad(V(pOut0, y0, z0), V(bOut0, y0, z0), V(bOut1, y1, z1), V(pOut1, y1, z1), Ivory, 0.97f);
                    float sideShade = side > 0 ? 0.86f : 0.70f;
                    B.Quad(V(bOut0, y0, z0), V(bOut0, y0 - BoardThick, z0), V(bOut1, y1 - BoardThick, z1), V(bOut1, y1, z1), Ivory, sideShade);
                }
            }

            // Fretboard end cap & solid mahogany neck-extension riser sealing cleanly into the upper bout top
            {
                float hwE = GuitarNeckHalfW(zEnd), yE = GuitarFretTopY(zEnd);
                B.Quad(V(-hwE, yE, zEnd), V(hwE, yE, zEnd), V(hwE, yE - BoardThick, zEnd), V(-hwE, yE - BoardThick, zEnd), Ivory, 0.78f);
                float riserTop = yE - BoardThick + 0.25f;
                float riserH = riserTop - GuitarTop;
                if (riserH > 0.2f)
                {
                    B.Box(V(0, GuitarTop + riserH * .5f, 639.2f), V(hwE * 1.92f, riserH, 29.5f), 0x7c4322);
                    // Decorative ebony + cream collar where the riser meets the spruce soundboard
                    B.Box(V(0, GuitarTop + 0.55f, 639.5f), V(hwE * 1.98f, 1.1f, 30.8f), 0x22130e);
                    B.Box(V(0, GuitarTop + 1.25f, 639.5f), V(hwE * 1.95f, 0.45f, 30.2f), Ivory);
                }
            }

            // Carved C-profile mahogany neck shaft (6 faceted underside strips + dark rosewood centre skunk stripe)
            const int NeckSegs = 16;
            float zNeckEnd = 628f;
            float[] profAng = { 0f, 30f, 62f, 82f, 98f, 118f, 150f, 180f };
            int[] neckWood = { 0xa86434, 0x9c5a2d, 0x8d4f26, 0x422218, 0x8d4f26, 0x9c5a2d, 0xa86434 };
            Vector3 sunDir = V(.35f, .85f, -.4f).normalized;
            for (int s = 0; s < NeckSegs; s++)
            {
                float t0 = (float)s / NeckSegs, t1 = (float)(s + 1) / NeckSegs;
                float z0 = Mathf.Lerp(zStart, zNeckEnd, t0), z1 = Mathf.Lerp(zStart, zNeckEnd, t1);
                float y0 = GuitarFretTopY(z0) - BoardThick, y1 = GuitarFretTopY(z1) - BoardThick;
                float rx0 = GuitarNeckHalfW(z0) - 0.3f, rx1 = GuitarNeckHalfW(z1) - 0.3f;
                float ry0 = Mathf.Lerp(10.5f, 13.5f, t0), ry1 = Mathf.Lerp(10.5f, 13.5f, t1);
                for (int p = 0; p < profAng.Length - 1; p++)
                {
                    float a0 = profAng[p] * Mathf.Deg2Rad, a1 = profAng[p + 1] * Mathf.Deg2Rad;
                    Vector3 p00 = V(-Mathf.Cos(a0) * rx0, y0 - Mathf.Sin(a0) * ry0, z0);
                    Vector3 p10 = V(-Mathf.Cos(a1) * rx0, y0 - Mathf.Sin(a1) * ry0, z0);
                    Vector3 p11 = V(-Mathf.Cos(a1) * rx1, y1 - Mathf.Sin(a1) * ry1, z1);
                    Vector3 p01 = V(-Mathf.Cos(a0) * rx1, y1 - Mathf.Sin(a0) * ry1, z1);
                    float midA = (a0 + a1) * .5f;
                    Vector3 n = V(-Mathf.Cos(midA), -Mathf.Sin(midA), 0f);
                    float sh = 0.56f + 0.34f * Mathf.Clamp01(Vector3.Dot(n, sunDir) * .5f + .5f);
                    B.Quad(p00, p10, p11, p01, neckWood[p], sh);
                }
            }

            // Smooth lofted curved neck heel sweeping into upper bout + contoured ebony/ivory heel cap + chrome strap button
            {
                const int HeelRings = 8, HeelArc = 8;
                float yTopHeel = GuitarFretTopY(624f) - BoardThick - 5.0f;
                float yBotHeel = GuitarBack + 3.2f;
                Vector3 HeelPt(float u, int k)
                {
                    float y = Mathf.Lerp(yTopHeel, yBotHeel, u);
                    float zFront = Mathf.Lerp(588f, 623.0f, Mathf.Pow(u, 0.58f));
                    float hw = Mathf.Lerp(23.5f, 11.4f, Mathf.Pow(u, 0.72f));
                    float ang = Mathf.PI * k / HeelArc; // 0 = -X, pi/2 = front nose, pi = +X
                    float x = -Mathf.Cos(ang) * hw;
                    // Follow the exact upper bout circle (0,715) r=88 + 1.5m inset so heel meets curved wall with zero sliver!
                    float zBody = 715f - Mathf.Sqrt(Mathf.Max(0f, 88f * 88f - x * x)) + 1.5f;
                    return V(x, y, zBody - Mathf.Sin(ang) * (zBody - zFront));
                }
                for (int r = 0; r < HeelRings; r++)
                {
                    float u0 = (float)r / HeelRings, u1 = (float)(r + 1) / HeelRings;
                    for (int k = 0; k < HeelArc; k++)
                    {
                        Vector3 a = HeelPt(u0, k), b = HeelPt(u0, k + 1), c = HeelPt(u1, k + 1), d = HeelPt(u1, k);
                        float midAng = Mathf.PI * (k + 0.5f) / HeelArc;
                        Vector3 n = V(-Mathf.Cos(midAng), -0.35f, -Mathf.Sin(midAng)).normalized;
                        float sh = 0.54f + 0.36f * Mathf.Clamp01(Vector3.Dot(n, sunDir) * .5f + .5f);
                        int wood = (k == 3 || k == 4) ? 0x7e4220 : 0x8f4e25;
                        B.Quad(a, b, c, d, wood, sh);
                    }
                }
                // Contoured ivory-bound ebony heel cap matching exact bottom heel profile
                Vector3 capC = V(0, yBotHeel - 1.8f, 627.6f);
                for (int k = 0; k < HeelArc; k++)
                {
                    Vector3 p0 = HeelPt(1f, k), p1 = HeelPt(1f, k + 1);
                    Vector3 q0 = p0 - Y * 0.55f, q1 = p1 - Y * 0.55f;
                    Vector3 r0 = p0 - Y * 2.1f, r1 = p1 - Y * 2.1f;
                    B.Quad(p0, p1, q1, q0, Ivory, 0.80f);
                    B.Quad(q0, q1, r1, r0, 0x1e120f, 0.72f);
                    B.Tri(capC, r0, r1, 0x1a100d, 0.56f);
                }
                // Chrome strap button mounted cleanly onto treble cheek of the lofted heel
                Vector3 sbBase = HeelPt(0.45f, HeelArc - 1) - V(0.8f, 0, 0);
                B.Prism(sbBase, sbBase + V(2.4f, 0, 0), 1.8f, 10, 0x1a1a1e);
                B.Prism(sbBase + V(2.0f, 0, 0), sbBase + V(5.2f, 0, 0), 1.2f, 10, Chrome, true, 2.1f);
                B.Prism(sbBase + V(5.2f, 0, 0), sbBase + V(6.0f, 0, 0), 2.1f, 10, 0xf2f5fa, true, 1.4f);
            }

            // Rounded fret wire (6-sided crowned nickel-silver wire) with subtle fret-slot shadow
            for (int k = 1; k <= 20; k++)
            {
                float z = FretZ(k);
                float y = GuitarFretTopY(z);
                float fretHalf = GuitarNeckHalfW(z) - BindW - 0.2f;
                B.Box(V(0, y + 0.06f, z), V(fretHalf * 2f, 0.12f, 1.85f), 0x1d110d);
                B.Prism(V(-fretHalf, y + 0.28f, z), V(fretHalf, y + 0.28f, z), 0.72f, 6, 0xe2e7f0, true);
            }

            // Shaped non-overlapping mother-of-pearl + abalone inlays (+0.24f for zero flicker even from 220m altitude!)
            int[] singleInlays = { 3, 5, 7, 9, 15, 17, 19 };
            foreach (int k in singleInlays)
            {
                float z = (FretZ(k - 1) + FretZ(k)) * .5f;
                float y = GuitarFretTopY(z) + 0.24f;
                float spanZ = (FretZ(k) - FretZ(k - 1)) * 0.27f;
                Inlay(System.Array.IndexOf(singleInlays, k), 0f, y, z, Mathf.Min(8.5f, spanZ * 1.55f));
                GuitarSideDots(z, GuitarFretTopY(z) - BoardThick * .5f, GuitarNeckHalfW(z) + 0.08f, false);
            }
            {
                float z12 = (FretZ(11) + FretZ(12)) * .5f;
                float y12 = GuitarFretTopY(z12) + 0.24f;
                Inlay(7, -12f, y12, z12, 7f); Inlay(7, 12f, y12, z12, 7f);
                GuitarSideDots(z12, GuitarFretTopY(z12) - BoardThick * .5f, GuitarNeckHalfW(z12) + 0.08f, true);
            }

            // Sculpted compensated ivory nut at z = Nut
            {
                float hw = GuitarNeckHalfW(Nut);
                float yNutBase = GuitarFretTopY(Nut);
                B.Box(V(0, yNutBase + 1.05f, Nut), V(hw * 2f, 2.1f, 3.4f), Ivory);
                B.Box(V(0, yNutBase + 2.15f, Nut), V(hw * 1.98f, 0.55f, 2.2f), 0xfff8e8);
                for (int i = 0; i < 6; i++)
                    B.Box(V(StringX(i), yNutBase + 2.38f, Nut), V(1.1f, 0.35f, 2.4f), 0x5c4a38);
            }

            // Sculpted headstock angled back 11 deg from Nut, with volute, headplate, binding, inlay & 6 tuning machines
            Vector3 hsOrigin = V(0, GuitarFretTopY(Nut) - 0.35f, Nut);
            Quaternion hsQ = Quaternion.Euler(-11f, 0, 0);
            Vector3 Hs(float x, float y, float z) => hsOrigin + hsQ * V(x, y, z);

            // Neck-to-headstock diamond volute underneath the nut
            B.Prism(V(0, GuitarFretTopY(Nut) - 11.5f, Nut + 6f), Hs(0, -10.5f, -18f), 7.5f, 6, 0x8a4d24, true, 4.5f);

            // Classic flared acoustic headstock contour with gently rounded top crown corners
            float[] hsZ = { 0f, -10f, -24f, -44f, -66f, -80f, -86f, -90f };
            float[] hsW = { 23.8f, 21.8f, 23.2f, 25.4f, 27.6f, 29.0f, 26.2f, 18.5f };
            const float HsThick = 6.2f, HsVeneer = 0.8f, HsBind = 1.6f;

            for (int i = 0; i < hsZ.Length - 1; i++)
            {
                float z0 = hsZ[i], z1 = hsZ[i + 1];
                float w0 = hsW[i], w1 = hsW[i + 1];
                float iw0 = w0 - HsBind, iw1 = w1 - HsBind;

                B.Quad(Hs(-iw0, HsVeneer, z0), Hs(iw0, HsVeneer, z0), Hs(iw1, HsVeneer, z1), Hs(-iw1, HsVeneer, z1), 0x221512, 0.95f);
                for (int side = -1; side <= 1; side += 2)
                {
                    B.Quad(Hs(side * iw0, HsVeneer, z0), Hs(side * w0, HsVeneer, z0), Hs(side * w1, HsVeneer, z1), Hs(side * iw1, HsVeneer, z1), Ivory, 0.97f);
                    float sh = side > 0 ? 0.86f : 0.70f;
                    B.Quad(Hs(side * w0, HsVeneer, z0), Hs(side * w0, -1.6f, z0), Hs(side * w1, -1.6f, z1), Hs(side * w1, HsVeneer, z1), Ivory, sh);
                    B.Quad(Hs(side * w0, -1.6f, z0), Hs(side * w0, -HsThick, z0), Hs(side * w1, -HsThick, z1), Hs(side * w1, -1.6f, z1), 0x8f5027, sh * 0.92f);
                }
                B.Quad(Hs(-w0, -HsThick, z0), Hs(w0, -HsThick, z0), Hs(w1, -HsThick, z1), Hs(-w1, -HsThick, z1), 0x7d4420, 0.60f);
            }
            // Sculpted headstock crown crest
            {
                float zEndHs = hsZ[hsZ.Length - 1], wEndHs = hsW[hsW.Length - 1];
                float zCrest = zEndHs - 3.6f;
                float wCrest = 10.5f;
                float iwE = wEndHs - HsBind, iwC = wCrest - HsBind * 0.7f;
                B.Quad(Hs(-iwE, HsVeneer, zEndHs), Hs(iwE, HsVeneer, zEndHs), Hs(iwC, HsVeneer, zCrest), Hs(-iwC, HsVeneer, zCrest), 0x221512, 0.95f);
                B.Quad(Hs(-wEndHs, HsVeneer, zEndHs), Hs(-iwE, HsVeneer, zEndHs), Hs(-iwC, HsVeneer, zCrest), Hs(-wCrest, HsVeneer, zCrest), Ivory, 0.97f);
                B.Quad(Hs(iwE, HsVeneer, zEndHs), Hs(wEndHs, HsVeneer, zEndHs), Hs(wCrest, HsVeneer, zCrest), Hs(iwC, HsVeneer, zCrest), Ivory, 0.97f);
                B.Quad(Hs(-iwC, HsVeneer, zCrest), Hs(iwC, HsVeneer, zCrest), Hs(wCrest, HsVeneer, zCrest - 1.2f), Hs(-wCrest, HsVeneer, zCrest - 1.2f), Ivory, 0.97f);
                B.Quad(Hs(-wEndHs, HsVeneer, zEndHs), Hs(-wCrest, HsVeneer, zCrest), Hs(-wCrest, -1.6f, zCrest), Hs(-wEndHs, -1.6f, zEndHs), Ivory, 0.76f);
                B.Quad(Hs(wCrest, HsVeneer, zCrest), Hs(wEndHs, HsVeneer, zEndHs), Hs(wEndHs, -1.6f, zEndHs), Hs(wCrest, -1.6f, zCrest), Ivory, 0.86f);
                B.Quad(Hs(-wCrest, HsVeneer, zCrest), Hs(wCrest, HsVeneer, zCrest), Hs(wCrest, -1.6f, zCrest), Hs(-wCrest, -1.6f, zCrest), Ivory, 0.82f);
                B.Quad(Hs(-wEndHs, -1.6f, zEndHs), Hs(-wCrest, -1.6f, zCrest), Hs(-wCrest, -HsThick, zCrest), Hs(-wEndHs, -HsThick, zEndHs), 0x8f5027, 0.72f);
                B.Quad(Hs(wCrest, -1.6f, zCrest), Hs(wEndHs, -1.6f, zEndHs), Hs(wEndHs, -HsThick, zEndHs), Hs(wCrest, -HsThick, zCrest), 0x8f5027, 0.80f);
                B.Quad(Hs(-wCrest, -1.6f, zCrest), Hs(wCrest, -1.6f, zCrest), Hs(wCrest, -HsThick, zCrest), Hs(-wCrest, -HsThick, zCrest), 0x8f5027, 0.76f);
                B.Quad(Hs(-wEndHs, -HsThick, zEndHs), Hs(wEndHs, -HsThick, zEndHs), Hs(wCrest, -HsThick, zCrest), Hs(-wCrest, -HsThick, zCrest), 0x7d4420, 0.60f);
            }

            // Truss-rod cover plate just behind the nut + 2 chrome screws
            B.Box(Hs(0, HsVeneer + 0.3f, -10.5f), V(9.5f, 0.6f, 11.0f), 0x161214, hsQ);
            B.Box(Hs(0, HsVeneer + 0.35f, -10.5f), V(7.8f, 0.62f, 9.2f), 0x2c1d18, hsQ);
            B.Prism(Hs(0, HsVeneer + 0.5f, -6.5f), Hs(0, HsVeneer + 0.9f, -6.5f), 0.7f, 6, Chrome);
            B.Prism(Hs(0, HsVeneer + 0.5f, -14.5f), Hs(0, HsVeneer + 0.9f, -14.5f), 0.7f, 6, Chrome);

            // Pure geometric pearl/abalone headstock crown ornament (no text or logos)
            {
                Vector3 c = Hs(0, HsVeneer + 0.22f, -60f);
                Vector3 rx = hsQ * X, rz = hsQ * Z;
                B.Quad(c - rz * 11f, c + rx * 6.5f, c + rz * 11f, c - rx * 6.5f, Ivory, 0.98f);
                B.Quad(c - rz * 6.5f, c + rx * 3.6f, c + rz * 6.5f, c - rx * 3.6f, 0x76cfc0, 0.98f);
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 f = Hs(s * 8.5f, HsVeneer + 0.22f, -64f);
                    B.Quad(f - rz * 4.2f, f + rx * 2.4f, f + rz * 4.2f, f - rx * 2.4f, Ivory, 0.98f);
                }
            }

            // Six 3-on-a-side tuning machines: bushings, capstan posts, brass windings, tucked gear housings & rounded butterbean buttons
            var postTops = new Vector3[6];
            float[] tunerZ = { -25f, -47f, -69f };
            float[] tunerX = { 15.2f, 16.8f, 18.4f };
            float[] edgeX = { 23.4f, 25.7f, 27.9f };
            for (int side = -1; side <= 1; side += 2)
            {
                for (int j = 0; j < 3; j++)
                {
                    float tz = tunerZ[j], tx = side * tunerX[j], ex = side * edgeX[j];
                    int strIdx = side < 0 ? j : 5 - j;

                    // Hex chrome bushing/ferrule + capstan post + 3 stacked string windings
                    B.Prism(Hs(tx, HsVeneer, tz), Hs(tx, HsVeneer + 1.3f, tz), 3.1f, 6, Chrome);
                    B.Prism(Hs(tx, HsVeneer + 1.2f, tz), Hs(tx, HsVeneer + 2.0f, tz), 2.3f, 8, 0xe8ecf2);
                    B.Prism(Hs(tx, HsVeneer + 1.8f, tz), Hs(tx, HsVeneer + 7.4f, tz), 1.55f, 10, Chrome);
                    B.Prism(Hs(tx, HsVeneer + 7.4f, tz), Hs(tx, HsVeneer + 8.1f, tz), 1.55f, 10, 0xf2f6fc, true, 1.15f);
                    int windCol = strIdx < 4 ? 0xdca45c : 0xdce4ee;
                    for (int w = 0; w < 3; w++)
                        B.Prism(Hs(tx, HsVeneer + 3.0f + w * 1.1f, tz), Hs(tx, HsVeneer + 3.7f + w * 1.1f, tz), 2.15f, 10, windCol);

                    postTops[strIdx] = Hs(tx, HsVeneer + 4.4f, tz);

                    // Tucked die-cast chrome gear housing on headstock underside (seated cleanly inside mahogany edge)
                    float gx = tx - side * 1.2f;
                    B.Box(Hs(gx, -HsThick - 2.2f, tz), V(7.4f, 4.4f, 8.6f), 0xc4ccd6, hsQ);
                    B.Box(Hs(gx, -HsThick - 4.5f, tz), V(5.6f, 0.85f, 6.6f), Chrome, hsQ);

                    // Worm shaft + chrome collar
                    Vector3 shaftIn = Hs(gx, -HsThick - 2.1f, tz);
                    Vector3 shaftMid = Hs(ex + side * 2.5f, -HsThick - 2.1f, tz);
                    Vector3 shaftOut = Hs(ex + side * 10.6f, -HsThick - 2.1f, tz);
                    B.Prism(shaftIn, shaftMid, 1.65f, 8, 0xb8c0cc);
                    B.Prism(shaftMid, shaftOut, 1.2f, 8, Chrome);

                    // Rounded octagonal butterbean pearloid tuner button + brass end screw
                    GuitarButterbeanButton(Hs(ex + side * 14.0f, -HsThick - 2.1f, tz), hsQ, side);
                }
            }

            // Six strings: exact gameplay positions Nut..Bridge + angled nut-to-post runs
            float[] gauges = { 0.86f, 0.78f, 0.72f, 0.66f, 0.58f, 0.52f };
            int[] stringColors = { 0xebb872, 0xe8b56e, 0xe4b26b, 0xdfb06c, 0xe8edf5, 0xf2f6fc };
            for (int i = 0; i < 6; i++)
            {
                Vector3 pNut = V(StringX(i), StringY(Nut), Nut);
                Vector3 pBridge = V(StringX(i), StringY(Bridge), Bridge);
                Beam(pNut, pBridge, gauges[i], stringColors[i]);
                Beam(postTops[i], pNut, gauges[i] * 0.9f, stringColors[i]);
            }

            B.Bake("Guitar neck", O);
        }

        void GuitarButterbeanButton(Vector3 c, Quaternion q, int side)
        {
            const int N = 10;
            float rx = 3.8f, rz = 5.4f, halfH = 1.35f;
            Vector3 ux = q * X, uy = q * Y, uz = q * Z;
            Vector3 sunDir = V(.35f, .85f, -.4f).normalized;
            for (int i = 0; i < N; i++)
            {
                float a0 = 2f * Mathf.PI * i / N, a1 = 2f * Mathf.PI * (i + 1) / N;
                Vector3 p0 = ux * (Mathf.Cos(a0) * rx) + uz * (Mathf.Sin(a0) * rz);
                Vector3 p1 = ux * (Mathf.Cos(a1) * rx) + uz * (Mathf.Sin(a1) * rz);
                // Top & bottom domed oval caps
                B.Tri(c + uy * (halfH + 0.45f), c + p0 + uy * halfH, c + p1 + uy * halfH, 0xfff8ea, 0.98f);
                B.Tri(c - uy * (halfH + 0.45f), c + p1 - uy * halfH, c + p0 - uy * halfH, Ivory, 0.64f);
                // Smooth side rim
                Vector3 n = (p0 + p1).normalized;
                float sh = 0.60f + 0.34f * Mathf.Clamp01(Vector3.Dot(n, sunDir) * .5f + .5f);
                B.Quad(c + p0 + uy * halfH, c + p0 - uy * halfH, c + p1 - uy * halfH, c + p1 + uy * halfH, Ivory, sh);
            }
            B.Prism(c + ux * (side * rx * 0.92f), c + ux * (side * (rx + 0.7f)), 0.7f, 6, Brass);
        }

        void GuitarSideDots(float z, float y, float xEdge, bool doubleDot)
        {
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * xEdge;
                if (doubleDot)
                {
                    B.Box(V(x, y, z - 2.4f), V(0.35f, 1.15f, 1.15f), 0x181414);
                    B.Box(V(x, y, z + 2.4f), V(0.35f, 1.15f, 1.15f), 0x181414);
                }
                else
                {
                    B.Box(V(x, y, z), V(0.35f, 1.15f, 1.15f), 0x181414);
                }
            }
        }

        // ---------------------------------------------------------------- 2. Spruce sunburst top, purfling, binding, rosette, pickguard, curved belly bridge
        void GuitarTopMesh(int rays, Vector3[] dirs, float[] edge, Vector2[] perim, Vector2[] inward)
        {
            B.Carve = 0; B.Print = SkyjackMesh.GrainZ;

            const float RosetteOuter = HoleR + 11.0f; // 41.0
            // 9-band silky vintage amber-to-tobacco sunburst + gentle bookmatched spruce grain
            float[] cut = { 0f, .16f, .32f, .47f, .60f, .72f, .82f, .90f, .955f, 1f };
            int[] burst = { 0xf6d28c, 0xf1c676, 0xeab55f, 0xe09c44, 0xd17e2c, 0xb8581d, 0x913615, 0x642110, 0x3d130b };
            Vector3 sunDir = V(.35f, .85f, -.4f).normalized;

            for (int a = 0; a < rays; a++)
            {
                Vector3 d0 = dirs[a], d1 = dirs[a + 1];
                Vector2 p0 = perim[a], p1 = perim[a + 1];
                Vector2 n0 = inward[a], n1 = inward[a + 1];

                Vector2 bOut0 = p0 - n0 * 0.5f, bOut1 = p1 - n1 * 0.5f;
                Vector2 bIn0 = p0 + n0 * 1.9f, bIn1 = p1 + n1 * 1.9f;
                Vector2 p1In0 = p0 + n0 * 2.75f, p1In1 = p1 + n1 * 2.75f;
                Vector2 p2In0 = p0 + n0 * 3.65f, p2In1 = p1 + n1 * 3.65f;
                Vector2 p3In0 = p0 + n0 * 4.55f, p3In1 = p1 + n1 * 4.55f;

                Vector2 rStart0 = V2(d0.x * RosetteOuter, HoleZ + d0.z * RosetteOuter);
                Vector2 rStart1 = V2(d1.x * RosetteOuter, HoleZ + d1.z * RosetteOuter);

                for (int b = 0; b < burst.Length; b++)
                {
                    Vector2 q00 = Vector2.Lerp(rStart0, p3In0, cut[b]);
                    Vector2 q01 = Vector2.Lerp(rStart0, p3In0, cut[b + 1]);
                    Vector2 q10 = Vector2.Lerp(rStart1, p3In1, cut[b]);
                    Vector2 q11 = Vector2.Lerp(rStart1, p3In1, cut[b + 1]);
                    float xMid = Mathf.Abs((q00.x + q01.x + q10.x + q11.x) * .25f);
                    float grain = 1f + 0.026f * Mathf.Sin(xMid * 0.52f) + 0.014f * Mathf.Sin(xMid * 1.38f);
                    int col = GuitarTint(burst[b], grain);
                    B.Quad(V(q00.x, GuitarTop, q00.y), V(q01.x, GuitarTop, q01.y), V(q11.x, GuitarTop, q11.y), V(q10.x, GuitarTop, q10.y), col, 0.96f);
                }

                // Flush multi-ply purfling & cream binding around top edge
                B.Quad(V(p3In0.x, GuitarTop, p3In0.y), V(p2In0.x, GuitarTop, p2In0.y), V(p2In1.x, GuitarTop, p2In1.y), V(p3In1.x, GuitarTop, p3In1.y), 0x1b110e, 0.95f);
                B.Quad(V(p2In0.x, GuitarTop, p2In0.y), V(p1In0.x, GuitarTop, p1In0.y), V(p1In1.x, GuitarTop, p1In1.y), V(p2In1.x, GuitarTop, p2In1.y), Ivory, 0.97f);
                B.Quad(V(p1In0.x, GuitarTop, p1In0.y), V(bIn0.x, GuitarTop, bIn0.y), V(bIn1.x, GuitarTop, bIn1.y), V(p1In1.x, GuitarTop, p1In1.y), 0x1b110e, 0.95f);
                B.Quad(V(bIn0.x, GuitarTop, bIn0.y), V(bOut0.x, GuitarTop, bOut0.y), V(bOut1.x, GuitarTop, bOut1.y), V(bIn1.x, GuitarTop, bIn1.y), Ivory, 0.98f);

                // Vertical cream binding wrap + dark purfling pinstripe around outer top rim
                Vector3 outN = V(-(n0.x + n1.x) * .5f, 0, -(n0.y + n1.y) * .5f);
                float bindShade = 0.62f + 0.34f * Mathf.Clamp01(Vector3.Dot(outN, sunDir) * .5f + .5f);
                B.Quad(V(bOut0.x, GuitarTop, bOut0.y), V(bOut0.x, GuitarTop - 2.4f, bOut0.y), V(bOut1.x, GuitarTop - 2.4f, bOut1.y), V(bOut1.x, GuitarTop, bOut1.y), Ivory, bindShade);
                B.Quad(V(bOut0.x, GuitarTop - 2.4f, bOut0.y), V(bOut0.x, GuitarTop - 3.0f, bOut0.y), V(bOut1.x, GuitarTop - 3.0f, bOut1.y), V(bOut1.x, GuitarTop - 2.4f, bOut1.y), 0x1e120e, bindShade);

                // Thick spruce soundhole inner wall
                Vector3 shN = V(-(d0.x + d1.x) * .5f, 0, -(d0.z + d1.z) * .5f);
                float shShade = 0.58f + 0.34f * Mathf.Clamp01(Vector3.Dot(shN, sunDir) * .5f + .5f);
                B.Quad(Hole(d0, HoleR, 0f), Hole(d0, HoleR, -1.8f), Hole(d1, HoleR, -1.8f), Hole(d1, HoleR, 0f), 0xd8a664, shShade);
            }

            B.Print = SkyjackMesh.Plain;
            // Bookmatched spruce centre seam along x = 0
            B.Quad(V(-0.35f, GuitarTop + 0.14f, 654f), V(0.35f, GuitarTop + 0.14f, 654f), V(0.35f, GuitarTop + 0.14f, HoleZ - RosetteOuter), V(-0.35f, GuitarTop + 0.14f, HoleZ - RosetteOuter), 0x9b5a28, 0.90f);
            B.Quad(V(-0.35f, GuitarTop + 0.14f, HoleZ + RosetteOuter), V(0.35f, GuitarTop + 0.14f, HoleZ + RosetteOuter), V(0.35f, GuitarTop + 0.14f, 962f), V(-0.35f, GuitarTop + 0.14f, 962f), 0x9b5a28, 0.90f);

            // Ornate concentric abalone & herringbone mosaic rosette
            const int RosSegs = 72;
            int[] mosaicCols = { 0x26998d, 0xf2e4c4, 0xdc982c, 0x9c2a1e, 0x6ec4b4, 0x1f1716 };
            for (int i = 0; i < RosSegs; i++)
            {
                Vector3 u = Dir(i * 360f / RosSegs), v = Dir((i + 1) * 360f / RosSegs);
                GuitarRosetteBand(u, v, HoleR, HoleR + 1.2f, 0x181210);
                GuitarRosetteBand(u, v, HoleR + 1.2f, HoleR + 2.1f, Ivory);
                GuitarRosetteBand(u, v, HoleR + 2.1f, HoleR + 2.9f, 0x181210);
                int cA = mosaicCols[i % mosaicCols.Length];
                int cB = mosaicCols[(i + 3) % mosaicCols.Length];
                GuitarRosetteBand(u, v, HoleR + 2.9f, HoleR + 5.5f, cA);
                GuitarRosetteBand(u, v, HoleR + 5.5f, HoleR + 8.1f, cB);
                GuitarRosetteBand(u, v, HoleR + 8.1f, HoleR + 8.9f, 0x181210);
                GuitarRosetteBand(u, v, HoleR + 8.9f, HoleR + 9.8f, Ivory);
                GuitarRosetteBand(u, v, HoleR + 9.8f, RosetteOuter, 0x3b1812);
            }

            // Smooth organic-mottled tortoiseshell teardrop pickguard on treble side (+X)
            GuitarBuildPickguard();

            // Contoured smooth-belly ebony bridge, compensated angled ivory saddle, 6 bridge pins & string tails
            GuitarBuildBridge();

            B.Bake("Guitar top", O);
        }

        void GuitarRosetteBand(Vector3 u, Vector3 v, float r0, float r1, int col)
        {
            B.Quad(Hole(u, r0, 0f), Hole(u, r1, 0f), Hole(v, r1, 0f), Hole(v, r0, 0f), col, 0.97f);
        }

        void GuitarBuildPickguard()
        {
            // Silky-smooth parametric acoustic teardrop hugging rosette (r=42.2) from 136 deg (upper horn) to 22 deg (lower lobe),
            // staying cleanly >=13m inside the body perimeter at the waist and swelling gracefully into the lower bout.
            const int USegs = 18, VSegs = 5;
            var grid = new Vector2[USegs + 1, VSegs + 1];
            for (int i = 0; i <= USegs; i++)
            {
                float t = (float)i / USegs; // 0 = upper horn (136 deg), 1 = lower tip (22 deg)
                float deg = Mathf.Lerp(136f, 22f, t);
                Vector3 d = Dir(deg);
                float bodyMax = GuitarBodyEdgeRadius(d) - 13.5f;
                // Smooth teardrop width profile: rounded upper horn, waist tuck, lush lower lobe, soft bottom curve
                float sinEnv = Mathf.Max(0f, Mathf.Sin(t * Mathf.PI));
                float lobe = 0.62f + 0.58f * Mathf.Max(0f, Mathf.Sin(Mathf.Clamp01((t - 0.18f) / 0.82f) * Mathf.PI));
                float rIn = 42.2f;
                float rOut = Mathf.Min(bodyMax, rIn + 33.0f * Mathf.Pow(sinEnv, 0.65f) * lobe);
                for (int j = 0; j <= VSegs; j++)
                {
                    float v = (float)j / VSegs;
                    float r = Mathf.Lerp(rIn, rOut, v);
                    grid[i, j] = V2(d.x * r, HoleZ + d.z * r);
                }
            }

            float yTop = GuitarTop + 0.40f;
            float yBot = GuitarTop + 0.04f;
            int[] tortPalette = { 0x240d07, 0x42160a, 0x6f250e, 0xa84312, 0xd16e1c };

            for (int i = 0; i < USegs; i++)
            {
                for (int j = 0; j < VSegs; j++)
                {
                    Vector2 p00 = grid[i, j], p10 = grid[i + 1, j], p11 = grid[i + 1, j + 1], p01 = grid[i, j + 1];
                    Vector2 mid = (p00 + p10 + p11 + p01) * 0.25f;
                    // Organic non-radial swirled tortoiseshell blotch pattern
                    float swirl = Mathf.Sin(mid.x * 0.17f + mid.y * 0.11f)
                                + 0.65f * Mathf.Cos(mid.x * 0.29f - mid.y * 0.21f)
                                + 0.45f * Mathf.Sin(mid.x * 0.08f - mid.y * 0.34f);
                    float norm = Mathf.Clamp01((swirl + 1.85f) / 3.7f);
                    // Slightly darker edge bevel around the outer boundary like real bevelled cellulose pickguard
                    if (j == VSegs - 1 || j == 0) norm *= 0.62f;
                    int idx = Mathf.Clamp(Mathf.FloorToInt(norm * tortPalette.Length), 0, tortPalette.Length - 1);
                    B.Quad(V(p00.x, yTop, p00.y), V(p10.x, yTop, p10.y), V(p11.x, yTop, p11.y), V(p01.x, yTop, p01.y), tortPalette[idx], 0.96f);
                }

                // Crisp amber-cream bevelled rim along outer & inner edges of teardrop
                Vector2 o0 = grid[i, VSegs], o1 = grid[i + 1, VSegs];
                B.Quad(V(o0.x, yTop, o0.y), V(o0.x, yBot, o0.y), V(o1.x, yBot, o1.y), V(o1.x, yTop, o1.y), 0xb8763a, 0.86f);
                Vector2 i0 = grid[i, 0], i1 = grid[i + 1, 0];
                B.Quad(V(i0.x, yTop, i0.y), V(i0.x, yBot, i0.y), V(i1.x, yBot, i1.y), V(i1.x, yTop, i1.y), 0x8c4a20, 0.82f);
            }
        }

        void GuitarBuildBridge()
        {
            float y = GuitarTop;
            // Smooth contoured ebony acoustic belly bridge (12-segment curved rear belly silhouette)
            const int BellySegs = 12;
            const float HalfSpan = 44f;
            float zFront = Bridge - 6.8f;
            Vector3 sunDir = V(.35f, .85f, -.4f).normalized;

            for (int i = 0; i < BellySegs; i++)
            {
                float u0 = -1f + 2f * i / BellySegs, u1 = -1f + 2f * (i + 1) / BellySegs;
                float x0 = u0 * HalfSpan, x1 = u1 * HalfSpan;
                // Smooth classic acoustic belly curve: widest behind the pin line, gently narrowing onto tapered wings
                float BellyZ(float u) => Bridge + 6.5f + 11.5f * Mathf.Pow(Mathf.Max(0f, Mathf.Cos(u * Mathf.PI * 0.5f)), 0.75f);
                float BridgeH(float u)
                {
                    float a = Mathf.Abs(u);
                    if (a < 0.62f) return 6.2f; // central saddle/pin block
                    return Mathf.Lerp(4.2f, 2.2f, (a - 0.62f) / 0.38f); // chamfered wings
                }
                float zb0 = BellyZ(u0), zb1 = BellyZ(u1);
                float h0 = BridgeH((u0 + u1) * .5f);
                int topCol = Mathf.Abs((u0 + u1) * .5f) < 0.62f ? 0x2c1712 : 0x341c16;

                // Top face
                B.Quad(V(x0, y + h0, zFront), V(x1, y + h0, zFront), V(x1, y + h0, zb1), V(x0, y + h0, zb0), topCol, 0.95f);
                // Front straight bevel wall
                B.Quad(V(x0, y + h0, zFront), V(x0, y, zFront), V(x1, y, zFront), V(x1, y + h0, zFront), 0x23120e, 0.74f);
                // Curved rear belly wall
                Vector3 rn = V(zb0 - zb1, 0, x1 - x0).normalized;
                float rSh = 0.58f + 0.32f * Mathf.Clamp01(Vector3.Dot(rn, sunDir) * .5f + .5f);
                B.Quad(V(x0, y + h0, zb0), V(x0, y, zb0), V(x1, y, zb1), V(x1, y + h0, zb1), 0x261410, rSh);
                // Step face where central block meets lower wings
                if (i == 2 || i == BellySegs - 3)
                {
                    float xs = i == 2 ? x1 : x0;
                    float zbs = i == 2 ? zb1 : zb0;
                    B.Quad(V(xs, y + 6.2f, zFront), V(xs, y + 3.6f, zFront), V(xs, y + 3.6f, zbs), V(xs, y + 6.2f, zbs), 0x1f100c, 0.72f);
                }
            }
            // Outer wing end caps & mother-of-pearl wing dots
            for (int s = -1; s <= 1; s += 2)
            {
                float x = s * HalfSpan;
                B.Quad(V(x, y + 2.2f, zFront), V(x, y, zFront), V(x, y, Bridge + 6.5f), V(x, y + 2.2f, Bridge + 6.5f), 0x24130f, s > 0 ? 0.84f : 0.68f);
                B.Disc(V(s * 35.5f, y + 3.85f, Bridge + 1.5f), Flat, 0f, 1.55f, Ivory, 8, 0.98f);
            }

            // Compensated angled ivory saddle cresting cleanly at StringY(Bridge) = -14.5f = GuitarTop + 7.5f
            Vector3 sBass = V(-24f, y + 6.75f, Bridge + 1.1f);
            Vector3 sTreb = V(24f, y + 6.75f, Bridge - 1.1f);
            Quaternion sadQ = Quaternion.LookRotation((sTreb - sBass).normalized, Y);
            B.Box((sBass + sTreb) * .5f - Y * 0.45f, V(2.4f, 1.1f, 50f), 0x140b09, sadQ);
            B.Box((sBass + sTreb) * .5f, V(1.65f, 1.5f, 48.5f), Ivory, sadQ);

            // Six domed ivory bridge pins with turquoise abalone dots + angled string tails diving into pins
            float[] gauges = { 0.86f, 0.78f, 0.72f, 0.66f, 0.58f, 0.52f };
            int[] stringColors = { 0xebb872, 0xe8b56e, 0xe4b26b, 0xdfb06c, 0xe8edf5, 0xf2f6fc };
            for (int i = 0; i < 6; i++)
            {
                float sx = StringX(i);
                float pinZ = Bridge + 7.8f;
                float sadZ = Mathf.Lerp(Bridge + 1.1f, Bridge - 1.1f, i / 5f);
                B.Prism(V(sx, y + 6.1f, pinZ), V(sx, y + 7.4f, pinZ), 1.55f, 8, Ivory);
                B.Prism(V(sx, y + 7.4f, pinZ), V(sx, y + 8.05f, pinZ), 1.55f, 8, 0xfff8ea, true, 0.95f);
                B.Disc(V(sx, y + 8.12f, pinZ), Flat, 0f, 0.55f, 0x26998d, 8, 0.98f);
                Beam(V(sx, StringY(Bridge), sadZ), V(sx, y + 6.4f, pinZ - 0.6f), gauges[i] * 0.85f, stringColors[i]);
            }
        }

        // ---------------------------------------------------------------- 3. Curved carved rosewood/mahogany sides, exterior back, exterior bottom binding, end graft & end pin
        void GuitarSidesAndBack(int rays, Vector3[] dirs, float[] edge, Vector2[] perim, Vector2[] inward, bool[] wallCarved)
        {
            const int Tiers = 5;
            float sideTop = GuitarTop - 3.0f;
            float sideBot = GuitarBack + 2.95f;
            float tierH = (sideTop - sideBot) / Tiers;
            int[] sideBands = { 0x8e3f19, 0x7a3314, 0x96451d, 0x742f12, 0x883b17 };
            Vector3 sunDir = V(.35f, .85f, -.4f).normalized;

            B.Carve = 16.0f; B.Print = SkyjackMesh.GrainZ; B.Ink = false;
            for (int a = 0; a < rays; a++)
            {
                Vector2 p0 = perim[a], p1 = perim[a + 1];
                Vector2 n0 = inward[a], n1 = inward[a + 1];
                Vector2 c0 = p0 + n0 * 0.7f, c1 = p1 + n1 * 0.7f;
                float figure = (a % 3 == 0) ? 1.07f : (a % 3 == 1 ? 0.96f : 1.0f);

                // Check whole vertical side column against corridor so exit doorway has crisp straight vertical jambs (no overhang teeth)
                Vector3 colMid = V((c0.x + c1.x) * .5f, (sideTop + sideBot) * .5f, (c0.y + c1.y) * .5f);
                Vector3 colDir = V(c1.x - c0.x, 0, c1.y - c0.y);
                Quaternion colQ = Quaternion.LookRotation(colDir.normalized, Y);
                bool carved = T.Intrudes(colMid, colQ, V(1.2f, (sideTop - sideBot) * .5f, colDir.magnitude * .5f + 0.6f), 16.0f);
                wallCarved[a] = carved;
                if (carved) continue;

                for (int k = 0; k < Tiers; k++)
                {
                    float yMid = sideTop - tierH * (k + 0.5f);
                    int col = GuitarTint(sideBands[k], figure);
                    Beam(V(c0.x, yMid, c0.y), V(c1.x, yMid, c1.y), 2.4f, col, tierH + 0.08f);
                }

                // Exterior bottom cream binding & dark purfling pinstripe (exterior quads only: zero white seam inside, zero curb at exit!)
                Vector2 bOut0 = p0 - n0 * 0.55f, bOut1 = p1 - n1 * 0.55f;
                Vector3 outN = V(-(n0.x + n1.x) * .5f, 0, -(n0.y + n1.y) * .5f);
                float sh = 0.62f + 0.34f * Mathf.Clamp01(Vector3.Dot(outN, sunDir) * .5f + .5f);
                B.Quad(V(bOut0.x, GuitarBack + 2.95f, bOut0.y), V(bOut0.x, GuitarBack + 2.35f, bOut0.y), V(bOut1.x, GuitarBack + 2.35f, bOut1.y), V(bOut1.x, GuitarBack + 2.95f, bOut1.y), 0x1c110d, sh);
                B.Quad(V(bOut0.x, GuitarBack + 2.35f, bOut0.y), V(bOut0.x, GuitarBack - 1.2f, bOut0.y), V(bOut1.x, GuitarBack - 1.2f, bOut1.y), V(bOut1.x, GuitarBack + 2.35f, bOut1.y), Ivory, sh);
                Vector2 bIn0 = p0 + n0 * 1.85f, bIn1 = p1 + n1 * 1.85f;
                B.Quad(V(bIn0.x, GuitarBack + 3.0f, bIn0.y), V(bIn0.x, GuitarBack, bIn0.y), V(bIn1.x, GuitarBack, bIn1.y), V(bIn1.x, GuitarBack + 3.0f, bIn1.y), 0x742f12, 0.66f);
            }

            B.Print = SkyjackMesh.Plain; B.Ink = true;
            // Tail end-graft wedge (inlaid maple wedge flanked by ebony lines at tail seam x=0, z=967)
            float zTail = perim[0].y + 0.6f;
            B.Box(V(0, (sideTop + sideBot) * .5f, zTail), V(7.0f, sideTop - sideBot, 1.4f), 0x1c110d);
            B.Box(V(0, (sideTop + sideBot) * .5f, zTail + 0.15f), V(4.8f, sideTop - sideBot, 1.4f), Maple);
            // Turned brass/ivory end pin projecting from tail seam
            B.Prism(V(0, -42f, zTail + 0.4f), V(0, -42f, zTail + 2.8f), 2.6f, 10, 0x1a1514);
            B.Prism(V(0, -42f, zTail + 2.8f), V(0, -42f, zTail + 6.8f), 1.6f, 10, Ivory, true, 2.5f);
            B.Prism(V(0, -42f, zTail + 6.8f), V(0, -42f, zTail + 8.0f), 2.5f, 10, Brass, true, 1.4f);

            B.Carve = 0;

            // Exterior underside back (dark rosewood + cream binding rim at y = GuitarBack - 1.2)
            float yOutBack = GuitarBack - 1.2f;
            for (int a = 0; a < rays; a++)
            {
                Vector2 p0 = perim[a] - inward[a] * 0.55f, p1 = perim[a + 1] - inward[a + 1] * 0.55f;
                Vector2 bIn0 = perim[a] + inward[a] * 2.2f, bIn1 = perim[a + 1] + inward[a + 1] * 2.2f;
                int backCol = (a % 2 == 0) ? 0x5c2814 : 0x522311;
                B.Tri(V(0, yOutBack, HoleZ), V(bIn0.x, yOutBack, bIn0.y), V(bIn1.x, yOutBack, bIn1.y), backCol, 0.62f);
                B.Quad(V(bIn0.x, yOutBack, bIn0.y), V(p0.x, yOutBack, p0.y), V(p1.x, yOutBack, p1.y), V(bIn1.x, yOutBack, bIn1.y), Ivory, 0.65f);
            }

            B.Bake("Guitar sides", O);
        }

        // ---------------------------------------------------------------- 4. Interior lutherie: inner spruce top, unbroken X-bracing, tone bars, kerfed lining, back braces, blocks & label
        void GuitarInterior(int rays, Vector3[] dirs, float[] edge, Vector2[] perim, Vector2[] inward, bool[] wallCarved)
        {
            B.Carve = 0;
            float yCeil = GuitarTop - 1.8f; B.Print = SkyjackMesh.GrainZ;

            // Warm unfinished Sitka spruce inner ceiling + bookmatched inner rosewood/mahogany back floor (sealing flush to inner wall)
            for (int a = 0; a < rays; a++)
            {
                Vector3 d0 = dirs[a], d1 = dirs[a + 1];
                Vector2 p0 = perim[a] + inward[a] * 0.7f, p1 = perim[a + 1] + inward[a + 1] * 0.7f;
                Vector2 h0 = V2(d0.x * HoleR, HoleZ + d0.z * HoleR), h1 = V2(d1.x * HoleR, HoleZ + d1.z * HoleR);

                for (int b = 0; b < 3; b++)
                {
                    Vector2 q00 = Vector2.Lerp(h0, p0, b / 3f), q01 = Vector2.Lerp(h0, p0, (b + 1) / 3f);
                    Vector2 q10 = Vector2.Lerp(h1, p1, b / 3f), q11 = Vector2.Lerp(h1, p1, (b + 1) / 3f);
                    float xMid = Mathf.Abs((q00.x + q01.x + q10.x + q11.x) * .25f);
                    int ceilCol = GuitarTint(0xc89558, 1f + 0.045f * Mathf.Sin(xMid * 0.55f));
                    B.Quad(V(q00.x, yCeil, q00.y), V(q01.x, yCeil, q01.y), V(q11.x, yCeil, q11.y), V(q10.x, yCeil, q10.y), ceilCol, 0.74f);
                }

                for (int b = 0; b < 4; b++)
                {
                    Vector2 c = V2(0, HoleZ);
                    Vector2 q00 = Vector2.Lerp(c, p0, b / 4f), q01 = Vector2.Lerp(c, p0, (b + 1) / 4f);
                    Vector2 q10 = Vector2.Lerp(c, p1, b / 4f), q11 = Vector2.Lerp(c, p1, (b + 1) / 4f);
                    float xMid = Mathf.Abs((q00.x + q01.x + q10.x + q11.x) * .25f);
                    int flCol = GuitarTint(0xb87842, 1f + 0.055f * Mathf.Sin(xMid * 0.48f));
                    B.Quad(V(q00.x, GuitarBack, q00.y), V(q01.x, GuitarBack, q01.y), V(q11.x, GuitarBack, q11.y), V(q10.x, GuitarBack, q10.y), flCol, 0.84f);
                }
            }

            B.Print = SkyjackMesh.Plain;
            // Inner spruce soundhole reinforcement donut ring
            B.Disc(V(0, yCeil - 0.35f, HoleZ), Flat, HoleR + 0.6f, HoleR + 6.5f, 0xd9ad6c, 48, 0.76f);

            // Bookmatched back centre marquetry strip along x = 0
            B.Quad(V(-2.8f, GuitarBack + 0.14f, 644f), V(2.8f, GuitarBack + 0.14f, 644f), V(2.8f, GuitarBack + 0.14f, 954f), V(-2.8f, GuitarBack + 0.14f, 954f), 0x452214, 0.86f);
            B.Quad(V(-1.7f, GuitarBack + 0.18f, 644f), V(1.7f, GuitarBack + 0.18f, 644f), V(1.7f, GuitarBack + 0.18f, 954f), V(-1.7f, GuitarBack + 0.18f, 954f), 0xebd3a4, 0.88f);
            B.Quad(V(-0.55f, GuitarBack + 0.22f, 644f), V(0.55f, GuitarBack + 0.22f, 644f), V(0.55f, GuitarBack + 0.22f, 954f), V(-0.55f, GuitarBack + 0.22f, 954f), 0x7c341a, 0.86f);

            // Scalloped X-bracing, upper transverse bar, bridge plate, tone bars & finger braces
            // Positioned so 100% of the iconic X-brace stays unbroken overhead while maintaining >15m corridor clearance!
            B.Carve = 13.0f;
            const int SpruceBrace = 0xe4bb7c;
            const int SpruceBraceDark = 0xd3a562;

            // Upper transverse bar at z = 696 (17m below flight line above top -> 100% continuous!)
            GuitarSegmentedBrace(V(-78f, yCeil - 2.3f, 696f), V(78f, yCeil - 2.3f, 696f), 4.0f, 4.4f, 10, SpruceBrace, true);

            // Iconic Main X-Braces: upper arms flank the soundhole cleanly, meeting at a crisp unbroken X at (0, yCeil - 2.3, 850) — >16m above flight path!
            Vector3 xCross = V(0f, yCeil - 2.3f, 850f);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 upStart = V(s * 72f, yCeil - 1.9f, 730f);
                Vector3 upMid = V(s * 48f, yCeil - 2.2f, 800f);
                Vector3 loEnd = V(-s * 80f, yCeil - 1.9f, 926f);
                GuitarSegmentedBrace(upStart, upMid, 3.4f, 4.0f, 5, SpruceBrace, false);
                GuitarSegmentedBrace(upMid, xCross, 3.6f, 4.2f, 5, SpruceBrace, false);
                GuitarSegmentedBrace(xCross, loEnd, 3.6f, 4.2f, 7, SpruceBrace, true);
            }
            // Linen/cloth X-brace centre patch at the unbroken X intersection
            B.Box(V(0, yCeil - 4.4f, 850f), V(10.5f, 0.6f, 10.5f), 0xebd9b7, Quaternion.Euler(0, 45f, 0));

            // Maple bridge plate glued under bridge (z = 870..892) with 6 brass string ball-ends
            B.Box(V(0, yCeil - 1.1f, Bridge + 3f), V(76f, 2.0f, 20f), 0xd6a462);
            for (int i = 0; i < 6; i++)
                B.Prism(V(StringX(i), yCeil - 2.1f, Bridge + 7.8f), V(StringX(i), yCeil - 3.3f, Bridge + 7.8f), 1.35f, 8, Brass);

            // Two angled lower tone bars behind the bridge plate
            GuitarSegmentedBrace(V(-86f, yCeil - 1.9f, 898f), V(64f, yCeil - 1.9f, 934f), 2.8f, 3.6f, 8, SpruceBraceDark, true);
            GuitarSegmentedBrace(V(-68f, yCeil - 1.7f, 926f), V(52f, yCeil - 1.7f, 952f), 2.5f, 3.2f, 6, SpruceBraceDark, true);

            // Short diagonal finger braces flanking the lower bout
            for (int s = -1; s <= 1; s += 2)
            {
                GuitarSegmentedBrace(V(s * 54f, yCeil - 1.5f, 822f), V(s * 96f, yCeil - 1.5f, 848f), 2.2f, 2.8f, 4, SpruceBraceDark, true);
                GuitarSegmentedBrace(V(s * 68f, yCeil - 1.4f, 856f), V(s * 104f, yCeil - 1.4f, 878f), 2.0f, 2.6f, 4, SpruceBraceDark, true);
            }

            // Four low-profile scalloped spruce back braces across the floor (framing the luthier label cleanly)
            B.Carve = 12.0f;
            float[] backBraceZ = { 694f, 778f, 844f, 908f };
            foreach (float bz in backBraceZ)
            {
                float hw = GuitarBodyHalfWidthAtZ(bz) - 6.0f;
                if (hw > 20f)
                    GuitarSegmentedBrace(V(-hw, GuitarBack + 0.75f, bz), V(hw, GuitarBack + 0.75f, bz), 3.4f, 1.5f, 10, 0xdfb272, true);
            }

            // Sawtooth kerfed lining (flush to ceiling & flush to floor!) + vertical side stays — strictly skipped on carved exit rays!
            B.Carve = 16.0f;
            for (int a = 0; a < rays; a++)
            {
                if (wallCarved[a]) continue;
                Vector2 p0 = perim[a], p1 = perim[a + 1];
                Vector2 n0 = inward[a], n1 = inward[a + 1];
                Vector2 mid = ((p0 + p1) * .5f) + ((n0 + n1).normalized * 2.65f);
                Vector2 tang = (p1 - p0).normalized;
                float segLen = (p1 - p0).magnitude;
                Quaternion q = Quaternion.LookRotation(V(tang.x, 0, tang.y), Y);

                float kerfLen = segLen * 0.66f;
                // Top kerfed lining glued tight under ceiling
                B.Box(V(mid.x, yCeil - 1.7f, mid.y), V(2.4f, 3.4f, kerfLen), 0xd49b5c, q);
                // Bottom kerfed lining seated flush ON GuitarBack (zero floating gap!)
                B.Box(V(mid.x, GuitarBack + 1.45f, mid.y), V(2.4f, 2.9f, kerfLen), 0xc98f52, q);

                // Vertical spruce side reinforcement stays every 4 rays (~15 deg)
                if (a % 4 == 2)
                {
                    float stayTop = yCeil - 3.4f;
                    float stayBot = GuitarBack + 2.9f;
                    B.Box(V(mid.x, (stayTop + stayBot) * .5f, mid.y), V(1.3f, stayTop - stayBot, 2.2f), 0xdfba7e, q);
                }
            }

            // Solid mahogany neck block (front inside wall, tucked cleanly inside curved upper bout wall) with truss-rod adjustment bore
            float blockH = (yCeil - 0.5f) - (GuitarBack + 0.5f);
            float blockY = (yCeil + GuitarBack) * .5f;
            B.Box(V(0, blockY, 640f), V(38f, blockH, 14f), 0x7d401e);
            B.Box(V(0, blockY, 647.2f), V(34f, blockH - 4f, 0.8f), 0x8e4b25);
            B.Prism(V(0, yCeil - 10f, 647.2f), V(0, yCeil - 10f, 648.6f), 3.0f, 10, 0x1a1210);

            // Solid mahogany tail block (rear inside wall at x=0, z=957 — 33m left of exit corridor)
            B.Box(V(0, blockY, 957f), V(26f, blockH, 14f), 0x7d401e);
            B.Box(V(0, blockY, 949.8f), V(22f, blockH - 4f, 0.8f), 0x8e4b25);

            B.Carve = 0;
            B.Bake("Guitar interior", O);
            GuitarPrints();
        }

        // Builds a scalloped brace out of short segments so B.Carve skips only pieces near the flight corridor.
        void GuitarSegmentedBrace(Vector3 a, Vector3 b, float width, float height, int segs, int color, bool scalloped)
        {
            Vector3 d = b - a;
            if (d.sqrMagnitude < 1e-4f) return;
            Quaternion q = Quaternion.LookRotation(d.normalized, Y);
            float segLen = d.magnitude / segs;
            for (int i = 0; i < segs; i++)
            {
                float u = (i + 0.5f) / segs;
                Vector3 p = Vector3.Lerp(a, b, u);
                float hScale = scalloped ? Mathf.Lerp(0.45f, 1.0f, Mathf.Sin(u * Mathf.PI)) : 1f;
                float h = height * hScale;
                B.Box(p, V(width, h, segLen + 0.25f), color, q);
            }
        }

        static Vector3 Dir(float degrees) => new Vector3(Mathf.Sin(degrees * Mathf.Deg2Rad), 0, Mathf.Cos(degrees * Mathf.Deg2Rad));
        static Vector3 Hole(Vector3 d, float r, float dy) => new Vector3(d.x * r, GuitarTop + dy, HoleZ + d.z * r);
    }
}
#endif
